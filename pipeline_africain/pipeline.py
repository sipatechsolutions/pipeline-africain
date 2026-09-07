"""Orchestration du pipeline : texte -> prompt -> image(s) -> vidéo.

C'est la classe de haut niveau que l'on utilise depuis la CLI ou du code Python.
Elle enchaîne les étapes et écrit les fichiers de sortie, en journalisant
clairement chaque étape.
"""

from __future__ import annotations

import json
import logging
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional

from PIL import Image

from .image_generator import ImageBackend, make_backend
from .prompt_builder import BuiltPrompt, PromptBuilder
from .styles import get_style
from .video_generator import crossfade_frames, ken_burns_frames, save_video

logger = logging.getLogger("pipeline_africain")


@dataclass
class PipelineConfig:
    """Paramètres du pipeline."""

    style: str = "kente"
    backend: str = "demo"          # "demo" ou "diffusion"
    width: int = 768
    height: int = 768
    seed: int = 42
    num_images: int = 1            # nombre d'images à générer
    make_video: bool = True
    fps: int = 24
    video_seconds: float = 4.0
    video_format: str = "mp4"      # "mp4" ou "gif"
    output_dir: str = "outputs"
    backend_kwargs: dict = field(default_factory=dict)


@dataclass
class PipelineResult:
    """Ce que produit une exécution du pipeline."""

    prompt: BuiltPrompt
    image_paths: List[Path]
    video_path: Optional[Path]
    metadata_path: Path


def _slugify(text: str, max_len: int = 40) -> str:
    keep = [c.lower() if c.isalnum() else "-" for c in text]
    slug = "".join(keep)
    while "--" in slug:
        slug = slug.replace("--", "-")
    return slug.strip("-")[:max_len] or "sortie"


class Pipeline:
    """Enchaîne prompt engineering, génération d'images et de vidéo."""

    def __init__(self, config: PipelineConfig):
        self.config = config
        self.builder = PromptBuilder(style=config.style)
        self.style = get_style(config.style)
        self.backend: ImageBackend = make_backend(config.backend, **config.backend_kwargs)

    def run(self, subject: str) -> PipelineResult:
        cfg = self.config
        out_dir = Path(cfg.output_dir)
        out_dir.mkdir(parents=True, exist_ok=True)

        # 1) Prompt engineering
        prompt = self.builder.build(subject)
        logger.info("Prompt final : %s", prompt.positive)

        base = _slugify(subject)

        # 2) Génération des images
        images: List[Image.Image] = []
        image_paths: List[Path] = []
        for i in range(cfg.num_images):
            seed = cfg.seed + i
            logger.info("Génération image %d/%d (seed=%d, backend=%s)…",
                        i + 1, cfg.num_images, seed, self.backend.name)
            img = self.backend.generate(prompt, self.style, cfg.width, cfg.height, seed)
            path = out_dir / f"{base}_{i:02d}.png"
            img.save(path)
            images.append(img)
            image_paths.append(path)
            logger.info("Image enregistrée : %s", path)

        # 3) Génération de la vidéo
        video_path: Optional[Path] = None
        if cfg.make_video:
            total_frames = max(2, int(cfg.fps * cfg.video_seconds))
            if len(images) == 1:
                frames = ken_burns_frames(images[0], num_frames=total_frames)
            else:
                per = max(2, total_frames // len(images))
                frames = crossfade_frames(images, hold=per, fade=max(4, per // 3))
            target = out_dir / f"{base}.{cfg.video_format}"
            video_path = save_video(frames, target, fps=cfg.fps)
            logger.info("Vidéo enregistrée : %s (%d frames)", video_path, len(frames))

        # 4) Métadonnées (traçabilité — indispensable dans un vrai pipeline)
        meta = {
            "subject": subject,
            "config": {
                "style": cfg.style,
                "backend": cfg.backend,
                "width": cfg.width,
                "height": cfg.height,
                "seed": cfg.seed,
                "num_images": cfg.num_images,
                "fps": cfg.fps,
                "video_seconds": cfg.video_seconds,
                "video_format": cfg.video_format,
            },
            "prompt": prompt.as_dict(),
            "images": [str(p) for p in image_paths],
            "video": str(video_path) if video_path else None,
        }
        metadata_path = out_dir / f"{base}.json"
        metadata_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
        logger.info("Métadonnées enregistrées : %s", metadata_path)

        return PipelineResult(
            prompt=prompt,
            image_paths=image_paths,
            video_path=video_path,
            metadata_path=metadata_path,
        )
