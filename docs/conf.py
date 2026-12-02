"""Configurazione Sphinx del sito di studio.

La sorgente è la radice del repo (così notes/, demos/ e riferimenti/ restano dove sono);
questa cartella contiene solo la configurazione. Build:

    sphinx-build -c docs . _build/html
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "_ext"))

project = "AI engineering: percorso di studio"
author = "Andrea Corvaglia"
language = "it"

root_doc = "docs/index"

extensions = [
    "myst_nb",          # Markdown (MyST) + notebook .ipynb
    "concept_graph",    # docs/_ext/concept_graph.py: grafo navigabile
]

# I notebook NON vengono eseguiti durante la build: girano sullo Spark (GPU, dati locali),
# il sito mostra gli output salvati nel file.
nb_execution_mode = "off"

myst_enable_extensions = ["colon_fence", "dollarmath", "deflist"]
myst_heading_anchors = 3

exclude_patterns = [
    "_build", ".git", ".github", ".venv", "data", "mlruns",
    "**/.ipynb_checkpoints", "CLAUDE.md", "docs/README.md",
]

# I notebook di Bourke hanno salti nei livelli dei titoli e immagini remote: non sono errori nostri.
suppress_warnings = [
    "myst.header", "image.not_readable",
    "mystnb.unknown_mime_type", "misc.highlighting_failure", "toc.glob",
]

html_theme = "sphinx_book_theme"
html_title = "AI engineering"
html_static_path = ["_static"]
html_theme_options = {
    "repository_url": "https://github.com/AndreaCorvaglia0/learn-ai-engineering",
    "use_repository_button": True,
    "show_toc_level": 2,
    "navigation_with_keys": False,
}
