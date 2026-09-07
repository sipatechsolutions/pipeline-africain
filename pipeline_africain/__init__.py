"""Pipeline Africain — génération d'images et de vidéos « style africain » à partir de prompts texte.

Ce paquet expose les briques principales du pipeline :

- :mod:`pipeline_africain.styles`        — presets de styles (palettes, motifs, mots-clés)
- :mod:`pipeline_africain.prompt_builder` — enrichissement du prompt utilisateur
- :mod:`pipeline_africain.image_generator` — génération d'images (diffusion ou mode démo)
- :mod:`pipeline_africain.video_generator` — génération de vidéos à partir des images
- :mod:`pipeline_africain.pipeline`        — orchestration texte -> image -> vidéo
"""

from .pipeline import Pipeline, PipelineConfig
from .prompt_builder import PromptBuilder
from .styles import STYLES, get_style

__all__ = [
    "Pipeline",
    "PipelineConfig",
    "PromptBuilder",
    "STYLES",
    "get_style",
]

__version__ = "1.0.0"
