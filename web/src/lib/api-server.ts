import type { ActivityEntry, ContentItem, Dashboard, Meta, QueueDetail } from "./types";

const base = () => process.env.API_URL ?? "http://127.0.0.1:8765";

async function getJson<T>(path: string): Promise<T> {
  const res = await fetch(`${base()}${path}`, { cache: "no-store" });
  if (!res.ok) {
    throw new Error(`API ${path}: ${res.status} ${await res.text()}`);
  }
  return res.json() as Promise<T>;
}

export function mediaUrl(mediaRelpath: string | null): string | null {
  if (!mediaRelpath) return null;
  const enc = encodeURIComponent(mediaRelpath);
  return `${base()}/media/${enc}`;
}

export const serverApi = {
  meta: () => getJson<Meta>("/api/meta"),
  dashboard: () => getJson<Dashboard>("/api/dashboard"),
  contentList: () => getJson<ContentItem[]>("/api/content"),
  queueDetail: (status?: string) => {
    const q = status ? `?status=${encodeURIComponent(status)}` : "";
    return getJson<QueueDetail>(`/api/queue/detail${q}`);
  },
  activity: () => getJson<ActivityEntry[]>("/api/activity?limit=200"),
};
