"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";
import { publicBase } from "@/lib/api-public";
import type { QueuePost } from "@/lib/types";

export function QueueRowActions({ row }: { row: QueuePost }) {
  const router = useRouter();
  const [scheduleVal, setScheduleVal] = useState("");
  const [busy, setBusy] = useState(false);

  async function post(url: string, body?: object) {
    setBusy(true);
    try {
      const r = await fetch(url, {
        method: "POST",
        headers: body ? { "Content-Type": "application/json" } : undefined,
        body: body ? JSON.stringify(body) : undefined,
      });
      if (!r.ok) alert(await r.text());
      else router.refresh();
    } finally {
      setBusy(false);
    }
  }

  const st = row.status;

  return (
    <div className="rowActions">
      {st === "queued" || st === "scheduled" || st === "failed" ? (
        <button
          type="button"
          className="btn btnDanger"
          disabled={busy}
          onClick={() => post(`${publicBase()}/api/queue/${row.id}/cancel`)}
        >
          Cancel
        </button>
      ) : null}
      {st === "failed" ? (
        <button
          type="button"
          className="btn btnPrimary"
          disabled={busy}
          onClick={() => post(`${publicBase()}/api/queue/${row.id}/retry`)}
        >
          Retry
        </button>
      ) : null}
      {st === "queued" || st === "scheduled" ? (
        <div style={{ display: "flex", gap: "0.35rem", flexWrap: "wrap", marginTop: "0.25rem" }}>
          <input
            type="datetime-local"
            value={scheduleVal}
            onChange={(e) => setScheduleVal(e.target.value)}
          />
          <button
            type="button"
            className="btn"
            disabled={busy || !scheduleVal}
            onClick={() =>
              post(`${publicBase()}/api/queue/${row.id}/schedule`, {
                scheduled_local: scheduleVal,
              })
            }
          >
            Set time
          </button>
        </div>
      ) : null}
    </div>
  );
}
