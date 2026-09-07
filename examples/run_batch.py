"""Exemple : générer un lot d'images/vidéos à partir d'un fichier de prompts.

Usage :
    python examples/run_batch.py
"""

from pathlib import Path

from pipeline_africain import Pipeline, PipelineConfig

STYLES = ["kente", "sahel", "ndebele"]
PROMPTS_FILE = Path(__file__).parent / "prompts.txt"


def main() -> None:
    prompts = [ligne.strip() for ligne in PROMPTS_FILE.read_text(encoding="utf-8").splitlines() if ligne.strip()]

    for i, prompt in enumerate(prompts):
        style = STYLES[i % len(STYLES)]
        config = PipelineConfig(
            style=style,
            backend="demo",
            width=640,
            height=640,
            seed=100 + i,
            make_video=True,
            video_format="gif",
            video_seconds=3.0,
            output_dir="outputs/batch",
        )
        result = Pipeline(config).run(prompt)
        print(f"[{style:8}] {prompt} -> {result.video_path}")


if __name__ == "__main__":
    main()
