// Base URL of the inference API. Empty in development (Vite proxies /api to localhost:8000)
// and in Docker (nginx proxies /api); set VITE_API_URL for a separately hosted backend.
const API_BASE = (import.meta.env.VITE_API_URL ?? "").replace(/\/$/, "");

/** Path of a file in public/, respecting the base path the app is served under. */
export const asset = (path: string) => `${import.meta.env.BASE_URL}${path.replace(/^\//, "")}`;

export const apiUrl = (path: string) => `${API_BASE}${path}`;

export async function readError(response: Response): Promise<string> {
  try {
    const body = await response.json();
    if (typeof body?.detail === "string") return body.detail;
  } catch {
    /* response was not JSON */
  }
  return `Request failed with status ${response.status}`;
}

export const formatMinutes = (totalMinutes: number) => {
  if (!Number.isFinite(totalMinutes) || totalMinutes < 0) return "0h 0m";
  const hours = Math.floor(totalMinutes / 60);
  const minutes = Math.round(totalMinutes % 60);
  return `${hours}h ${minutes}m`;
};
