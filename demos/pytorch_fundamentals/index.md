# PyTorch fundamentals

Materiale di studio, **non scritto da me**: i notebook di Daniel Bourke,
[*Learn PyTorch for Deep Learning: Zero to Mastery*](https://github.com/mrdbourke/pytorch-deep-learning)
(versione online: [learnpytorch.io](https://www.learnpytorch.io/)).
Copyright (c) 2021 Daniel Bourke, licenza MIT ([`LICENSE`](LICENSE)). Copiati al commit `a165520`;
l'unica modifica è la cella iniziale di attribuzione.

## Percorso minimo

L'obiettivo è arrivare a scrivere da solo un probe lineare e una piccola testa MLP sopra
embedding congelati (RAD-DINO). Non serve leggere tutto: questi sono i pezzi necessari.

| Notebook | Sezioni da fare | Perché mi serve |
|---|---|---|
| [00 · Fundamentals](00_pytorch_fundamentals.ipynb) | tensori, datatype, operazioni, *shape errors*, reshape/squeeze, indexing, NumPy, riproducibilità, GPU | gli embedding sono tensori `[N, 768]`; quasi tutti i bug sono di shape, dtype o device |
| [01 · Workflow](01_pytorch_workflow.ipynb) | 1–6 | lo schema di ogni training: dati → `nn.Module` → loss + optimizer → training/test loop → salvataggio |
| [02 · Classification](02_pytorch_classification.ipynb) | 0–4, 6 (non-linearità) | il probe lineare *è* questo modello binario; la sezione 6 è la differenza tra probe e MLP |
| [04 · Custom datasets](04_pytorch_custom_datasets.ipynb) | 5 (`Dataset` custom, `DataLoader`), 8 (curve di loss, overfitting) | per caricare i DICOM a batch; l'overfitting con pochi eventi |
| [06 · Transfer learning](06_pytorch_transfer_learning.ipynb) | 3.4 (congelare il modello base e cambiare la testa) | è il linear probe, visto dal lato PyTorch |

Facoltativo: [03 · Computer vision](03_pytorch_computer_vision.ipynb) (CNN, `DataLoader` per immagini).

## Come usarli

Leggi, esegui, poi **chiudi il notebook e riscrivi il pezzo da solo** in un mio demo:
gli esercizi alla fine di ogni capitolo vanno bene. Le cose specifiche del mio caso
(split per paziente, label permutate, calibrazione) non ci sono: le aggiungo io.

```{toctree}
:hidden:
:maxdepth: 1

00_pytorch_fundamentals
01_pytorch_workflow
02_pytorch_classification
03_pytorch_computer_vision
04_pytorch_custom_datasets
06_pytorch_transfer_learning
```
