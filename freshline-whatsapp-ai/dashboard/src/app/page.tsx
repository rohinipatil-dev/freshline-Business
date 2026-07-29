import Link from "next/link";
import { Shell } from "@/components/Shell";
import { StatusBadge } from "@/components/StatusBadge";
import { formatMoney, listOrders } from "@/lib/api";

export default async function OrdersPage({
  searchParams,
}: {
  searchParams: Promise<{ status?: string }>;
}) {
  const { status } = await searchParams;
  let orders: Awaited<ReturnType<typeof listOrders>>["orders"] = [];
  let error: string | null = null;
  try {
    ({ orders } = await listOrders(status));
  } catch (e) {
    error = e instanceof Error ? e.message : "Failed to load orders";
  }

  const filters = [
    { label: "All", value: undefined },
    { label: "Confirmed", value: "confirmed" },
    { label: "Preparing", value: "preparing" },
    { label: "Out for delivery", value: "out_for_delivery" },
    { label: "Delivered", value: "delivered" },
  ];

  return (
    <Shell
      title="Orders"
      subtitle="Live chef orders from WhatsApp — update fulfillment status as you pack and deliver."
    >
      <div className="mb-5 flex flex-wrap gap-2">
        {filters.map((f) => {
          const active = status === f.value || (!status && !f.value);
          const href = f.value ? `/?status=${f.value}` : "/";
          return (
            <Link
              key={f.label}
              href={href}
              className={`rounded-md px-3 py-1.5 text-sm font-medium transition ${
                active
                  ? "bg-ink-900 text-sand-50"
                  : "bg-white/70 text-ink-700 ring-1 ring-ink-900/10 hover:bg-white"
              }`}
            >
              {f.label}
            </Link>
          );
        })}
      </div>

      {error ? (
        <div className="rounded-lg border border-coral-500/30 bg-coral-500/10 px-4 py-3 text-sm text-coral-600">
          {error}
        </div>
      ) : orders.length === 0 ? (
        <p className="rounded-lg bg-white/60 px-4 py-10 text-center text-ink-700/70 ring-1 ring-ink-900/5">
          No orders yet. When chefs confirm on WhatsApp, they appear here.
        </p>
      ) : (
        <div className="overflow-hidden rounded-xl bg-white/80 shadow-sm ring-1 ring-ink-900/8">
          <table className="w-full text-left text-sm">
            <thead className="border-b border-ink-900/10 bg-sand-100/80 text-xs uppercase tracking-wide text-ink-700/70">
              <tr>
                <th className="px-4 py-3 font-semibold">Order</th>
                <th className="px-4 py-3 font-semibold">Chef</th>
                <th className="px-4 py-3 font-semibold">Status</th>
                <th className="hidden px-4 py-3 font-semibold md:table-cell">Slot</th>
                <th className="px-4 py-3 font-semibold text-right">Total</th>
              </tr>
            </thead>
            <tbody>
              {orders.map((o) => (
                <tr
                  key={o.order_id}
                  className="border-b border-ink-900/5 last:border-0 hover:bg-leaf-500/5"
                >
                  <td className="px-4 py-3">
                    <Link
                      href={`/orders/${o.order_id}`}
                      className="font-semibold text-ink-950 hover:text-leaf-600"
                    >
                      {o.order_id}
                    </Link>
                  </td>
                  <td className="px-4 py-3">
                    <div className="font-medium text-ink-900">
                      {o.customer_name || "—"}
                    </div>
                    <div className="text-xs text-ink-700/60">{o.customer_phone}</div>
                  </td>
                  <td className="px-4 py-3">
                    <StatusBadge status={o.status} />
                  </td>
                  <td className="hidden px-4 py-3 text-ink-700 md:table-cell">
                    {o.delivery_slot || "—"}
                  </td>
                  <td className="px-4 py-3 text-right font-semibold tabular-nums">
                    {formatMoney(o.total)}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </Shell>
  );
}
