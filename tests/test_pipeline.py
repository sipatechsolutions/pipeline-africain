"""Tests du pipeline (exécutables avec pytest ou directement).

Ils vérifient les briques sans dépendre d'un modèle d'IA lourd : c'est tout
l'intérêt du backend « demo ».
"""

from pathlib import Path

import pytest

from pipeline_africain.prompt_builder import PromptBuilder
from pipeline_africain.styles import get_style, list_styles
from pipeline_africain.pipeline import Pipeline, PipelineConfig


def test_styles_non_vide():
    assert "kente" in list_styles()
    assert get_style("KENTE").name == "Kente"


def test_style_inconnu_leve_erreur():
    with pytest.raises(KeyError):
        get_style("inexistant")


def test_prompt_builder_enrichit():
    built = PromptBuilder(style="sahel").build("un baobab dans la savane")
    assert "baobab" in built.positive
    assert built.style_name == "Sahel"
    assert built.negative  # negative prompt non vide
    assert len(built.keywords) >= 5


def test_prompt_vide_leve_erreur():
    with pytest.raises(ValueError):
        PromptBuilder().build("   ")


def test_pipeline_demo_produit_les_fichiers(tmp_path: Path):
    config = PipelineConfig(
        style="kente",
        backend="demo",
        width=128,
        height=128,
        num_images=2,
        make_video=True,
        video_format="gif",
        fps=8,
        video_seconds=1.0,
        output_dir=str(tmp_path),
    )
    result = Pipeline(config).run("un masque cérémoniel")

    assert len(result.image_paths) == 2
    for p in result.image_paths:
        assert p.exists() and p.stat().st_size > 0
    assert result.video_path is not None and result.video_path.exists()
    assert result.metadata_path.exists()


def test_pipeline_reproductible(tmp_path: Path):
    def gen(out):
        cfg = PipelineConfig(backend="demo", width=96, height=96, make_video=False,
                             seed=7, output_dir=str(out))
        return Pipeline(cfg).run("scène de marché").image_paths[0].read_bytes()

    assert gen(tmp_path / "a") == gen(tmp_path / "b")


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-v"]))
