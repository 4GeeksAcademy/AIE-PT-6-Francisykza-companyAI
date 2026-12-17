import { renderHome } from "./pages/home.js";
import { renderIncidents } from "./pages/incidents.js";

// Menú y páginas. Para añadir una página: otra entrada aquí y otro enlace en index.html.
const routes = {
  "/": renderHome,
  "/incidents": renderIncidents,
};

function render() {
  const path = location.hash.replace(/^#/, "") || "/";
  const page = routes[path] || routes["/"];
  const content = document.getElementById("content");
  content.replaceChildren();
  page(content);
  for (const link of document.querySelectorAll("#menu a")) {
    const active = link.dataset.route === (routes[path] ? path : "/");
    if (active) link.setAttribute("aria-current", "page");
    else link.removeAttribute("aria-current");
  }
  document.title = (path === "/incidents" ? "Análisis de incidencias" : "Inicio") + " · Brasaland Backoffice";
}

window.addEventListener("hashchange", render);
render();
