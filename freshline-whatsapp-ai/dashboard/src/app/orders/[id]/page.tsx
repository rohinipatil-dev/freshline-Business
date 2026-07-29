import Link from "next/link";
import { Shell } from "@/components/Shell";
import { StatusBadge } from "@/components/StatusBadge";
import { StatusUpdater } from "@/components/StatusUpdater";
import { formatMoney, getOrder } from "@/lib/api";

export default async function OrderDetailPage({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = await params;
  let order: Awaited<ReturnType<typeof getOrder>> | null = null;
  let error: string | null = null;
  try {
    order = await getOrder(id);
  } catch (e) {
    error = e instanceof Error ? e.message : "Failed to load order";
  }

  if (error || !order) {
    return (
      <Shell title="Order">
        <div className="rounded-lg border border-coral-500/30 bg-coral-500/10 px-4 py-3 text-sm text-coral-600">
          {error || "Not found"}
        </div>
        <Link href="/" className="mt-4 inline-block text-sm font-semibold text-leaf-600">
          ← Back to orders
        </Link>
      </Shell>
    );
  }

  return (
    <Shell title={order.order_id} subtitle="Order detail and fulfillment controls">
      <Link href="/" className="mb-6 inline-block text-sm font-semibold text-leaf-600">
        ← Back to orders
      </Link>

      <div className="grid gap-6 lg:grid-cols-[1.4fr_1fr]">
        <section className="rounded-xl bg-white/80 p-5 shadow-sm ring-1 ring-ink-900/8">
          <div className="mb-4 flex flex-wrap items-center gap-3">
            <StatusBadge status={order.status} />
            <span className="text-sm text-ink-700/70">{order.customer_phone}</span>
          </div>

          <h2 className="font-display text-lg text-ink-950">Items</h2>
          <ul className="mt-3 divide-y divide-ink-900/8">
            {order.items.map((item) => (
              <li
                key={item.sku}
                className="flex items-baseline justify-between gap-4 py-3 text-sm"
              >
                <div>
                  <div className="font-medium text-ink-900">{item.name}</div>
                  <div className="text-xs text-ink-700/55">
                    {item.sku} · {item.qty} × {formatMoney(item.price)}
                  </div>
                </div>
                <div className="font-semibold tabular-nums">
                  {formatMoney(item.line_total)}
                </div>
              </li>
            ))}
          </ul>

          <div className="mt-4 space-y-1 border-t border-ink-900/10 pt-4 text-sm">
            <div className="flex justify-between text-ink-700">
              <span>VAT (included)</span>
              <span className="tabular-nums">{formatMoney(order.vat)}</span>
            </div>
            <div className="flex justify-between text-base font-semibold text-ink-950">
              <span>Total (incl. VAT)</span>
              <span className="tabular-nums">{formatMoney(order.total)}</span>
            </div>
          </div>
        </section>

        <aside className="space-y-4">
          <section className="rounded-xl bg-white/80 p-5 shadow-sm ring-1 ring-ink-900/8">
            <h2 className="font-display text-lg text-ink-950">Fulfillment</h2>
            <dl className="mt-3 space-y-3 text-sm">
              <div>
                <dt className="text-xs uppercase tracking-wide text-ink-700/55">Chef</dt>
                <dd className="font-medium">
                  {order.customer_name || "—"}
                  <div className="text-ink-700/70">{order.customer_phone}</div>
                </dd>
              </div>
              <div>
                <dt className="text-xs uppercase tracking-wide text-ink-700/55">
                  Delivery address
                </dt>
                <dd className="font-medium">{order.delivery_address || "—"}</dd>
              </div>
              <div>
                <dt className="text-xs uppercase tracking-wide text-ink-700/55">Slot</dt>
                <dd className="font-medium">{order.delivery_slot || "—"}</dd>
              </div>
              <div>
                <dt className="text-xs uppercase tracking-wide text-ink-700/55">Payment</dt>
                <dd className="font-medium">{order.payment_method || "—"}</dd>
              </div>
            </dl>
          </section>

          <section className="rounded-xl bg-ink-900 p-5 text-sand-50 shadow-sm">
            <StatusUpdater
              orderId={order.order_id}
              current={order.status}
              allowed={order.allowed_statuses}
            />
            <p className="mt-3 text-xs text-sand-200/70">
              Status changes are saved immediately to the live database.
            </p>
          </section>

          <Link
            href={`/conversations/${encodeURIComponent(order.customer_phone)}`}
            className="block rounded-xl bg-white/80 px-5 py-4 text-sm font-semibold text-leaf-600 shadow-sm ring-1 ring-ink-900/8 hover:bg-white"
          >
            View WhatsApp conversation →
          </Link>
        </aside>
      </div>
    </Shell>
  );
}
