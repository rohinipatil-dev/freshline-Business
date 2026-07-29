import { randomBytes, timingSafeEqual } from "crypto";
import { cookies } from "next/headers";

const SESSION_COOKIE = "freshline_ops_session";

function dashboardPassword(): string {
  return process.env.DASHBOARD_PASSWORD || "";
}

function sessionSecret(): string {
  return process.env.DASHBOARD_SESSION_SECRET || process.env.DASHBOARD_API_KEY || "";
}

function sessionTokenValue(): string {
  return sessionSecret();
}

export function isDashboardAuthConfigured(): boolean {
  return Boolean(dashboardPassword() && sessionSecret());
}

export async function isAuthenticated(): Promise<boolean> {
  if (!isDashboardAuthConfigured()) return true;

  const token = (await cookies()).get(SESSION_COOKIE)?.value;
  if (!token) return false;

  const expected = sessionTokenValue();
  try {
    return timingSafeEqual(Buffer.from(token), Buffer.from(expected));
  } catch {
    return false;
  }
}

export async function createSession(): Promise<void> {
  const store = await cookies();
  store.set(SESSION_COOKIE, sessionTokenValue(), {
    httpOnly: true,
    secure: true,
    sameSite: "lax",
    path: "/",
    maxAge: 60 * 60 * 12,
  });
}

export async function clearSession(): Promise<void> {
  const store = await cookies();
  store.set(SESSION_COOKIE, "", {
    httpOnly: true,
    secure: true,
    sameSite: "lax",
    path: "/",
    maxAge: 0,
  });
}

export function validatePassword(input: string): boolean {
  const expected = dashboardPassword();
  if (!expected) return true;
  try {
    return timingSafeEqual(Buffer.from(input), Buffer.from(expected));
  } catch {
    return false;
  }
}

export function generateSessionSecret(): string {
  return randomBytes(24).toString("hex");
}
