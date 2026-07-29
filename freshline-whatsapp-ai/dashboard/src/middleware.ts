import { NextResponse } from "next/server";
import type { NextRequest } from "next/server";

const SESSION_COOKIE = "freshline_ops_session";

function authConfigured(): boolean {
  return Boolean(
    process.env.DASHBOARD_PASSWORD &&
      (process.env.DASHBOARD_SESSION_SECRET || process.env.DASHBOARD_API_KEY)
  );
}

export function middleware(request: NextRequest) {
  const { pathname } = request.nextUrl;

  if (
    pathname.startsWith("/_next") ||
    pathname.startsWith("/favicon") ||
    pathname === "/login"
  ) {
    return NextResponse.next();
  }

  if (!authConfigured()) {
    return NextResponse.next();
  }

  const token = request.cookies.get(SESSION_COOKIE)?.value;
  const expected = process.env.DASHBOARD_SESSION_SECRET || process.env.DASHBOARD_API_KEY || "";
  if (token && token === expected) {
    return NextResponse.next();
  }

  const loginUrl = new URL("/login", request.url);
  return NextResponse.redirect(loginUrl);
}

export const config = {
  matcher: ["/((?!_next/static|_next/image|.*\\..*).*)"],
};
