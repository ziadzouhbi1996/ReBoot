"use client";

import { useCallback, useState } from "react";
import { useTranslations } from "next-intl";

import { useRouter } from "@/i18n/navigation";
import { sendJson } from "@/lib/client-api";
import type { AuthResult, User } from "@/lib/types";
import { safeNextPath } from "@/lib/utils";

/** Where to go after logging in: complete the profile first if details are missing. */
export function useAfterAuth(next?: string) {
  const router = useRouter();
  return useCallback(
    (user: User) => {
      router.replace(user.profile_complete ? safeNextPath(next) : "/complete-profile");
      router.refresh();
    },
    [router, next],
  );
}

/** Shared Google sign-in handler for the login and register pages. */
export function useGoogleSignIn(next?: string) {
  const tErrors = useTranslations("errors");
  const afterAuth = useAfterAuth(next);
  const [pending, setPending] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const signIn = useCallback(
    async (credential: string) => {
      setPending(true);
      setError(null);
      const result = await sendJson<AuthResult>("/api/auth/google", { credential });
      if (result.ok) {
        afterAuth(result.data.user);
        return;
      }
      setPending(false);
      if (result.network) setError(tErrors("network"));
      else if (typeof result.error?.detail === "string") setError(result.error.detail);
      else setError(tErrors("generic"));
    },
    [afterAuth, tErrors],
  );

  return { signIn, pending, error };
}
