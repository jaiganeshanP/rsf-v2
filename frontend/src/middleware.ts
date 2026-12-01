import { NextResponse } from "next/server";
import type { NextRequest } from "next/server";

const PUBLIC_PATHS = [
  "/",
  "/welcome",
  "/demo",
  "/login",
  "/signup",
  "/forgot-password",
  "/favicon.ico",
  "/icon.png",
  "/apple-icon.png",
  "/brand",
  "/frameworks",
  "/skills",
  "/intelligence",
  "/manager",
  "/planning",
  "/evolution",
  "/assessments",
  "/me",
  "/org",
  "/mobility",
];

export function middleware(request: NextRequest) {
  const { pathname } = request.nextUrl;

  // Allow static files, api requests, and Next.js internals
  if (
    pathname.startsWith("/_next") ||
    pathname.startsWith("/api") ||
    pathname.startsWith("/static") ||
    PUBLIC_PATHS.some((path) => pathname === path || pathname.startsWith(path + "/"))
  ) {
    return NextResponse.next();
  }

  // Check authentication via session cookie or authorization header
  const sessionToken =
    request.cookies.get("rsip_session")?.value ||
    request.cookies.get("rsf_session")?.value ||
    request.cookies.get("token")?.value;

  // Client-side authentication may also be stored in localStorage; if no cookie,
  // allow the page to load if it's the client application, but provide server-side redirection
  // when an explicit session check is active.
  // Note: For SSR protection, redirect to /login if unauthenticated.
  if (!sessionToken && pathname !== "/login") {
    // If user has not authenticated, redirect to login
    // However, since rsf stores token in localStorage by default, we check if this request has a cookie.
    // If no cookie is present, redirect to /login
    const loginUrl = new URL("/login", request.url);
    loginUrl.searchParams.set("from", pathname + request.nextUrl.search);
    return NextResponse.redirect(loginUrl);
  }

  return NextResponse.next();
}

export const config = {
  matcher: [
    /*
     * Match all request paths except for the ones starting with:
     * - api (API routes)
     * - _next/static (static files)
     * - _next/image (image optimization files)
     * - favicon.ico, icon.png, apple-icon.png, brand/ (static icon & brand files)
     */
    "/((?!api|_next/static|_next/image|favicon.ico|icon\\.png|apple-icon\\.png|brand/).*)",
  ],
};

