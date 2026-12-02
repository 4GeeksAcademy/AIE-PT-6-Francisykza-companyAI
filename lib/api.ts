export const API_URL =
  process.env.NEXT_PUBLIC_API_URL ?? "https://playground.4geeks.com/tracker/api/v1";

export class ApiError extends Error {
  status: number;

  constructor(message: string, status: number) {
    super(message);
    this.status = status;
  }
}

const messageForStatus = (status: number) => {
  if (status === 404) return "No se encontró lo que buscabas. Puede que ya no exista.";
  if (status === 422) return "Los datos enviados no son válidos. Revísalos e inténtalo de nuevo.";
  if (status >= 500) return "El servidor tiene problemas ahora mismo. Inténtalo de nuevo en unos minutos.";
  return "No se pudo completar la operación. Inténtalo de nuevo.";
};

export const errorMessage = (error: unknown) =>
  error instanceof Error ? error.message : "Algo salió mal. Inténtalo de nuevo.";

export const request = async <T>(path: string, init: RequestInit = {}): Promise<T> => {
  const headers: Record<string, string> = init.body ? { "Content-Type": "application/json" } : {};

  let response: Response;
  try {
    response = await fetch(`${API_URL}${path}`, { ...init, headers });
  } catch {
    throw new ApiError("No se pudo conectar con el servidor. Comprueba tu conexión e inténtalo de nuevo.", 0);
  }

  if (!response.ok) throw new ApiError(messageForStatus(response.status), response.status);
  if (response.status === 204) return undefined as T;
  return (await response.json()) as T;
};
