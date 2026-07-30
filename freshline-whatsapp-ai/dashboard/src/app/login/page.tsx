import { loginDashboard } from "@/app/actions";
import { allowedDashboardEmail, isDashboardAuthConfigured } from "@/lib/auth";

export default async function LoginPage({
  searchParams,
}: {
  searchParams: Promise<{ error?: string }>;
}) {
  const { error } = await searchParams;
  const configured = isDashboardAuthConfigured();
  const emailHint = allowedDashboardEmail();

  return (
    <main className="flex min-h-screen items-center justify-center px-4">
      <div className="w-full max-w-md rounded-2xl bg-white/90 p-8 shadow-sm ring-1 ring-ink-900/10 backdrop-blur">
        <p className="font-display text-3xl tracking-tight text-ink-950">Freshline</p>
        <p className="mt-1 text-sm font-medium uppercase tracking-[0.18em] text-ink-700/70">
          Ops desk
        </p>

        <h1 className="mt-6 text-xl font-semibold text-ink-950">Staff sign in</h1>
        <p className="mt-2 text-sm text-ink-700/75">
          Sign in with your Freshline ops email and password to access orders and
          conversations.
        </p>

        {error ? (
          <div className="mt-4 rounded-lg border border-coral-500/30 bg-coral-500/10 px-4 py-3 text-sm text-coral-600">
            Incorrect email or password.
          </div>
        ) : null}

        {!configured ? (
          <div className="mt-6 rounded-lg border border-coral-500/30 bg-coral-500/10 px-4 py-3 text-sm text-coral-600">
            Dashboard auth is not configured yet. Set `DASHBOARD_PASSWORD` and
            `DASHBOARD_SESSION_SECRET` in the runtime environment.
          </div>
        ) : (
          <form action={loginDashboard} className="mt-6 space-y-4">
            <label className="block">
              <span className="mb-1 block text-sm font-medium text-ink-900">Email</span>
              <input
                type="email"
                name="email"
                required
                autoComplete="username"
                defaultValue={emailHint}
                placeholder={emailHint}
                className="w-full rounded-lg border border-ink-900/15 bg-white px-3 py-2 text-sm outline-none transition focus:border-leaf-500"
              />
            </label>
            <label className="block">
              <span className="mb-1 block text-sm font-medium text-ink-900">Password</span>
              <input
                type="password"
                name="password"
                required
                autoComplete="current-password"
                className="w-full rounded-lg border border-ink-900/15 bg-white px-3 py-2 text-sm outline-none transition focus:border-leaf-500"
              />
            </label>
            <button
              type="submit"
              className="w-full rounded-lg bg-ink-900 px-4 py-2.5 text-sm font-semibold text-sand-50 transition hover:bg-leaf-700"
            >
              Sign in
            </button>
          </form>
        )}
      </div>
    </main>
  );
}
