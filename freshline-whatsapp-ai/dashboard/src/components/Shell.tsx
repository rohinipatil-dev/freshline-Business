import Link from "next/link";
import { logoutDashboard } from "@/app/actions";

const links = [
  { href: "/", label: "Orders" },
  { href: "/conversations", label: "Conversations" },
  { href: "/settings", label: "Settings" },
];

export function Shell({
  children,
  title,
  subtitle,
}: {
  children: React.ReactNode;
  title: string;
  subtitle?: string;
}) {
  return (
    <div className="mx-auto flex min-h-screen max-w-6xl flex-col px-4 py-6 md:px-8">
      <header className="mb-8 flex flex-col gap-6 border-b border-ink-900/10 pb-6 md:flex-row md:items-end md:justify-between">
        <div>
          <p className="font-display text-3xl tracking-tight text-ink-950 md:text-4xl">
            Freshline
          </p>
          <p className="mt-1 text-sm font-medium uppercase tracking-[0.18em] text-ink-700/70">
            Ops desk
          </p>
        </div>
        <nav className="flex gap-1">
          {links.map((l) => (
            <Link
              key={l.href}
              href={l.href}
              className="rounded-md px-4 py-2 text-sm font-semibold text-ink-800 transition hover:bg-ink-900 hover:text-sand-50"
            >
              {l.label}
            </Link>
          ))}
          <form action={logoutDashboard}>
            <button
              type="submit"
              className="rounded-md px-4 py-2 text-sm font-semibold text-ink-800 transition hover:bg-ink-900 hover:text-sand-50"
            >
              Sign out
            </button>
          </form>
        </nav>
      </header>

      <div className="mb-6">
        <h1 className="font-display text-2xl text-ink-950 md:text-3xl">{title}</h1>
        {subtitle ? (
          <p className="mt-1 max-w-2xl text-ink-700/80">{subtitle}</p>
        ) : null}
      </div>

      <main className="flex-1">{children}</main>

      <footer className="mt-10 border-t border-ink-900/10 pt-4 text-xs text-ink-700/50">
        Staff-only · WhatsApp ordering operations
      </footer>
    </div>
  );
}
