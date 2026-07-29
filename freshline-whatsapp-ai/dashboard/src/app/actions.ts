"use server";

import { revalidatePath } from "next/cache";
import { redirect } from "next/navigation";
import { updateOrderStatus } from "@/lib/api";
import { clearSession, createSession, validatePassword } from "@/lib/auth";

export async function setOrderStatus(orderId: string, status: string) {
  await updateOrderStatus(orderId, status);
  revalidatePath("/");
  revalidatePath(`/orders/${orderId}`);
}

export async function loginDashboard(formData: FormData) {
  const password = String(formData.get("password") || "");
  if (!validatePassword(password)) {
    redirect("/login?error=1");
  }
  await createSession();
  redirect("/");
}

export async function logoutDashboard() {
  await clearSession();
  redirect("/login");
}
