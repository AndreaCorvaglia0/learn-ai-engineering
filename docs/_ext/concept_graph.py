"""Estensione Sphinx: mappa degli argomenti e grafo navigabile.

Gli argomenti sono definiti in `docs/argomenti.yml` (id, nome, descrizione, collegati).
Ogni contenuto (nota .md o notebook .ipynb) si aggancia a uno o più argomenti con il
metadato `argomenti`:

- nota .md, front matter:          argomenti: [vit, dino]
- notebook, metadati del notebook: "argomenti": ["dicom", "linear-probing"]

L'estensione fornisce:
- la direttiva ``{argomenti}``: elenco degli argomenti con i contenuti agganciati;
- `_static/concept_graph.json`, letto da `_static/concept_graph.js` nella pagina del grafo.

Nodi del grafo = argomenti + contenuti (le pagine indice e di servizio sono escluse).
Archi = argomento-argomento ("collegati"), argomento->contenuto, contenuto->contenuto
(link interni tra pagine).
"""

from __future__ import annotations

import json
import posixpath
from pathlib import Path

import yaml
from docutils import nodes
from docutils.parsers.rst import Directive
from sphinx import addnodes
from sphinx.util import logging

logger = logging.getLogger(__name__)

GRAPH_PAGE = "docs/grafo"
TOPICS_PAGE = "docs/argomenti"
VIS_NETWORK = "https://unpkg.com/vis-network@9.1.9/standalone/umd/vis-network.min.js"
SERVICE_PAGES = {"README", "backlog", "log"}


# --------------------------------------------------------------------------- dati


def _load_topics(app) -> list[dict]:
    path = Path(app.confdir) / "argomenti.yml"
    if not path.exists():
        return []
    topics = yaml.safe_load(path.read_text(encoding="utf-8")) or []
    ids = {t["id"] for t in topics}
    for t in topics:
        t.setdefault("nome", t["id"])
        t.setdefault("descrizione", "")
        t["collegati"] = [c for c in (t.get("collegati") or []) if c in ids]
        for c in t.get("collegati") or []:
            if c not in ids:
                logger.warning(f"argomenti.yml: '{t['id']}' collegato a '{c}' che non esiste")
    return topics


def _page_topics(env, docname: str) -> list[str]:
    """Legge il metadato `argomenti` (lista YAML dal front matter, o JSON dai notebook)."""
    raw = env.metadata.get(docname, {}).get("argomenti")
    if raw is None:
        return []
    if isinstance(raw, (list, tuple)):
        return [str(x).strip() for x in raw]
    raw = str(raw).strip()
    try:
        val = json.loads(raw)
        if isinstance(val, list):
            return [str(x).strip() for x in val]
    except ValueError:
        pass
    return [x.strip().strip("'\"") for x in raw.strip("[]").split(",") if x.strip()]


def _is_content(app, docname: str) -> bool:
    if docname in SERVICE_PAGES or docname.startswith("docs/"):
        return False
    return not docname.endswith("/index")


def _title(env, docname: str) -> str:
    t = env.titles.get(docname)
    return t.astext() if t is not None else docname.rsplit("/", 1)[-1]


def _resolve(docname: str, target: str, found: set[str]) -> str | None:
    target = target.split("#", 1)[0].strip()
    if not target or "://" in target or target.startswith("mailto:"):
        return None
    for suffix in (".html", ".md", ".ipynb", ".rst"):
        if target.endswith(suffix):
            target = target[: -len(suffix)]
            break
    if target.startswith("/"):
        cand = target.lstrip("/")
    else:
        cand = posixpath.normpath(posixpath.join(posixpath.dirname(docname), target))
    return cand if cand in found else None


def _topic_anchor(topic_id: str) -> str:
    return f"arg-{topic_id}"


# --------------------------------------------------------------- raccolta dei link


def _purge(app, env, docname):
    getattr(env, "concept_graph_links", {}).pop(docname, None)


def _merge(app, env, docnames, other):
    if not hasattr(env, "concept_graph_links"):
        env.concept_graph_links = {}
    env.concept_graph_links.update(getattr(other, "concept_graph_links", {}))


def _collect(app, doctree):
    env = app.env
    if not hasattr(env, "concept_graph_links"):
        env.concept_graph_links = {}
    targets = set()
    for node in doctree.findall(addnodes.pending_xref):
        if node.get("reftype") in ("doc", "myst"):
            targets.add(node.get("reftarget", ""))
    for node in doctree.findall(nodes.reference):
        if node.get("refuri"):
            targets.add(node["refuri"])
    env.concept_graph_links[env.docname] = sorted(targets)


def _check_tags(app, env):
    """Avvisa se un contenuto usa un argomento che non esiste in argomenti.yml."""
    ids = {t["id"] for t in _load_topics(app)}
    for d in sorted(env.found_docs):
        for t in _page_topics(env, d):
            if t not in ids:
                logger.warning(f"{d}: argomento '{t}' non definito in docs/argomenti.yml")
    return []


# ---------------------------------------------------------- direttiva {argomenti}


class argomenti_placeholder(nodes.General, nodes.Element):
    pass


class ArgomentiDirective(Directive):
    has_content = False

    def run(self):
        return [argomenti_placeholder("")]


def _fill_placeholder(app, doctree, fromdocname):
    env = app.env
    topics = _load_topics(app)
    by_id = {t["id"]: t for t in topics}
    pages: dict[str, list[str]] = {t["id"]: [] for t in topics}
    for d in sorted(env.found_docs):
        for t in _page_topics(env, d):
            if t in pages:
                pages[t].append(d)

    def link(docname, text):
        ref = nodes.reference("", text, internal=True,
                              refuri=app.builder.get_relative_uri(fromdocname, docname))
        return ref

    for ph in list(doctree.findall(argomenti_placeholder)):
        out = []
        for t in topics:
            box = nodes.container(ids=[_topic_anchor(t["id"])], classes=["argomento"])
            box += nodes.rubric("", t["nome"])
            if t["descrizione"]:
                box += nodes.paragraph("", t["descrizione"])
            if t["collegati"]:
                para = nodes.paragraph("", "Collegato a: ")
                for i, c in enumerate(t["collegati"]):
                    if i:
                        para += nodes.Text(", ")
                    para += nodes.reference(
                        "", by_id[c]["nome"], internal=True,
                        refuri="#" + _topic_anchor(c))
                box += para
            if pages[t["id"]]:
                lst = nodes.bullet_list()
                for d in pages[t["id"]]:
                    item = nodes.list_item()
                    item += nodes.paragraph("", "", link(d, _title(env, d)))
                    lst += item
                box += lst
            else:
                box += nodes.paragraph("", "", nodes.emphasis("", "Ancora nessun contenuto."))
            out.append(box)
        ph.replace_self(out)


# ------------------------------------------------------------------------- grafo


def _write_graph(app, exception):
    if exception is not None or app.builder.format != "html":
        return
    env = app.env
    found = set(env.found_docs)
    topics = _load_topics(app)
    topic_ids = {t["id"] for t in topics}

    base = posixpath.dirname(app.builder.get_target_uri(GRAPH_PAGE))

    def rel(docname, anchor=""):
        uri = posixpath.relpath(app.builder.get_target_uri(docname), base or ".")
        return uri + (f"#{anchor}" if anchor else "")

    content = sorted(d for d in found if _is_content(app, d))

    out_nodes = [
        {"id": f"topic:{t['id']}", "label": t["nome"], "kind": "argomento",
         "title": t["descrizione"], "url": rel(TOPICS_PAGE, _topic_anchor(t["id"]))}
        for t in topics
    ]
    out_nodes += [
        {"id": d, "label": _title(env, d), "kind": "contenuto",
         "group": d.split("/", 1)[0], "title": d, "url": rel(d)}
        for d in content
    ]

    edges = []
    seen_pairs = set()
    for t in topics:
        for c in t["collegati"]:
            pair = tuple(sorted((t["id"], c)))
            if pair not in seen_pairs:
                seen_pairs.add(pair)
                edges.append({"from": f"topic:{pair[0]}", "to": f"topic:{pair[1]}",
                              "kind": "collegati"})
    for d in content:
        for t in _page_topics(env, d):
            if t in topic_ids:
                edges.append({"from": f"topic:{t}", "to": d, "kind": "argomento"})
    content_set = set(content)
    links = set()
    for src, targets in getattr(env, "concept_graph_links", {}).items():
        if src not in content_set:
            continue
        for target in targets:
            dst = _resolve(src, target, found)
            if dst and dst != src and dst in content_set:
                links.add((src, dst))
    edges += [{"from": s, "to": t, "kind": "link"} for s, t in sorted(links)]

    out = Path(app.outdir) / "_static" / "concept_graph.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"nodes": out_nodes, "edges": edges},
                              ensure_ascii=False, indent=1), encoding="utf-8")


def _page_js(app, pagename, templatename, context, doctree):
    if pagename == GRAPH_PAGE:
        app.add_js_file(VIS_NETWORK)
        app.add_js_file("concept_graph.js")


def _always_outdated(app, env, added, changed, removed):
    # La pagina degli argomenti dipende dai metadati di tutte le altre: rigenerala sempre.
    return [TOPICS_PAGE] if TOPICS_PAGE in env.found_docs else []


def setup(app):
    app.connect("env-get-outdated", _always_outdated)
    app.add_node(argomenti_placeholder)
    app.add_directive("argomenti", ArgomentiDirective)
    app.connect("env-purge-doc", _purge)
    app.connect("env-merge-info", _merge)
    app.connect("doctree-read", _collect)
    app.connect("env-updated", _check_tags)
    app.connect("doctree-resolved", _fill_placeholder)
    app.connect("html-page-context", _page_js)
    app.connect("build-finished", _write_graph)
    return {"version": "0.2", "parallel_read_safe": True, "parallel_write_safe": True,
            "env_version": 2}
