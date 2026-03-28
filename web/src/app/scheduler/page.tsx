import { SchedulerForm } from "@/components/SchedulerForm";
import { serverApi } from "@/lib/api-server";

export default async function SchedulerPage() {
  let items = null;
  let meta = null;
  let err: string | null = null;
  try {
    [items, meta] = await Promise.all([
      serverApi.contentList(),
      serverApi.meta(),
    ]);
  } catch (e) {
    err = e instanceof Error ? e.message : "Error";
  }

  if (err || !meta) {
    return <p className="errLine">{err ?? "No meta"}</p>;
  }

  return (
    <div className="card">
      <h2>Schedule content</h2>
      <SchedulerForm items={items ?? []} meta={meta} />
    </div>
  );
}
