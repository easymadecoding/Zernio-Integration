"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";
import { publicBase } from "@/lib/api-public";

export function LibraryForm() {
  const router = useRouter();
  const [pending, setPending] = useState(false);

  async function onSubmit(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const form = e.currentTarget;
    setPending(true);
    try {
      const fd = new FormData(form);
      const r = await fetch(`${publicBase()}/api/content`, {
        method: "POST",
        body: fd,
      });
      if (!r.ok) {
        alert(await r.text());
        return;
      }
      form.reset();
      router.refresh();
    } finally {
      setPending(false);
    }
  }

  return (
    <form onSubmit={onSubmit}>
      <div className="field">
        <label htmlFor="title">Title (optional)</label>
        <input id="title" name="title" type="text" />
      </div>
      <div className="field">
        <label htmlFor="caption">Caption</label>
        <textarea id="caption" name="caption" placeholder="Post caption…" />
      </div>
      <div className="field">
        <label htmlFor="file">Video / image (optional)</label>
        <input id="file" name="file" type="file" accept="video/*,image/*" />
      </div>
      <div className="field">
        <label htmlFor="notes">Notes (private)</label>
        <textarea id="notes" name="notes" />
      </div>
      <button type="submit" className="btn btnPrimary" disabled={pending}>
        {pending ? "Saving…" : "Save to library"}
      </button>
    </form>
  );
}
