import Link from "next/link";
import { serverApi } from "@/lib/api-server";

export default async function DashboardPage() {
  let dash = null;
  let err: string | null = null;
  try {
    dash = await serverApi.dashboard();
  } catch (e) {
    err = e instanceof Error ? e.message : "Failed to load dashboard";
  }

  if (err) {
    return (
      <>
        <p className="muted">Could not reach the API. Start FastAPI on port 8765 or set <code>API_URL</code>.</p>
        <p className="errLine">{err}</p>
      </>
    );
  }

  if (!dash) return null;

  const sc = dash.status_counts;

  return (
    <>
      <p className="muted" style={{ marginTop: 0 }}>
        Run <code>python -m app.worker</code> beside the API so due items publish through Zernio.
      </p>
      <div className="gridStats">
        <div className="card">
          <span className="tag">Queued</span>
          <div className="statNum">{sc.queued ?? 0}</div>
          <div className="statLabel">Backlog</div>
        </div>
        <div className="card">
          <span className="tag">Scheduled</span>
          <div className="statNum">{sc.scheduled ?? 0}</div>
          <div className="statLabel">Timed slots</div>
        </div>
        <div className="card">
          <span className="tag">Posted</span>
          <div className="statNum">{sc.posted ?? 0}</div>
          <div className="statLabel">Via Zernio</div>
        </div>
        <div className="card">
          <span className="tag">Failed</span>
          <div className="statNum">{sc.failed ?? 0}</div>
          <div className="statLabel">Needs attention</div>
        </div>
      </div>

      <div className="grid2" style={{ marginTop: "1rem" }}>
        <div className="card">
          <h2>Up next</h2>
          {dash.upcoming.length === 0 ? (
            <p className="muted">Nothing queued or scheduled.</p>
          ) : (
            <table className="data">
              <thead>
                <tr>
                  <th>Status</th>
                  <th>Content</th>
                  <th>When (UTC)</th>
                </tr>
              </thead>
              <tbody>
                {dash.upcoming.map(({ post, content }) => (
                  <tr key={post.id}>
                    <td>
                      <span className={`pill ${post.status}`}>{post.status}</span>
                    </td>
                    <td>
                      {content
                        ? (content.title ??
                          (content.caption ? `${content.caption.slice(0, 48)}…` : post.content_id.slice(0, 8)))
                        : post.content_id.slice(0, 8)}
                    </td>
                    <td className="muted">
                      {post.scheduled_for ?? "—"}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
        <div className="card">
          <h2>Recent failures</h2>
          {dash.recent_failed.length === 0 ? (
            <p className="muted">No failed posts.</p>
          ) : (
            <>
              {dash.recent_failed.map((row) => (
                <div key={row.id} style={{ marginBottom: "0.65rem" }}>
                  <span className="pill failed">{row.id.slice(0, 8)}</span>
                  <div className="errLine">{row.last_error ?? "Unknown"}</div>
                </div>
              ))}
              <Link href="/queue?status=failed">View all failed →</Link>
            </>
          )}
        </div>
      </div>

      <div className="card" style={{ marginTop: "1rem" }}>
        <h2>Activity</h2>
        {dash.recent_log.map((log) => (
          <div key={log.id} className="logRow">
            <span className="muted">{log.created_at}</span>
            <span>{log.message}</span>
          </div>
        ))}
        <p style={{ marginBottom: 0 }}>
          <Link href="/activity">Full log →</Link>
        </p>
      </div>
    </>
  );
}
