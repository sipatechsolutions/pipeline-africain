"""Point d'entrée simple.

Utilisation en ligne de commande :

    python main.py "un marché animé au lever du soleil" --style sahel

Ou en tant que bibliothèque :

    from pipeline_africain import Pipeline, PipelineConfig
    Pipeline(PipelineConfig(style="kente")).run("un masque cérémoniel")
"""

from pipeline_africain.cli import main

if __name__ == "__main__":
    raise SystemExit(main())
