"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";
import { publicBase } from "@/lib/api-public";
import type { ContentItem, Meta } from "@/lib/types";

export function SchedulerForm({
  items,
  meta,
}: {
  items: ContentItem[];
  meta: Meta;
}) {
  const router = useRouter();
  const [pending, setPending] = useState(false);

  async function onSubmit(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const form = e.currentTarget;
    const fd = new FormData(form);
    const mode = (fd.get("mode") as string) || "datetime";
    const body = {
      content_id: fd.get("content_id") as string,
      mode: mode === "backlog" ? "backlog" : "datetime",
      scheduled_local: (fd.get("scheduled_local") as string) || "",
      recurrence_type: fd.get("recurrence_type") as string,
      local_time: fd.get("local_time") as string,
      weekdays_csv: fd.get("weekdays_csv") as string,
      month_day: parseInt(String(fd.get("month_day") ?? "1"), 10) || 1,
    };

    setPending(true);
    try {
      const r = await fetch(`${publicBase()}/api/queue`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
      });
      if (!r.ok) {
        alert(await r.text());
        return;
      }
      form.reset();
      router.refresh();
      router.push("/queue");
    } finally {
      setPending(false);
    }
  }

  if (!items.length) {
    return <p className="muted">Add something in the library first.</p>;
  }

  return (
    <form onSubmit={onSubmit}>
      <p className="muted">
        Times are interpreted in <strong>{meta.worker_timezone}</strong> (backend{" "}
        <code>WORKER_TIMEZONE</code>).
      </p>
      <div className="field">
        <label htmlFor="content_id">Content</label>
        <select id="content_id" name="content_id" required>
          {items.map((it) => (
            <option key={it.id} value={it.id}>
              {it.title ?? (it.caption ? `${it.caption.slice(0, 40)}…` : it.id.slice(0, 8))}
            </option>
          ))}
        </select>
      </div>
      <div className="field">
        <label>When</label>
        <label className="muted" style={{ display: "flex", gap: "0.5rem", alignItems: "center" }}>
          <input type="radio" name="mode" value="datetime" defaultChecked />
          Specific date &amp; time
        </label>
        <label className="muted" style={{ display: "flex", gap: "0.5rem", alignItems: "center" }}>
          <input type="radio" name="mode" value="backlog" />
          Backlog only
        </label>
      </div>
      <div className="field">
        <label htmlFor="scheduled_local">Date / time (local)</label>
        <input id="scheduled_local" type="datetime-local" name="scheduled_local" />
      </div>
      <div className="field">
        <label htmlFor="recurrence_type">Repeat</label>
        <select id="recurrence_type" name="recurrence_type" defaultValue="none">
          <option value="none">One time</option>
          <option value="daily">Daily</option>
          <option value="weekly">Weekly</option>
          <option value="monthly">Monthly</option>
        </select>
      </div>
      <div className="field">
        <label htmlFor="local_time">Time of day (recurring)</label>
        <input id="local_time" name="local_time" type="text" defaultValue="10:00" />
      </div>
      <div className="field">
        <label htmlFor="weekdays_csv">Weekdays (weekly, Mon=0 … Sun=6)</label>
        <input id="weekdays_csv" name="weekdays_csv" type="text" defaultValue="0,2,4" />
      </div>
      <div className="field">
        <label htmlFor="month_day">Day of month (monthly)</label>
        <input
          id="month_day"
          name="month_day"
          type="number"
          min={1}
          max={31}
          defaultValue={1}
        />
      </div>
      <button type="submit" className="btn btnPrimary" disabled={pending}>
        {pending ? "Adding…" : "Add to queue"}
      </button>
    </form>
  );
}
