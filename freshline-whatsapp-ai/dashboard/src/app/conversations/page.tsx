import Link from "next/link";
import { Shell } from "@/components/Shell";
import { formatWhen, listConversations } from "@/lib/api";

export default async function ConversationsPage() {
  let conversations: Awaited<ReturnType<typeof listConversations>>["conversations"] =
    [];
  let error: string | null = null;
  try {
    ({ conversations } = await listConversations());
  } catch (e) {
    error = e instanceof Error ? e.message : "Failed to load conversations";
  }

  return (
    <Shell
      title="Conversations"
      subtitle="WhatsApp threads between chefs and the Freshline AI."
    >
      {error ? (
        <div className="rounded-lg border border-coral-500/30 bg-coral-500/10 px-4 py-3 text-sm text-coral-600">
          {error}
        </div>
      ) : conversations.length === 0 ? (
        <p className="rounded-lg bg-white/60 px-4 py-10 text-center text-ink-700/70 ring-1 ring-ink-900/5">
          No conversations logged yet.
        </p>
      ) : (
        <ul className="divide-y divide-ink-900/8 overflow-hidden rounded-xl bg-white/80 shadow-sm ring-1 ring-ink-900/8">
          {conversations.map((c) => (
            <li key={c.phone}>
              <Link
                href={`/conversations/${encodeURIComponent(c.phone)}`}
                className="flex flex-col gap-1 px-4 py-4 transition hover:bg-leaf-500/5 md:flex-row md:items-center md:justify-between"
              >
                <div className="min-w-0">
                  <div className="font-semibold text-ink-950">
                    {c.customer_name || c.phone}
                  </div>
                  <div className="truncate text-sm text-ink-700/70">
                    <span className="mr-2 text-xs font-medium uppercase tracking-wide text-ink-700/45">
                      {c.last_direction === "in" ? "Chef" : "AI"}
                    </span>
                    {c.last_body || "(empty)"}
                  </div>
                </div>
                <div className="shrink-0 text-xs text-ink-700/55 md:text-right">
                  <div>{formatWhen(c.last_at)}</div>
                  <div>{c.message_count} messages</div>
                </div>
              </Link>
            </li>
          ))}
        </ul>
      )}
    </Shell>
  );
}
