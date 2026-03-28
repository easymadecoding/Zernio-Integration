export type ContentItem = {
  id: string;
  title: string | null;
  caption: string;
  media_relpath: string | null;
  notes: string | null;
  created_at: string;
  updated_at: string;
};

export type QueuePost = {
  id: string;
  content_id: string;
  status: string;
  scheduled_for: string | null;
  timezone: string;
  platforms_json: { platform: string; accountId: string }[] | null;
  recurrence_json: Record<string, unknown> | null;
  series_id: string | null;
  zernio_post_id: string | null;
  last_error: string | null;
  attempt_count: number;
  created_at: string;
  updated_at: string;
  posted_at: string | null;
};

export type ActivityEntry = {
  id: string;
  queue_post_id: string | null;
  level: string;
  message: string;
  details_json: Record<string, unknown> | null;
  created_at: string;
};

export type Meta = {
  zernio_configured: boolean;
  worker_timezone: string;
  default_platforms: { platform: string; accountId: string }[];
};

export type Dashboard = {
  status_counts: Record<string, number>;
  recent_failed: QueuePost[];
  recent_log: ActivityEntry[];
  upcoming: { post: QueuePost; content: ContentItem | null }[];
};

export type QueueDetail = {
  posts: QueuePost[];
  content: Record<string, ContentItem>;
};
