import { h } from "../dom.js";

export function renderHome(root) {
  root.append(
    h("h1", {}, "Backoffice de Brasaland"),
    h("p", { class: "muted" }, "Herramientas internas para los equipos de la cadena."),
    h("div", { class: "card", style: "margin-top:20px" },
      h("h2", {}, "Análisis de incidencias"),
      h("p", {}, "Sube el archivo CSV de incidentes de Operaciones, comprueba cuántos registros son válidos y descarga el resumen."),
      h("a", { class: "btn", href: "#/incidents", style: "text-decoration:none;display:inline-block" }, "Abrir análisis"),
    ),
  );
}
