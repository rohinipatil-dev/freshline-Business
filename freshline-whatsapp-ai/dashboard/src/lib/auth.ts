import { randomBytes, timingSafeEqual } from "crypto";
import { cookies } from "next/headers";

const SESSION_COOKIE = "freshline_ops_session";
const DEFAULT_EMAIL = "freshlineadmin@autothinker.org";

function dashboardPassword(): string {
  return process.env.DASHBOARD_PASSWORD || "";
}

function dashboardEmail(): string {
  return (process.env.DASHBOARD_EMAIL || DEFAULT_EMAIL).trim().toLowerCase();
}

function sessionSecret(): string {
  return process.env.DASHBOARD_SESSION_SECRET || process.env.DASHBOARD_API_KEY || "";
}

function sessionTokenValue(): string {
  return sessionSecret();
}

function safeEqual(a: string, b: string): boolean {
  try {
    const left = Buffer.from(a);
    const right = Buffer.from(b);
    if (left.length !== right.length) return false;
    return timingSafeEqual(left, right);
  } catch {
    return false;
  }
}

export function isDashboardAuthConfigured(): boolean {
  return Boolean(dashboardPassword() && sessionSecret());
}

export function allowedDashboardEmail(): string {
  return dashboardEmail();
}

export async function isAuthenticated(): Promise<boolean> {
  if (!isDashboardAuthConfigured()) return true;

  const token = (await cookies()).get(SESSION_COOKIE)?.value;
  if (!token) return false;

  return safeEqual(token, sessionTokenValue());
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

export function validateCredentials(email: string, password: string): boolean {
  const expectedEmail = dashboardEmail();
  const expectedPassword = dashboardPassword();
  if (!expectedPassword) return false;

  const normalizedEmail = (email || "").trim().toLowerCase();
  return safeEqual(normalizedEmail, expectedEmail) && safeEqual(password, expectedPassword);
}

export function generateSessionSecret(): string {
  return randomBytes(24).toString("hex");
}
