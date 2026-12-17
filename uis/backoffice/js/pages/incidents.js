import { h } from "../dom.js";
import { analyzeIncidents, downloadResultsCsv } from "../api.js";

// Nombres para mostrar. Los códigos son los del BRIEFING; si llegara uno nuevo se
// muestra tal cual.
const CATEGORY_NAMES = {
  CUSTOMER_COMPLAINT: "Queja de cliente",
  EQUIPMENT: "Equipamiento",
  SUPPLY: "Abastecimiento",
  FOOD_QUALITY: "Calidad de alimentos",
  STAFF: "Personal",
};
const STATUS_NAMES = { OPEN: "Abierto", CLOSED: "Cerrado", DISCARDED: "Descartado" };
const SCORE_NAMES = {
  1: "Muy insatisfecho", 2: "Insatisfecho", 3: "Neutral", 4: "Satisfecho", 5: "Muy satisfecho",
};

const fmtPct = (p) => (p === null || p === undefined ? "–" : `${p.toFixed(1)}%`);

export function renderIncidents(root) {
  let lastFile = null;

  const status = h("div", { "aria-live": "polite" });
  const results = h("div");
  const input = h("input", { type: "file", accept: ".csv,text/csv", onchange: () => pick(input.files[0]) });
  const zone = h("label", { class: "dropzone" },
    h("strong", {}, "Arrastra aquí el archivo CSV"),
    h("span", { class: "muted" }, "o haz clic para elegirlo en tu ordenador"),
    input,
  );

  ["dragenter", "dragover"].forEach((name) =>
    zone.addEventListener(name, (e) => { e.preventDefault(); zone.classList.add("dragover"); }));
  ["dragleave", "drop"].forEach((name) =>
    zone.addEventListener(name, (e) => { e.preventDefault(); zone.classList.remove("dragover"); }));
  zone.addEventListener("drop", (e) => pick(e.dataTransfer.files[0]));

  root.append(
    h("h1", {}, "Análisis de incidencias"),
    h("p", { class: "muted" },
      "Sube el CSV de incidentes. El archivo se analiza en la API de Brasaland y no se envía a ningún servicio externo."),
    zone, status, results,
  );

  function setBusy(busy) {
    zone.setAttribute("aria-disabled", busy ? "true" : "false");
    input.disabled = busy;
  }

  async function pick(file) {
    if (!file) return;
    lastFile = file;
    results.replaceChildren();
    status.replaceChildren(h("p", {}, h("span", { class: "spinner", "aria-hidden": "true" }), `Analizando ${file.name}…`));
    setBusy(true);
    try {
      const data = await analyzeIncidents(file);
      status.replaceChildren();
      results.replaceChildren(...renderResults(data));
    } catch (error) {
      status.replaceChildren(
        h("div", { class: "notice error", role: "alert" },
          h("h2", {}, "No se pudo analizar el archivo"),
          h("p", {}, error.message),
          h("div", { class: "actions" },
            h("button", { class: "secondary", onclick: () => pick(lastFile) }, "Reintentar"))),
      );
    } finally {
      setBusy(false);
      input.value = ""; // permite volver a elegir el mismo archivo
    }
  }
}

function renderResults(data) {
  const sat = data.satisfaction;
  const invalidTypes = data.invalid_breakdown.filter((b) => b.count > 0);

  const downloadMessage = h("div", { "aria-live": "polite" });
  const downloadButton = h("button", {
    onclick: async () => {
      downloadButton.disabled = true;
      downloadMessage.replaceChildren();
      try { await downloadResultsCsv(); }
      catch (error) {
        downloadMessage.replaceChildren(h("div", { class: "notice error", role: "alert" }, error.message));
      } finally { downloadButton.disabled = false; }
    },
  }, "Descargar resultados (CSV)");

  const invalidNotice = data.invalid_records > 0
    ? h("div", { class: "notice warn", role: "status" },
        h("h2", {}, `${data.invalid_records} ${data.invalid_records === 1 ? "registro inválido excluido" : "registros inválidos excluidos"} del análisis`),
        h("p", {}, "Estos registros no entran en las cifras de abajo. Corrígelos en el archivo de origen:"),
        h("ul", {}, invalidTypes.map((b) => h("li", {}, `${b.description}: `, h("strong", {}, b.count)))),
        data.invalid_examples.length ? invalidTable(data) : null,
      )
    : h("div", { class: "notice ok", role: "status" }, "Todos los registros del archivo son válidos.");

  return [
    h("div", { class: "headline" },
      h("div", {}, h("h2", { style: "margin:0" }, data.source_file), h("span", { class: "muted" }, "Resultado del análisis")),
      downloadButton),
    downloadMessage,
    h("div", { class: "grid-kpi" },
      kpi("Registros en el archivo", data.total_records),
      kpi("Registros válidos", data.valid_records, fmtPct(data.valid_records * 100 / data.total_records)),
      kpi("Registros inválidos", data.invalid_records, fmtPct(data.invalid_records * 100 / data.total_records), "invalid"),
      kpi("Satisfacción media", sat.average === null ? "–" : sat.average.toFixed(2), "sobre 5.00 · casos cerrados"),
    ),
    invalidNotice,
    h("div", { class: "two-col" },
      h("section", { class: "card" }, h("h2", {}, "Por categoría (registros válidos)"),
        bars(data.by_category, CATEGORY_NAMES, true)),
      h("section", { class: "card" }, h("h2", {}, "Por estado (registros válidos)"),
        bars(data.by_status, STATUS_NAMES, false, true)),
    ),
    h("section", { class: "card" },
      h("h2", {}, "Índice de satisfacción (casos cerrados)"),
      h("p", {}, h("span", { class: "avg" }, sat.average === null ? "–" : sat.average.toFixed(2)),
        h("span", { class: "muted" }, " / 5.00 · "), `${sat.scored_cases} de ${sat.closed_cases} casos cerrados con puntaje`),
      bars(sat.distribution, SCORE_NAMES, false),
    ),
  ];
}

function kpi(label, value, sub, extra = "") {
  return h("div", { class: `card kpi ${extra}` },
    h("div", { class: "label" }, label), h("div", { class: "value" }, value),
    sub ? h("div", { class: "sub" }, sub) : null);
}

function bars(entries, names, showCode, colorByKey = false) {
  const max = Math.max(1, ...Object.values(entries).map((e) => e.count));
  return h("ul", { class: "bars" }, Object.entries(entries).map(([key, entry]) =>
    h("li", { class: "bar-row" },
      h("span", { class: "name" }, names[key] || key, showCode ? h("small", {}, key) : null),
      h("span", { class: "bar-track", "aria-hidden": "true" },
        h("span", { class: `bar-fill ${colorByKey ? key : ""}`, style: `display:block;width:${(entry.count * 100) / max}%` })),
      h("span", { class: "bar-num" }, h("strong", {}, entry.count), ` (${fmtPct(entry.percentage)})`),
    )));
}

function invalidTable(data) {
  const labels = Object.fromEntries(data.invalid_breakdown.map((b) => [b.rule, b.description]));
  return h("div", { class: "table-wrap", style: "margin-top:12px" },
    h("table", {},
      h("thead", {}, h("tr", {}, h("th", {}, "Línea"), h("th", {}, "ID"), h("th", {}, "Problema"))),
      h("tbody", {}, data.invalid_examples.map((ex) =>
        h("tr", {}, h("td", {}, ex.line), h("td", {}, ex.incident_id || "(sin id)"),
          h("td", {}, ex.problems.map((p) => labels[p] || p).join(" · ")))))),
    data.invalid_examples_truncated
      ? h("p", { class: "muted" }, `Se muestran los primeros ${data.invalid_examples.length}. Hay más registros inválidos.`)
      : null);
}
