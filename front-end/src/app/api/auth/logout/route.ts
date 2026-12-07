import { cookies } from "next/headers";
import { NextResponse } from "next/server";

import { django } from "@/lib/server/django";
import { REFRESH_COOKIE, clearSessionCookies } from "@/lib/server/session";

export async function POST() {
  const refresh = (await cookies()).get(REFRESH_COOKIE)?.value;
  if (refresh) {
    await django("/auth/logout", { method: "POST", body: { refresh } });
  }
  const response = new NextResponse(null, { status: 204 });
  clearSessionCookies(response);
  return response;
}
