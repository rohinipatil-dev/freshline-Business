import { formatStatus } from "@/lib/api";

const STYLES: Record<string, string> = {
  confirmed: "bg-leaf-500/15 text-leaf-600 ring-leaf-500/30",
  preparing: "bg-amber-500/15 text-amber-800 ring-amber-500/30",
  out_for_delivery: "bg-sky-500/15 text-sky-800 ring-sky-500/30",
  delivered: "bg-ink-900/10 text-ink-800 ring-ink-900/20",
  cancelled: "bg-coral-500/15 text-coral-600 ring-coral-500/30",
};

export function StatusBadge({ status }: { status: string }) {
  const style = STYLES[status] || "bg-sand-200 text-ink-800 ring-ink-900/10";
  return (
    <span
      className={`inline-flex items-center rounded-md px-2.5 py-1 text-xs font-semibold capitalize ring-1 ring-inset ${style}`}
    >
      {formatStatus(status)}
    </span>
  );
}
