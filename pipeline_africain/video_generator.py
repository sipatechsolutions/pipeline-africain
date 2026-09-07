"""Génération de vidéos à partir des images générées.

Deux techniques classiques, très utilisées dans les pipelines de « motion » :

1. **Effet Ken Burns** : on part d'une image fixe et on crée du mouvement par
   un lent zoom + panoramique (des dizaines d'images intermédiaires).
2. **Fondu enchaîné (cross-fade)** : on enchaîne plusieurs images avec des
   transitions douces.

Sortie :

- ``.gif`` — sans aucune dépendance supplémentaire (Pillow) ;
- ``.mp4`` — si ``imageio``/``imageio-ffmpeg`` sont installés (optionnel).

C'est volontairement simple : le but est de montrer qu'une « vidéo » n'est
qu'une séquence d'images (frames) écrite à une cadence donnée (fps).
"""

from __future__ import annotations

from pathlib import Path
from typing import List

import numpy as np
from PIL import Image


def _ease(t: float) -> float:
    """Lissage (ease-in-out) pour un mouvement naturel."""
    return t * t * (3 - 2 * t)


def ken_burns_frames(image: Image.Image, num_frames: int = 48, zoom: float = 1.25) -> List[Image.Image]:
    """Génère les frames d'un zoom + panoramique doux sur une image fixe."""
    w, h = image.size
    frames: List[Image.Image] = []
    for i in range(num_frames):
        t = _ease(i / max(1, num_frames - 1))
        scale = 1.0 + (zoom - 1.0) * t
        cw, ch = int(w / scale), int(h / scale)
        # panoramique du coin haut-gauche vers le centre
        max_x, max_y = w - cw, h - ch
        x = int(max_x * t)
        y = int(max_y * t)
        crop = image.crop((x, y, x + cw, y + ch)).resize((w, h), Image.LANCZOS)
        frames.append(crop)
    return frames


def crossfade_frames(images: List[Image.Image], hold: int = 18, fade: int = 12) -> List[Image.Image]:
    """Enchaîne plusieurs images avec des fondus enchaînés."""
    if not images:
        raise ValueError("Aucune image fournie pour le fondu enchaîné.")
    size = images[0].size
    images = [im.resize(size, Image.LANCZOS) for im in images]

    frames: List[Image.Image] = []
    for idx, im in enumerate(images):
        frames.extend([im] * hold)
        nxt = images[(idx + 1) % len(images)]
        if len(images) > 1:
            for f in range(1, fade + 1):
                alpha = _ease(f / (fade + 1))
                frames.append(Image.blend(im, nxt, alpha))
    return frames


def save_video(frames: List[Image.Image], path: str | Path, fps: int = 24) -> Path:
    """Écrit les frames dans un fichier ``.gif`` ou ``.mp4``.

    Le format est déduit de l'extension. Le ``.mp4`` nécessite ``imageio`` ;
    en son absence, on bascule automatiquement sur un ``.gif`` équivalent.
    """
    path = Path(path)
    frames = [f.convert("RGB") for f in frames]

    if path.suffix.lower() == ".mp4":
        try:
            import imageio.v2 as imageio

            with imageio.get_writer(path, fps=fps, macro_block_size=None) as writer:
                for frame in frames:
                    writer.append_data(np.asarray(frame))
            return path
        except Exception:
            # Repli propre : on garde le même nom mais en .gif.
            path = path.with_suffix(".gif")

    duration = int(1000 / max(1, fps))
    frames[0].save(
        path,
        save_all=True,
        append_images=frames[1:],
        duration=duration,
        loop=0,
        optimize=False,
        disposal=2,
    )
    return path
