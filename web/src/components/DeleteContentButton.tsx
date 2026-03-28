"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";
import { publicBase } from "@/lib/api-public";

export function DeleteContentButton({ contentId }: { contentId: string }) {
  const router = useRouter();
  const [pending, setPending] = useState(false);

  async function onDelete() {
    if (!confirm("Delete this item and its queue rows?")) return;
    setPending(true);
    try {
      const r = await fetch(`${publicBase()}/api/content/${contentId}`, {
        method: "DELETE",
      });
      if (!r.ok) alert(await r.text());
      else router.refresh();
    } finally {
      setPending(false);
    }
  }

  return (
    <button type="button" className="btn btnDanger" disabled={pending} onClick={onDelete}>
      Delete
    </button>
  );
}
