import { serverApi } from "@/lib/api-server";

export default async function ActivityPage() {
  let logs = null;
  let err: string | null = null;
  try {
    logs = await serverApi.activity();
  } catch (e) {
    err = e instanceof Error ? e.message : "Error";
  }

  if (err) {
    return <p className="errLine">{err}</p>;
  }

  return (
    <div className="card">
      <h2>Activity log</h2>
      {!logs?.length ? (
        <p className="muted">No entries.</p>
      ) : (
        logs.map((log) => (
          <div key={log.id} className="logRow">
            <span className="muted">{log.created_at}</span>
            <span className={`pill`}>{log.level}</span>
            {log.queue_post_id ? (
              <span className="muted">{log.queue_post_id.slice(0, 8)}</span>
            ) : null}
            <span>{log.message}</span>
          </div>
        ))
      )}
    </div>
  );
}
