"""Interface en ligne de commande du pipeline.

Exemple :

    python -m pipeline_africain "un marché animé au lever du soleil" --style sahel
"""

from __future__ import annotations

import argparse
import logging
import sys
from typing import List, Optional

from .pipeline import Pipeline, PipelineConfig
from .styles import list_styles


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="pipeline-africain",
        description="Génère des images et des vidéos « style africain » à partir d'un prompt texte.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("prompt", help="Le sujet à générer (ex : « un village au bord du fleuve »).")
    parser.add_argument("--style", default="kente", choices=list_styles(),
                        help="Style visuel africain.")
    parser.add_argument("--backend", default="demo", choices=["demo", "diffusion"],
                        help="Moteur de génération d'images.")
    parser.add_argument("--width", type=int, default=768, help="Largeur des images (px).")
    parser.add_argument("--height", type=int, default=768, help="Hauteur des images (px).")
    parser.add_argument("--seed", type=int, default=42, help="Graine aléatoire (reproductibilité).")
    parser.add_argument("--num-images", type=int, default=1, help="Nombre d'images à générer.")
    parser.add_argument("--no-video", action="store_true", help="Ne pas générer de vidéo.")
    parser.add_argument("--fps", type=int, default=24, help="Images par seconde de la vidéo.")
    parser.add_argument("--seconds", type=float, default=4.0, help="Durée de la vidéo (secondes).")
    parser.add_argument("--video-format", default="mp4", choices=["mp4", "gif"],
                        help="Format de la vidéo de sortie.")
    parser.add_argument("--model-id", default=None,
                        help="Identifiant du modèle (backend diffusion uniquement).")
    parser.add_argument("--output-dir", default="outputs", help="Dossier de sortie.")
    parser.add_argument("-q", "--quiet", action="store_true", help="Réduire la verbosité.")
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)

    logging.basicConfig(
        level=logging.WARNING if args.quiet else logging.INFO,
        format="%(levelname)s | %(message)s",
    )

    backend_kwargs = {}
    if args.backend == "diffusion" and args.model_id:
        backend_kwargs["model_id"] = args.model_id

    config = PipelineConfig(
        style=args.style,
        backend=args.backend,
        width=args.width,
        height=args.height,
        seed=args.seed,
        num_images=args.num_images,
        make_video=not args.no_video,
        fps=args.fps,
        video_seconds=args.seconds,
        video_format=args.video_format,
        output_dir=args.output_dir,
        backend_kwargs=backend_kwargs,
    )

    try:
        result = Pipeline(config).run(args.prompt)
    except (ValueError, KeyError, ImportError) as exc:
        print(f"Erreur : {exc}", file=sys.stderr)
        return 1

    print("\n✅ Terminé.")
    print(f"   Style          : {result.prompt.style_name}")
    print(f"   Images         : {', '.join(str(p) for p in result.image_paths)}")
    if result.video_path:
        print(f"   Vidéo          : {result.video_path}")
    print(f"   Métadonnées    : {result.metadata_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
