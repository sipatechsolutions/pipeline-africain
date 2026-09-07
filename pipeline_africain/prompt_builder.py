"""Construction (prompt engineering) du prompt final.

On part du prompt libre de l'utilisateur (« un marché animé au lever du
soleil ») et on le transforme en un prompt enrichi qui oriente le générateur
vers le style africain choisi, tout en ajoutant des mots-clés de qualité et un
« negative prompt » (ce que l'on ne veut PAS voir).

C'est le cœur conceptuel d'un pipeline de génération : le modèle ne « devine »
pas le style, on le lui décrit précisément.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import List

from .styles import Style, get_style

# Mots-clés génériques de qualité, indépendants du style.
QUALITY_KEYWORDS: List[str] = [
    "haute qualité",
    "détails nets",
    "composition équilibrée",
    "éclairage soigné",
]

# Ce que l'on cherche à éviter (utile pour les modèles de diffusion).
DEFAULT_NEGATIVE: List[str] = [
    "flou",
    "basse résolution",
    "déformé",
    "artefacts",
    "watermark",
    "texte illisible",
]


@dataclass
class BuiltPrompt:
    """Résultat de la construction du prompt."""

    subject: str          # le sujet d'origine (nettoyé)
    style_name: str       # nom lisible du style
    positive: str         # prompt final envoyé au générateur
    negative: str         # negative prompt
    keywords: List[str]   # liste des mots-clés injectés

    def as_dict(self) -> dict:
        return {
            "subject": self.subject,
            "style": self.style_name,
            "positive": self.positive,
            "negative": self.negative,
            "keywords": self.keywords,
        }


class PromptBuilder:
    """Assemble un prompt enrichi à partir d'un sujet et d'un style."""

    def __init__(self, style: str = "kente", extra_negative: List[str] | None = None):
        self.style: Style = get_style(style)
        self.extra_negative = extra_negative or []

    def build(self, subject: str) -> BuiltPrompt:
        subject_clean = " ".join((subject or "").split()).strip()
        if not subject_clean:
            raise ValueError("Le prompt (sujet) ne peut pas être vide.")

        keywords = [*self.style.keywords, *QUALITY_KEYWORDS]
        positive = f"{subject_clean}, dans un style {self.style.name} : " + ", ".join(keywords)
        negative = ", ".join([*DEFAULT_NEGATIVE, *self.extra_negative])

        return BuiltPrompt(
            subject=subject_clean,
            style_name=self.style.name,
            positive=positive,
            negative=negative,
            keywords=keywords,
        )
