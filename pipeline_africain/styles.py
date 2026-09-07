"""Presets de styles « africains ».

Chaque style regroupe :

- ``keywords`` : mots-clés ajoutés au prompt pour orienter un modèle de diffusion ;
- ``palette``  : une palette de couleurs (utilisée par le mode démo pour peindre
  des visuels cohérents sans modèle d'IA lourd) ;
- ``motif``    : le type de motif géométrique dessiné en mode démo.

L'idée pédagogique : montrer qu'un « style » n'est pas magique. C'est un
ensemble de descripteurs textuels (pour guider le modèle) et de choix
visuels (couleurs, motifs) que l'on paramètre explicitement.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Tuple

# Un couleur = tuple RVB.
Color = Tuple[int, int, int]


@dataclass(frozen=True)
class Style:
    """Description d'un style visuel africain."""

    name: str
    description: str
    keywords: List[str]
    palette: List[Color]
    motif: str = "kente"  # kente | ndebele | adinkra | mudcloth | sunset


# ---------------------------------------------------------------------------
# Catalogue de styles.
# ---------------------------------------------------------------------------
STYLES: Dict[str, Style] = {
    "kente": Style(
        name="Kente",
        description="Tissage royal ashanti/éwé aux bandes géométriques vives.",
        keywords=[
            "motifs kente",
            "tissage ashanti",
            "bandes géométriques colorées",
            "or, rouge et vert",
            "art textile ouest-africain",
        ],
        palette=[(212, 160, 23), (193, 39, 45), (0, 122, 61), (20, 20, 20), (241, 224, 90)],
        motif="kente",
    ),
    "ndebele": Style(
        name="Ndebele",
        description="Peinture murale sud-africaine, formes anguleuses et contours noirs.",
        keywords=[
            "art ndebele",
            "peinture murale géométrique",
            "contours noirs marqués",
            "couleurs primaires saturées",
            "afrique australe",
        ],
        palette=[(0, 90, 170), (224, 60, 49), (247, 202, 24), (0, 158, 96), (245, 245, 245)],
        motif="ndebele",
    ),
    "adinkra": Style(
        name="Adinkra",
        description="Symboles akan imprimés, sagesse et proverbes, tons terre.",
        keywords=[
            "symboles adinkra",
            "estampes akan",
            "tons terre et indigo",
            "iconographie proverbiale",
            "ghana",
        ],
        palette=[(58, 38, 24), (140, 90, 44), (208, 180, 128), (36, 52, 74), (232, 220, 196)],
        motif="adinkra",
    ),
    "sahel": Style(
        name="Sahel",
        description="Coucher de soleil sur la savane, acacias, poussière dorée.",
        keywords=[
            "coucher de soleil sur la savane",
            "silhouettes d'acacias",
            "lumière dorée et poussiéreuse",
            "sahel",
            "photographie chaleureuse",
        ],
        palette=[(255, 176, 59), (232, 93, 4), (155, 34, 38), (60, 22, 66), (255, 221, 148)],
        motif="sunset",
    ),
    "mudcloth": Style(
        name="Bogolan (mudcloth)",
        description="Tissu bogolan malien, terre et écru, symboles tracés à la boue.",
        keywords=[
            "bogolan malien",
            "mudcloth",
            "symboles blancs sur fond terre",
            "textile artisanal",
            "afrique de l'ouest",
        ],
        palette=[(43, 30, 24), (94, 65, 47), (222, 205, 178), (20, 14, 11), (176, 141, 105)],
        motif="mudcloth",
    ),
}

DEFAULT_STYLE = "kente"


def list_styles() -> List[str]:
    """Retourne les identifiants de styles disponibles."""
    return list(STYLES.keys())


def get_style(name: str) -> Style:
    """Retourne le style demandé, ou lève ``KeyError`` avec un message clair."""
    key = (name or "").strip().lower()
    if key not in STYLES:
        dispo = ", ".join(list_styles())
        raise KeyError(f"Style inconnu : « {name} ». Styles disponibles : {dispo}.")
    return STYLES[key]
