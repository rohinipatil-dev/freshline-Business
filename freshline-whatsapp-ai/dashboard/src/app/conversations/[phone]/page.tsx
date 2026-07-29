import Link from "next/link";
import { Shell } from "@/components/Shell";
import { formatWhen, getConversation } from "@/lib/api";

export default async function ConversationDetailPage({
  params,
}: {
  params: Promise<{ phone: string }>;
}) {
  const { phone: raw } = await params;
  const phone = decodeURIComponent(raw);
  let data: Awaited<ReturnType<typeof getConversation>> | null = null;
  let error: string | null = null;
  try {
    data = await getConversation(phone);
  } catch (e) {
    error = e instanceof Error ? e.message : "Failed to load conversation";
  }

  if (error || !data) {
    return (
      <Shell title="Conversation">
        <div className="rounded-lg border border-coral-500/30 bg-coral-500/10 px-4 py-3 text-sm text-coral-600">
          {error || "Not found"}
        </div>
      </Shell>
    );
  }

  const title = data.customer?.name || data.phone;

  return (
    <Shell title={title} subtitle={data.phone}>
      <Link
        href="/conversations"
        className="mb-6 inline-block text-sm font-semibold text-leaf-600"
      >
        ← All conversations
      </Link>

      <div className="mx-auto max-w-2xl space-y-3 rounded-xl bg-white/70 p-4 shadow-sm ring-1 ring-ink-900/8 md:p-6">
        {data.messages.length === 0 ? (
          <p className="py-8 text-center text-ink-700/60">No messages yet.</p>
        ) : (
          data.messages.map((m) => {
            const inbound = m.direction === "in";
            return (
              <div
                key={m.id}
                className={`flex ${inbound ? "justify-start" : "justify-end"}`}
              >
                <div
                  className={`max-w-[85%] rounded-2xl px-4 py-3 text-sm shadow-sm ${
                    inbound
                      ? "rounded-bl-md bg-sand-100 text-ink-900"
                      : "rounded-br-md bg-ink-900 text-sand-50"
                  }`}
                >
                  <div className="mb-1 flex items-center gap-2 text-[10px] font-semibold uppercase tracking-wide opacity-60">
                    <span>{inbound ? "Chef" : "Freshline AI"}</span>
                    <span>·</span>
                    <span>{m.msg_type}</span>
                    <span>·</span>
                    <span>{formatWhen(m.created_at)}</span>
                  </div>
                  <div className="whitespace-pre-wrap break-words">{m.body}</div>
                </div>
              </div>
            );
          })
        )}
      </div>
    </Shell>
  );
}
