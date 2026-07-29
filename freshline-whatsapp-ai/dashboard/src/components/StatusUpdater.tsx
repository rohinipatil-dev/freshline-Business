"use client";

import { useTransition } from "react";
import { setOrderStatus } from "@/app/actions";

export function StatusUpdater({
  orderId,
  current,
  allowed,
}: {
  orderId: string;
  current: string;
  allowed: string[];
}) {
  const [pending, start] = useTransition();

  return (
    <form
      className="flex flex-wrap items-end gap-3"
      onSubmit={(e) => {
        e.preventDefault();
        const fd = new FormData(e.currentTarget);
        const status = String(fd.get("status") || "");
        if (!status || status === current) return;
        start(async () => {
          await setOrderStatus(orderId, status);
        });
      }}
    >
      <label className="flex flex-col gap-1 text-sm">
        <span className="font-medium text-ink-700">Update status</span>
        <select
          name="status"
          defaultValue={current}
          className="min-w-[12rem] rounded-md border border-ink-900/15 bg-white px-3 py-2 text-ink-900 shadow-sm focus:border-leaf-500 focus:outline-none focus:ring-2 focus:ring-leaf-500/30"
        >
          {allowed.map((s) => (
            <option key={s} value={s}>
              {s.replaceAll("_", " ")}
            </option>
          ))}
        </select>
      </label>
      <button
        type="submit"
        disabled={pending}
        className="rounded-md bg-ink-900 px-4 py-2 text-sm font-semibold text-sand-50 transition hover:bg-ink-800 disabled:opacity-60"
      >
        {pending ? "Saving…" : "Save"}
      </button>
    </form>
  );
}
