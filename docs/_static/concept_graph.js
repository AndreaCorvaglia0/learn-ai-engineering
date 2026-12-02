// Disegna il grafo argomenti/contenuti (dati prodotti da docs/_ext/concept_graph.py).
(function () {
  const script = document.currentScript;
  const dataUrl = new URL("concept_graph.json", script.src);

  function cssVar(name, fallback) {
    const v = getComputedStyle(document.documentElement).getPropertyValue(name).trim();
    return v || fallback;
  }

  // colori dei contenuti per cartella
  const palette = { demos: "#d79b00", notes: "#82b366", projects: "#9673a6" };
  const topicColor = "#6c8ebf";

  function draw(data) {
    const el = document.getElementById("concept-graph");
    if (!el || typeof vis === "undefined") return;
    const text = cssVar("--pst-color-text-base", "#222");
    const muted = cssVar("--pst-color-text-muted", "#888");

    const nodes = new vis.DataSet(data.nodes.map((n) => {
      const isTopic = n.kind === "argomento";
      const c = isTopic ? topicColor : (palette[n.group] || "#bbb");
      return {
        id: n.id, label: n.label, url: n.url, title: n.title || n.label,
        shape: isTopic ? "box" : "dot",
        size: isTopic ? undefined : 10,
        margin: isTopic ? 8 : undefined,
        color: { background: isTopic ? c : c, border: c,
                 highlight: { background: c, border: text } },
        font: isTopic ? { color: "#fff", size: 16, bold: true } : { color: text, size: 13 },
        mass: isTopic ? 2 : 1,
      };
    }));
    const edges = new vis.DataSet(data.edges.map((e, i) => ({
      id: i, from: e.from, to: e.to,
      arrows: e.kind === "collegati" ? "" : "to",
      dashes: e.kind === "link",
      width: e.kind === "collegati" ? 2.5 : 1,
      color: { color: e.kind === "collegati" ? topicColor : muted,
               opacity: e.kind === "link" ? 0.5 : 0.85 },
      length: e.kind === "collegati" ? 180 : 110,
    })));

    const network = new vis.Network(el, { nodes, edges }, {
      physics: { solver: "forceAtlas2Based",
                 forceAtlas2Based: { gravitationalConstant: -60, springLength: 120 },
                 stabilization: { iterations: 400 } },
      interaction: { hover: true, tooltipDelay: 150 },
    });
    network.once("stabilizationIterationsDone", () => {
      network.setOptions({ physics: false });
      network.fit({ animation: false });
    });
    network.on("click", (p) => {
      if (p.nodes.length) {
        const n = nodes.get(p.nodes[0]);
        if (n && n.url) window.location.href = n.url;
      }
    });
    network.on("hoverNode", () => { el.style.cursor = "pointer"; });
    network.on("blurNode", () => { el.style.cursor = "default"; });
    window.__conceptGraph = network;

    const legend = document.getElementById("concept-graph-legend");
    if (legend) {
      const groups = Object.entries(palette)
        .filter(([g]) => data.nodes.some((n) => n.group === g))
        .map(([g, c]) => `<span style="color:${c}">●</span> ${g}`);
      legend.innerHTML = [`<span style="color:${topicColor}">■</span> argomento`, ...groups]
        .join(" &nbsp; ");
    }
  }

  function start() {
    fetch(dataUrl).then((r) => r.json()).then(draw).catch((e) => {
      const el = document.getElementById("concept-graph");
      if (el) el.textContent = "Grafo non disponibile: " + e;
    });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start);
  else start();
})();
