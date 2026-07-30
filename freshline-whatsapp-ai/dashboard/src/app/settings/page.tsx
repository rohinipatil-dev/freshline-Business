import { uploadCatalog } from "@/app/actions";
import { Shell } from "@/components/Shell";
import { getCatalogStats } from "@/lib/api";

export default async function SettingsPage({
  searchParams,
}: {
  searchParams: Promise<{ ok?: string; error?: string }>;
}) {
  const { ok, error } = await searchParams;

  let stats: Awaited<ReturnType<typeof getCatalogStats>> | null = null;
  let statsError: string | null = null;
  try {
    stats = await getCatalogStats();
  } catch (e) {
    statsError = e instanceof Error ? e.message : "Failed to load catalog stats";
  }

  return (
    <Shell
      title="Settings"
      subtitle="Update the live product catalog — SKUs, names, MOQs, and VAT-inclusive prices."
    >
      {ok ? (
        <div className="mb-5 rounded-lg border border-leaf-500/30 bg-leaf-500/10 px-4 py-3 text-sm text-leaf-700">
          {ok}
        </div>
      ) : null}
      {error ? (
        <div className="mb-5 rounded-lg border border-coral-500/30 bg-coral-500/10 px-4 py-3 text-sm text-coral-600">
          {error}
        </div>
      ) : null}

      <section className="mb-8 rounded-xl bg-white/80 p-6 shadow-sm ring-1 ring-ink-900/8">
        <h2 className="text-lg font-semibold text-ink-950">Current catalog</h2>
        {statsError ? (
          <p className="mt-3 text-sm text-coral-600">{statsError}</p>
        ) : stats ? (
          <>
            <p className="mt-2 text-3xl font-semibold tabular-nums text-ink-950">
              {stats.total_skus.toLocaleString()}
              <span className="ml-2 text-sm font-medium text-ink-700/70">SKUs live</span>
            </p>
            {stats.categories.length > 0 ? (
              <ul className="mt-4 grid gap-2 sm:grid-cols-2 md:grid-cols-3">
                {stats.categories.map((c) => (
                  <li
                    key={c.name}
                    className="flex items-center justify-between rounded-md bg-sand-50 px-3 py-2 text-sm ring-1 ring-ink-900/5"
                  >
                    <span className="truncate text-ink-800">{c.name}</span>
                    <span className="ml-2 tabular-nums text-ink-700/70">{c.count}</span>
                  </li>
                ))}
              </ul>
            ) : null}
          </>
        ) : null}
      </section>

      <section className="rounded-xl bg-white/80 p-6 shadow-sm ring-1 ring-ink-900/8">
        <h2 className="text-lg font-semibold text-ink-950">Upload catalog Excel</h2>
        <p className="mt-2 max-w-2xl text-sm text-ink-700/80">
          Use the standard Freshline export with columns{" "}
          <span className="font-medium text-ink-900">Sku Code FreshLine</span>,{" "}
          <span className="font-medium text-ink-900">Product Description</span>,{" "}
          <span className="font-medium text-ink-900">Category</span>,{" "}
          <span className="font-medium text-ink-900">Brand</span>,{" "}
          <span className="font-medium text-ink-900">Customer MOQ</span>, and{" "}
          <span className="font-medium text-ink-900">RSP With VAT</span>. Matching SKUs
          are updated; new SKUs are added.
        </p>

        <form action={uploadCatalog} className="mt-6 space-y-5">
          <label className="block max-w-xl">
            <span className="mb-1 block text-sm font-medium text-ink-900">Excel file</span>
            <input
              type="file"
              name="file"
              accept=".xlsx,.xls,application/vnd.openxmlformats-officedocument.spreadsheetml.sheet,application/vnd.ms-excel"
              required
              className="block w-full text-sm text-ink-800 file:mr-4 file:rounded-md file:border-0 file:bg-ink-900 file:px-4 file:py-2 file:text-sm file:font-semibold file:text-sand-50 hover:file:bg-leaf-700"
            />
          </label>

          <label className="flex max-w-xl cursor-pointer items-start gap-3 text-sm text-ink-800">
            <input
              type="checkbox"
              name="prune"
              className="mt-1 h-4 w-4 rounded border-ink-900/20 text-leaf-600 focus:ring-leaf-500"
            />
            <span>
              <span className="font-medium text-ink-950">Remove SKUs missing from this file</span>
              <span className="mt-0.5 block text-ink-700/70">
                Use when products are delisted. Leave unchecked for price-only updates.
              </span>
            </span>
          </label>

          <button
            type="submit"
            className="rounded-lg bg-ink-900 px-5 py-2.5 text-sm font-semibold text-sand-50 transition hover:bg-leaf-700"
          >
            Update catalog
          </button>
        </form>
      </section>
    </Shell>
  );
}
