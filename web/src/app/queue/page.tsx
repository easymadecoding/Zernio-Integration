import Link from "next/link";
import { QueueRowActions } from "@/components/QueueRowActions";
import { serverApi } from "@/lib/api-server";

type Props = { searchParams: Promise<{ status?: string }> };

export default async function QueuePage({ searchParams }: Props) {
  const sp = await searchParams;
  const filter = sp.status;

  let detail = null;
  let err: string | null = null;
  try {
    detail = await serverApi.queueDetail(filter);
  } catch (e) {
    err = e instanceof Error ? e.message : "Error";
  }

  if (err) {
    return <p className="errLine">{err}</p>;
  }

  const posts = detail?.posts ?? [];
  const cmap = detail?.content ?? {};

  const linkCls = (s: string | undefined) =>
    `btn btnGhost${filter === s ? " btnActive" : ""}`;

  return (
    <>
      <div className="filters">
        <span className="tag">Filter</span>
        <Link href="/queue" className={linkCls(undefined)}>
          All
        </Link>
        <Link href="/queue?status=queued" className={linkCls("queued")}>
          Queued
        </Link>
        <Link href="/queue?status=scheduled" className={linkCls("scheduled")}>
          Scheduled
        </Link>
        <Link href="/queue?status=posted" className={linkCls("posted")}>
          Posted
        </Link>
        <Link href="/queue?status=failed" className={linkCls("failed")}>
          Failed
        </Link>
      </div>
      <div className="card">
        <h2>Queue</h2>
        {posts.length === 0 ? (
          <p className="muted">No rows match.</p>
        ) : (
          <table className="data">
            <thead>
              <tr>
                <th>Status</th>
                <th>Content</th>
                <th>Scheduled (UTC)</th>
                <th>Zernio ID</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {posts.map((row) => {
                const c = cmap[row.content_id];
                return (
                  <tr key={row.id}>
                    <td>
                      <span className={`pill ${row.status}`}>{row.status}</span>
                    </td>
                    <td>
                      {c ? (
                        <>
                          <strong>{c.title ?? "Untitled"}</strong>
                          <div className="muted">
                            {c.caption.length > 80
                              ? `${c.caption.slice(0, 80)}…`
                              : c.caption}
                          </div>
                        </>
                      ) : (
                        <span className="muted">Missing content</span>
                      )}
                      {row.recurrence_json ? (
                        <div className="muted">
                          Recurring: {String((row.recurrence_json as { type?: string }).type)}
                        </div>
                      ) : null}
                      {row.last_error && row.status === "failed" ? (
                        <div className="errLine">{row.last_error}</div>
                      ) : null}
                    </td>
                    <td className="muted">{row.scheduled_for ?? "—"}</td>
                    <td className="muted">{row.zernio_post_id ?? "—"}</td>
                    <td>
                      <QueueRowActions row={row} />
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        )}
      </div>
    </>
  );
}
