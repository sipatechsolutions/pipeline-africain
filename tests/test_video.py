"""Tests du module vidéo : nombre de frames, dimensions et écriture du fichier."""

from pathlib import Path

import pytest
from PIL import Image

from pipeline_africain.video_generator import crossfade_frames, ken_burns_frames, save_video


def _img(color, size=(64, 48)):
    return Image.new("RGB", size, color)


def test_ken_burns_garde_le_nombre_et_la_taille():
    frames = ken_burns_frames(_img("red"), num_frames=10)
    assert len(frames) == 10
    assert all(f.size == (64, 48) for f in frames)


def test_crossfade_nombre_de_frames():
    # 2 images : (hold + fade) frames par image
    frames = crossfade_frames([_img("red"), _img("blue")], hold=3, fade=2)
    assert len(frames) == 2 * (3 + 2)


def test_crossfade_une_seule_image_sans_fondu():
    frames = crossfade_frames([_img("red")], hold=4, fade=5)
    assert len(frames) == 4


def test_crossfade_liste_vide_leve_erreur():
    with pytest.raises(ValueError):
        crossfade_frames([])


def test_crossfade_redimensionne_les_images():
    frames = crossfade_frames([_img("red", (64, 48)), _img("blue", (32, 32))], hold=1, fade=1)
    assert all(f.size == (64, 48) for f in frames)


def test_save_video_gif(tmp_path: Path):
    path = save_video([_img("red"), _img("blue")], tmp_path / "clip.gif", fps=4)
    assert path.suffix == ".gif"
    assert path.exists() and path.stat().st_size > 0
