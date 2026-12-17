"""Tests de l'interface en ligne de commande."""

from pathlib import Path

import pytest

from pipeline_africain.cli import build_parser, main


def test_cli_genere_image_et_metadonnees(tmp_path: Path):
    code = main([
        "un baobab", "--style", "sahel", "--width", "64", "--height", "64",
        "--no-video", "--output-dir", str(tmp_path), "-q",
    ])
    assert code == 0
    assert list(tmp_path.rglob("*.png")), "aucune image produite"
    assert list(tmp_path.rglob("*.json")), "aucune métadonnée produite"


def test_cli_refuse_un_style_inconnu():
    with pytest.raises(SystemExit):
        build_parser().parse_args(["un baobab", "--style", "inexistant"])


def test_cli_valeurs_par_defaut():
    args = build_parser().parse_args(["un baobab"])
    assert args.style == "kente"
    assert args.backend == "demo"
    assert args.seed == 42
