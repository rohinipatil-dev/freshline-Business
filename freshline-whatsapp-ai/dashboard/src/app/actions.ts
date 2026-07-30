"use server";

import { revalidatePath } from "next/cache";
import { redirect } from "next/navigation";
import { importCatalogFile, updateOrderStatus } from "@/lib/api";
import { clearSession, createSession, validateCredentials } from "@/lib/auth";

export async function setOrderStatus(orderId: string, status: string) {
  await updateOrderStatus(orderId, status);
  revalidatePath("/");
  revalidatePath(`/orders/${orderId}`);
}

export async function loginDashboard(formData: FormData) {
  const email = String(formData.get("email") || "");
  const password = String(formData.get("password") || "");
  if (!validateCredentials(email, password)) {
    redirect("/login?error=1");
  }
  await createSession();
  redirect("/");
}

export async function logoutDashboard() {
  await clearSession();
  redirect("/login");
}

export async function uploadCatalog(formData: FormData) {
  const file = formData.get("file");
  const prune = String(formData.get("prune") || "") === "on";

  if (!(file instanceof File) || file.size === 0) {
    redirect("/settings?error=" + encodeURIComponent("Choose an Excel catalog file to upload."));
  }

  const name = file.name.toLowerCase();
  if (!name.endsWith(".xlsx") && !name.endsWith(".xls")) {
    redirect(
      "/settings?error=" +
        encodeURIComponent("Upload a Freshline Excel export (.xlsx or .xls).")
    );
  }

  try {
    const result = await importCatalogFile(file, prune);
    const msg =
      `Updated ${result.imported} SKUs` +
      (prune ? `, pruned ${result.pruned}` : "") +
      `. Catalog now has ${result.total_in_db} products.`;
    revalidatePath("/settings");
    redirect("/settings?ok=" + encodeURIComponent(msg));
  } catch (e) {
    // Next.js redirect() throws; rethrow so navigation still works.
    if (
      typeof e === "object" &&
      e !== null &&
      "digest" in e &&
      String((e as { digest?: string }).digest || "").startsWith("NEXT_REDIRECT")
    ) {
      throw e;
    }
    const detail = e instanceof Error ? e.message : "Catalog upload failed";
    redirect("/settings?error=" + encodeURIComponent(detail));
  }
}
