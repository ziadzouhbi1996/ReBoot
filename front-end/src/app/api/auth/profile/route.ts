import { NextResponse } from "next/server";

import { django } from "@/lib/server/django";
import { getAccessToken, setSessionCookies } from "@/lib/server/session";
import type { User } from "@/lib/types";

/** Complete / update the signed-in user's profile. */
export async function PATCH(request: Request) {
  const session = await getAccessToken();
  if (!session) {
    return NextResponse.json({ detail: "Please log in again." }, { status: 401 });
  }

  const body = await request.json().catch(() => ({}));
  const result = await django<User>("/auth/me/profile", {
    method: "PATCH",
    body,
    token: session.token,
  });

  const response = NextResponse.json(result.data ?? { detail: "Request failed." }, {
    status: result.status,
  });
  if (session.refreshed) setSessionCookies(response, session.token);
  return response;
}
