"""Génération d'images.

Deux moteurs (« backends ») interchangeables derrière la même interface :

1. :class:`DemoBackend` — n'a besoin d'aucun modèle lourd. Il peint, avec
   Pillow + NumPy, un visuel abstrait cohérent avec le style (palette + motif).
   Déterministe pour une graine (« seed ») donnée. C'est le moteur par défaut :
   le pipeline fonctionne partout, sans GPU ni téléchargement de plusieurs Go.

2. :class:`DiffusionBackend` — branche un vrai modèle texte->image
   (Stable Diffusion via la librairie ``diffusers``). Les dépendances sont
   optionnelles et importées à la demande, pour rester léger par défaut.

Choisir un backend selon le contexte est un réflexe d'ingénierie que l'on
attend d'un pipeline de production.
"""

from __future__ import annotations

import hashlib
import math
from abc import ABC, abstractmethod
from typing import List

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from .prompt_builder import BuiltPrompt
from .styles import Style


def _seed_from(text: str, base_seed: int) -> int:
    """Dérive une graine reproductible à partir d'un texte + graine de base."""
    digest = hashlib.sha256(f"{base_seed}:{text}".encode("utf-8")).hexdigest()
    return int(digest[:8], 16)


class ImageBackend(ABC):
    """Interface commune à tous les moteurs de génération d'images."""

    name: str = "abstract"

    @abstractmethod
    def generate(self, prompt: BuiltPrompt, style: Style, width: int, height: int, seed: int) -> Image.Image:
        """Retourne une image PIL RVB de dimensions ``width`` x ``height``."""
        raise NotImplementedError


# ---------------------------------------------------------------------------
# Moteur démo : art procédural.
# ---------------------------------------------------------------------------
class DemoBackend(ImageBackend):
    """Peint un visuel abstrait « style africain » sans modèle d'IA lourd."""

    name = "demo"

    def generate(self, prompt: BuiltPrompt, style: Style, width: int, height: int, seed: int) -> Image.Image:
        rng = np.random.default_rng(_seed_from(prompt.positive, seed))
        img = self._background(style, width, height, rng)
        draw = ImageDraw.Draw(img, "RGBA")

        motif = style.motif
        if motif == "kente":
            self._draw_kente(draw, style, width, height, rng)
        elif motif == "ndebele":
            self._draw_ndebele(draw, style, width, height, rng)
        elif motif == "adinkra":
            self._draw_adinkra(draw, style, width, height, rng)
        elif motif == "mudcloth":
            self._draw_mudcloth(draw, style, width, height, rng)
        elif motif == "sunset":
            self._draw_sunset(img, draw, style, width, height, rng)

        # Léger grain pour un rendu moins « plat ».
        img = self._add_grain(img, rng, amount=6)
        return img

    # -- fonds -------------------------------------------------------------
    def _background(self, style: Style, w: int, h: int, rng) -> Image.Image:
        top = np.array(style.palette[0], dtype=float)
        bottom = np.array(style.palette[-1], dtype=float)
        grad = np.linspace(0.0, 1.0, h)[:, None, None]
        canvas = (top[None, None, :] * (1 - grad) + bottom[None, None, :] * grad)
        canvas = np.broadcast_to(canvas, (h, w, 3)).astype(np.uint8)
        return Image.fromarray(canvas, "RGB")

    def _color(self, style: Style, rng) -> tuple:
        return tuple(int(c) for c in style.palette[rng.integers(0, len(style.palette))])

    # -- motifs ------------------------------------------------------------
    def _draw_kente(self, draw, style, w, h, rng):
        band = max(18, h // 22)
        for y in range(0, h, band):
            draw.rectangle([0, y, w, y + band // 2], fill=self._color(style, rng))
            step = max(20, w // 20)
            for x in range(0, w, step):
                draw.rectangle([x, y + band // 2, x + step // 2, y + band], fill=self._color(style, rng))
        # colonnes verticales tissées
        col = max(24, w // 16)
        for x in range(0, w, col):
            draw.rectangle([x, 0, x + col // 6, h], fill=(*self._color(style, rng), 90))

    def _draw_ndebele(self, draw, style, w, h, rng):
        outline = (20, 20, 20)
        step = max(60, w // 8)
        for gy in range(-step, h + step, step):
            for gx in range(-step, w + step, step):
                fill = self._color(style, rng)
                draw.polygon(
                    [(gx, gy), (gx + step, gy + step // 3), (gx + step // 2, gy + step)],
                    fill=fill, outline=outline, width=3,
                )
                draw.rectangle([gx, gy, gx + step // 3, gy + step // 3], outline=outline, width=3)

    def _draw_adinkra(self, draw, style, w, h, rng):
        cell = max(70, w // 7)
        for gy in range(0, h, cell):
            for gx in range(0, w, cell):
                cx, cy, r = gx + cell // 2, gy + cell // 2, cell // 3
                c = self._color(style, rng)
                draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=c, width=4)
                draw.line([cx - r, cy, cx + r, cy], fill=c, width=4)
                draw.line([cx, cy - r, cx, cy + r], fill=c, width=4)
                rr = r // 2
                draw.arc([cx - rr, cy - rr, cx + rr, cy + rr], 0, 360, fill=c, width=3)

    def _draw_mudcloth(self, draw, style, w, h, rng):
        light = style.palette[2]
        rows = max(10, h // 40)
        for i in range(rows):
            y = int(i * h / rows)
            if i % 2 == 0:
                for x in range(0, w, 30):
                    draw.line([x, y, x + 14, y], fill=light, width=3)
            else:
                for x in range(0, w, 40):
                    draw.polygon([(x, y), (x + 10, y - 8), (x + 20, y)], outline=light, width=2)
        for _ in range(rng.integers(6, 12)):
            x = int(rng.integers(0, w))
            draw.line([x, 0, x, h], fill=(*light, 120), width=2)

    def _draw_sunset(self, img, draw, style, w, h, rng):
        # gros soleil
        sun_r = int(min(w, h) * 0.28)
        cx, cy = int(w * 0.5), int(h * 0.42)
        for i in range(sun_r, 0, -4):
            t = i / sun_r
            col = tuple(int(a * t + b * (1 - t)) for a, b in zip(style.palette[0], style.palette[4]))
            draw.ellipse([cx - i, cy - i, cx + i, cy + i], fill=col)
        # silhouettes d'acacias au sol
        ground = int(h * 0.78)
        draw.rectangle([0, ground, w, h], fill=(25, 15, 20))
        for _ in range(rng.integers(2, 5)):
            self._acacia(draw, int(rng.integers(0, w)), ground, int(h * rng.uniform(0.12, 0.2)))

    def _acacia(self, draw, x, base_y, size):
        trunk = (18, 10, 12)
        draw.line([x, base_y, x, base_y - size], fill=trunk, width=max(3, size // 20))
        top_y = base_y - size
        draw.ellipse([x - size, top_y - size // 3, x + size, top_y + size // 8], fill=trunk)

    # -- finitions ---------------------------------------------------------
    def _add_grain(self, img: Image.Image, rng, amount: int) -> Image.Image:
        arr = np.asarray(img).astype(np.int16)
        noise = rng.integers(-amount, amount + 1, size=arr.shape, dtype=np.int16)
        arr = np.clip(arr + noise, 0, 255).astype(np.uint8)
        out = Image.fromarray(arr, "RGB")
        return out.filter(ImageFilter.SMOOTH_MORE)


# ---------------------------------------------------------------------------
# Moteur diffusion : vrai modèle texte->image (optionnel).
# ---------------------------------------------------------------------------
class DiffusionBackend(ImageBackend):
    """Enveloppe un modèle Stable Diffusion via la librairie ``diffusers``.

    Les dépendances (``torch``, ``diffusers``) sont lourdes : on ne les importe
    qu'au moment de la construction, avec un message d'erreur explicite si elles
    manquent. Le reste du pipeline est identique, quel que soit le backend.
    """

    name = "diffusion"

    def __init__(self, model_id: str = "stabilityai/stable-diffusion-2-1-base", device: str | None = None):
        try:
            import torch  # noqa: F401
            from diffusers import StableDiffusionPipeline
        except ImportError as exc:  # pragma: no cover - dépend de l'environnement
            raise ImportError(
                "Le backend « diffusion » nécessite les paquets optionnels.\n"
                "Installe-les avec : pip install -r requirements-diffusion.txt"
            ) from exc

        import torch

        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        dtype = torch.float16 if self.device == "cuda" else torch.float32
        self.pipe = StableDiffusionPipeline.from_pretrained(model_id, torch_dtype=dtype)
        self.pipe = self.pipe.to(self.device)

    def generate(self, prompt: BuiltPrompt, style: Style, width: int, height: int, seed: int) -> Image.Image:
        import torch

        generator = torch.Generator(device=self.device).manual_seed(seed)
        result = self.pipe(
            prompt=prompt.positive,
            negative_prompt=prompt.negative,
            width=width,
            height=height,
            num_inference_steps=30,
            guidance_scale=7.5,
            generator=generator,
        )
        return result.images[0].convert("RGB")


def make_backend(name: str, **kwargs) -> ImageBackend:
    """Fabrique le backend demandé (« demo » ou « diffusion »)."""
    key = (name or "demo").lower()
    if key == "demo":
        return DemoBackend()
    if key == "diffusion":
        return DiffusionBackend(**kwargs)
    raise ValueError(f"Backend inconnu : « {name} ». Choisis « demo » ou « diffusion ».")
