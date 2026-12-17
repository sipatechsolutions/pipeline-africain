# Pipeline Africain 🎨🎬

[![Tests](https://github.com/sipatechsolutions/pipeline-africain/actions/workflows/tests.yml/badge.svg)](https://github.com/sipatechsolutions/pipeline-africain/actions/workflows/tests.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![Licence : MIT](https://img.shields.io/badge/licence-MIT-green)

🇬🇧 [English version](README.en.md)

**Un pipeline en Python qui génère des images et des vidéos au style africain à partir de simples prompts texte.**

À partir d'une phrase comme _« un marché animé au lever du soleil »_, le pipeline
enrichit automatiquement le prompt selon un **style visuel africain** (kente,
ndebele, adinkra, sahel, bogolan…), génère une ou plusieurs **images**, puis les
anime pour produire une **vidéo** (effet Ken Burns ou fondu enchaîné).

Le projet est conçu pour être **pédagogique et modulaire** : chaque étape du
pipeline (construction du prompt → génération d'images → génération de vidéo) est
isolée dans son propre module, et deux moteurs de génération interchangeables
sont proposés.

---

## 🖼️ Aperçu

Exemples générés par le pipeline (moteur `demo`, un style par image) :

| Sahel | Kente | Ndebele |
|:---:|:---:|:---:|
| ![Style Sahel](docs/images/sahel.png) | ![Style Kente](docs/images/kente.png) | ![Style Ndebele](docs/images/ndebele.png) |
| _« un marché animé au lever du soleil »_ | _« un motif textile traditionnel »_ | _« une peinture murale géométrique »_ |

| Adinkra | Bogolan (mudcloth) | Vidéo (effet Ken Burns) |
|:---:|:---:|:---:|
| ![Style Adinkra](docs/images/adinkra.png) | ![Style Bogolan](docs/images/mudcloth.png) | ![Démo vidéo](docs/images/demo-video.gif) |
| _« des symboles de sagesse akan »_ | _« un tissu bogolan malien »_ | _« un baobab au coucher du soleil »_ |

> Ces visuels sont produits **sans GPU ni modèle lourd**, par le moteur procédural
> (`demo`). Avec le moteur `diffusion` (Stable Diffusion), les mêmes prompts
> produisent des images photoréalistes.

---

## ✨ Fonctionnalités

- **Texte → Image** : génération d'images à partir d'un prompt, avec 5 styles africains prédéfinis.
- **Image → Vidéo** : animation des images (zoom/panoramique Ken Burns, ou fondu enchaîné entre plusieurs images).
- **Prompt engineering** : enrichissement automatique du prompt (mots-clés de style + de qualité) et *negative prompt*.
- **Deux moteurs interchangeables** :
  - `demo` — art procédural (Pillow + NumPy), **fonctionne partout, sans GPU ni téléchargement** ;
  - `diffusion` — vrai modèle *texte → image* (Stable Diffusion via `diffusers`), optionnel.
- **Reproductibilité** : contrôle par graine (`--seed`) et export des **métadonnées JSON** de chaque génération.
- **Interface en ligne de commande** claire, et **API Python** utilisable comme bibliothèque.
- **Tests automatisés** (`pytest`), lancés à chaque push avec GitHub Actions (Python 3.10 à 3.13).

---

## 🧠 Comment ça marche

```
        Prompt texte                Style choisi
   « un baobab dans la savane »        (sahel)
              │                           │
              ▼                           ▼
      ┌───────────────────────────────────────┐
      │  1. PromptBuilder                      │   → prompt enrichi + negative prompt
      └───────────────────────────────────────┘
              │
              ▼
      ┌───────────────────────────────────────┐
      │  2. ImageBackend (demo | diffusion)    │   → image(s) .png
      └───────────────────────────────────────┘
              │
              ▼
      ┌───────────────────────────────────────┐
      │  3. VideoGenerator (Ken Burns/fondu)   │   → vidéo .mp4 / .gif
      └───────────────────────────────────────┘
              │
              ▼
        outputs/  (images + vidéo + métadonnées .json)
```

**Idée clé** : un modèle ne « devine » pas un style. On le décrit explicitement
(mots-clés, palette de couleurs, motifs), et une « vidéo » n'est qu'une séquence
d'images écrite à une cadence donnée. Le pipeline rend ces concepts concrets.

---

## 🛠️ Technologies utilisées

| Domaine | Outils |
|---|---|
| Langage | **Python 3.10+** |
| Traitement d'images | **Pillow (PIL)**, **NumPy** |
| Génération de vidéo | **imageio** / **imageio-ffmpeg** (MP4), Pillow (GIF) |
| Modèle texte → image (optionnel) | **Stable Diffusion** via **diffusers**, **PyTorch**, **transformers** |
| CLI | **argparse** |
| Tests et CI | **pytest**, **GitHub Actions** |

---

## 📁 Structure du projet

```
pipeline-africain/
├── main.py                       # Point d'entrée simple
├── requirements.txt              # Dépendances de base (mode démo)
├── requirements-diffusion.txt    # Dépendances optionnelles (Stable Diffusion)
├── pipeline_africain/            # Le paquet Python
│   ├── styles.py                 # Presets de styles (palettes, motifs, mots-clés)
│   ├── prompt_builder.py         # Enrichissement du prompt
│   ├── image_generator.py        # Moteurs demo + diffusion
│   ├── video_generator.py        # Ken Burns + fondu enchaîné
│   ├── pipeline.py               # Orchestration texte → image → vidéo
│   └── cli.py                    # Interface en ligne de commande
├── examples/                     # Exemples de prompts et script de lot
├── tests/                        # Tests (pytest)
└── outputs/                      # Fichiers générés (images, vidéos, JSON)
```

---

## 🚀 Installation

### 1. Cloner le dépôt

```bash
git clone https://github.com/sipatechsolutions/pipeline-africain.git
cd pipeline-africain
```

### 2. Créer un environnement virtuel (recommandé)

```bash
python -m venv .venv
source .venv/bin/activate        # Windows : .venv\Scripts\activate
```

### 3. Installer les dépendances

```bash
pip install -r requirements.txt
```

> 💡 Le **mode démo** fonctionne immédiatement, sans GPU ni téléchargement de modèle.
> Pour utiliser le vrai moteur Stable Diffusion (optionnel, plusieurs Go) :
> `pip install -r requirements-diffusion.txt`

---

## ▶️ Lancement

### Utilisation la plus simple

```bash
python main.py "un marché animé au lever du soleil"
```

Cette commande génère, dans le dossier `outputs/` :

- une **image** `.png`,
- une **vidéo** `.mp4` (animation de l'image),
- un fichier **`.json`** décrivant la génération (prompt, style, graine…).

### Choisir un style

```bash
python main.py "un baobab centenaire dans la savane" --style sahel
```

Styles disponibles : `kente`, `ndebele`, `adinkra`, `sahel`, `mudcloth`.

### Générer plusieurs images et une vidéo à fondu enchaîné

```bash
python main.py "danseuse en tenue traditionnelle" --style ndebele --num-images 3
```

### Options utiles

| Option | Description | Défaut |
|---|---|---|
| `--style` | Style visuel (`kente`, `ndebele`, `adinkra`, `sahel`, `mudcloth`) | `kente` |
| `--backend` | Moteur de génération (`demo` ou `diffusion`) | `demo` |
| `--width`, `--height` | Dimensions des images (px) | `768` |
| `--num-images` | Nombre d'images à générer | `1` |
| `--seed` | Graine aléatoire (reproductibilité) | `42` |
| `--seconds` | Durée de la vidéo (secondes) | `4.0` |
| `--fps` | Images par seconde de la vidéo | `24` |
| `--video-format` | Format vidéo (`mp4` ou `gif`) | `mp4` |
| `--no-video` | Ne générer que les images | — |
| `--output-dir` | Dossier de sortie | `outputs` |

Aide complète :

```bash
python main.py --help
```

### Utiliser le vrai moteur Stable Diffusion (optionnel)

```bash
pip install -r requirements-diffusion.txt
python main.py "un masque cérémoniel en bois sculpté" --style adinkra --backend diffusion
```

---

## 🧩 Exemples

### En ligne de commande

```bash
# Coucher de soleil sur la savane, vidéo de 5 secondes
python main.py "un village au bord du fleuve Niger" --style sahel --seconds 5

# Motif textile, 4 variations, sans vidéo
python main.py "motif textile traditionnel" --style kente --num-images 4 --no-video

# Sortie en GIF plutôt qu'en MP4
python main.py "une danseuse en mouvement" --style ndebele --video-format gif
```

### En Python (comme bibliothèque)

```python
from pipeline_africain import Pipeline, PipelineConfig

config = PipelineConfig(
    style="sahel",
    backend="demo",
    num_images=1,
    make_video=True,
    video_format="mp4",
    output_dir="outputs",
)

result = Pipeline(config).run("un baobab centenaire au coucher du soleil")

print("Image :", result.image_paths[0])
print("Vidéo :", result.video_path)
print("Prompt enrichi :", result.prompt.positive)
```

### Génération par lot

Un script d'exemple parcourt un fichier de prompts et applique plusieurs styles :

```bash
python examples/run_batch.py
```

---

## 🧪 Tests

```bash
pip install pytest
pytest -q
```

Les tests couvrent la gestion des styles, la construction du prompt, le module
vidéo (nombre de frames, dimensions, export), l'interface en ligne de commande,
le pipeline de bout en bout et la **reproductibilité** (même graine → même image).
Ils sont lancés automatiquement à chaque push et pull request via GitHub Actions.

---

## 🗺️ Pistes d'amélioration

- Interpolation temporelle plus riche (modèles de *frame interpolation*).
- Ajout d'un modèle de *super-résolution* pour agrandir les images.
- Interface web (Streamlit / Gradio) pour tester les prompts en direct.
- Fine-tuning (LoRA) d'un modèle de diffusion sur un corpus d'art africain.

---

## 📄 Licence

Distribué sous licence **MIT**. Voir le fichier [`LICENSE`](LICENSE).

---

## 🌍 À propos

Projet développé dans le cadre d'une démonstration de pipeline de génération
d'images et de vidéos. Les visuels produits en mode démo sont des créations
**abstraites et procédurales** inspirées d'esthétiques africaines ; ils ne
reproduisent aucune œuvre existante.
