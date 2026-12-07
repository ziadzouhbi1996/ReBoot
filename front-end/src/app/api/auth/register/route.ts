import { forwardAuthRequest } from "@/lib/server/auth-routes";

export async function POST(request: Request) {
  return forwardAuthRequest(request, "/auth/register");
}
