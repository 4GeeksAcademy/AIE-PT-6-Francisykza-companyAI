import { API_BASE_URL } from "./config.js";

export class ApiError extends Error {
  constructor(message, status) {
    super(message);
    this.status = status;
  }
}

async function readError(response) {
  try {
    const body = await response.json();
    if (typeof body.detail === "string") return body.detail;
    // FastAPI devuelve una lista en los errores 422 de validación propia.
    if (Array.isArray(body.detail)) return "La petición no es válida: falta el archivo.";
  } catch (_) { /* la respuesta no era JSON */ }
  return `Error ${response.status} de la API.`;
}

async function request(path, options) {
  let response;
  try {
    response = await fetch(`${API_BASE_URL}${path}`, options);
  } catch (_) {
    throw new ApiError(
      `No se pudo conectar con la API (${API_BASE_URL}). Comprueba que está arrancada.`, 0);
  }
  if (!response.ok) throw new ApiError(await readError(response), response.status);
  return response;
}

export async function analyzeIncidents(file) {
  const form = new FormData();
  form.append("file", file);
  const response = await request("/api/incidents/analyze", { method: "POST", body: form });
  return response.json();
}

export async function downloadResultsCsv() {
  const response = await request("/api/incidents/results/export");
  const blob = await response.blob();
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = "results.csv";
  document.body.append(link);
  link.click();
  link.remove();
  URL.revokeObjectURL(url);
}
