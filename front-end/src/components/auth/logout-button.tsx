"use client";

import { useState } from "react";
import { useTranslations } from "next-intl";

import { Button } from "@/components/ui/button";
import { useRouter } from "@/i18n/navigation";
import { sendJson } from "@/lib/client-api";

export function LogoutButton() {
  const t = useTranslations("account");
  const router = useRouter();
  const [pending, setPending] = useState(false);

  async function logout() {
    setPending(true);
    await sendJson("/api/auth/logout");
    router.replace("/login");
    router.refresh();
  }

  return (
    <Button variant="outline" onClick={logout} disabled={pending}>
      {pending ? t("loggingOut") : t("logout")}
    </Button>
  );
}
