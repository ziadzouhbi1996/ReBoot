import type { Metadata } from "next";
import { getTranslations, setRequestLocale } from "next-intl/server";

import { AuthShell } from "@/components/auth/auth-shell";
import { CompleteProfileForm } from "@/components/auth/complete-profile-form";
import { redirect } from "@/i18n/navigation";
import { getCurrentUser } from "@/lib/server/session";

type Props = { params: Promise<{ locale: string }> };

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { locale } = await params;
  const t = await getTranslations({ locale, namespace: "auth.completeProfile" });
  return { title: t("title") };
}

export default async function CompleteProfilePage({ params }: Props) {
  const { locale } = await params;
  setRequestLocale(locale);

  const user = await getCurrentUser();
  if (!user) {
    return redirect({ href: { pathname: "/login", query: { next: "/complete-profile" } }, locale });
  }
  if (user.profile_complete) {
    return redirect({ href: "/account", locale });
  }

  const t = await getTranslations("auth.completeProfile");
  return (
    <AuthShell title={t("title")} subtitle={t("subtitle")} wide>
      <CompleteProfileForm user={user} />
    </AuthShell>
  );
}
