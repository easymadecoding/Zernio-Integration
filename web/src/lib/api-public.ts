/** Browser-side API base (must match CORS on FastAPI). */
export const publicBase = () =>
  process.env.NEXT_PUBLIC_API_URL ?? "http://127.0.0.1:8765";

export function publicMediaUrl(mediaRelpath: string | null): string | null {
  if (!mediaRelpath) return null;
  return `${publicBase()}/media/${encodeURIComponent(mediaRelpath)}`;
}
