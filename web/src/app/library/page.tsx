import { mediaUrl, serverApi } from "@/lib/api-server";
import { LibraryForm } from "@/components/LibraryForm";
import { DeleteContentButton } from "@/components/DeleteContentButton";
import Link from "next/link";

export default async function LibraryPage() {
  let items = null;
  let err: string | null = null;
  try {
    items = await serverApi.contentList();
  } catch (e) {
    err = e instanceof Error ? e.message : "Error";
  }

  if (err) {
    return <p className="errLine">{err}</p>;
  }

  return (
    <div className="grid2">
      <div className="card">
        <h2>New clip / caption</h2>
        <LibraryForm />
      </div>
      <div className="card">
        <h2>Library</h2>
        {!items?.length ? (
          <p className="muted">No items yet.</p>
        ) : (
          <table className="data">
            <thead>
              <tr>
                <th>Title / caption</th>
                <th>Media</th>
                <th></th>
              </tr>
            </thead>
            <tbody>
              {items.map((it) => (
                <tr key={it.id}>
                  <td>
                    <strong>{it.title ?? "Untitled"}</strong>
                    {it.caption ? (
                      <div className="muted">
                        {it.caption.length > 100
                          ? `${it.caption.slice(0, 100)}…`
                          : it.caption}
                      </div>
                    ) : null}
                  </td>
                  <td>
                    {it.media_relpath ? (
                      <Link href={mediaUrl(it.media_relpath) ?? "#"} target="_blank" rel="noreferrer">
                        Preview
                      </Link>
                    ) : (
                      <span className="muted">Caption only</span>
                    )}
                  </td>
                  <td>
                    <DeleteContentButton contentId={it.id} />
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
}
