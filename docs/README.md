# Sito di studio

Il repo si legge anche come sito: menu per cartelle, pagina **Argomenti** e **Grafo** cliccabile.
Sphinx + MyST-NB + `sphinx-book-theme`. La sorgente è la radice del repo; qui c'è solo la configurazione.

## Vederlo in locale

```bash
python -m venv .venv
.venv/bin/pip install -r docs/requirements.txt          # Windows: .venv\Scripts\pip
.venv/bin/sphinx-autobuild -c docs . _build/html        # apri http://127.0.0.1:8000
```

`sphinx-autobuild` ricostruisce a ogni salvataggio. Build singola: `sphinx-build -c docs . _build/html`,
poi apri `_build/html/docs/index.html`. Il grafo carica `vis-network` da unpkg, quindi serve internet.

I notebook **non vengono eseguiti** durante la build (`nb_execution_mode = "off"`): il sito mostra gli
output salvati nel file. Per vederli nel sito, esegui il notebook (sullo Spark) e committalo con gli output.

## Online (GitHub Pages)

`.github/workflows/docs.yml` builda e pubblica il sito a ogni push su `main`.
Va attivato una volta: *Settings → Pages → Build and deployment → Source: GitHub Actions*.
Con un repo privato serve un piano GitHub a pagamento, e il sito pubblicato è comunque
**pubblico**: non metterci nulla che non pubblicheresti.

## Aggiungere contenuti

- **Una nota**: un file `.md` in `notes/`; compare da sola nell'indice delle note.
- **Un demo**: un `.ipynb` in `demos/`; aggiungilo al `toctree` in `demos/index.md`.
- **Agganciarlo agli argomenti** (è quello che lo mette nel grafo):
  - nota: in cima al file
    ```yaml
    ---
    argomenti: [vit, dino]
    ---
    ```
  - notebook: nei metadati del notebook (Jupyter: *Edit → Notebook metadata*; VS Code: apri il file come JSON)
    `"argomenti": ["dicom", "linear-probing"]`
- **Un argomento nuovo o un collegamento tra argomenti**: `docs/argomenti.yml`.
  Se un contenuto usa un id che non esiste, la build lo segnala con un warning.

## File

- `conf.py`: configurazione Sphinx
- `argomenti.yml`: la mappa degli argomenti e dei loro collegamenti
- `_ext/concept_graph.py`: estensione che genera la pagina Argomenti e i dati del grafo
- `_static/concept_graph.js`: disegna il grafo
- `index.md`, `argomenti.md`, `grafo.md`: pagine del sito
