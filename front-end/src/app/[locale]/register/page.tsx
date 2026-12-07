import type { Metadata } from "next";
import { getTranslations, setRequestLocale } from "next-intl/server";

import { AuthShell } from "@/components/auth/auth-shell";
import { RegisterForm } from "@/components/auth/register-form";
import { redirect } from "@/i18n/navigation";
import { getCurrentUser } from "@/lib/server/session";
import { safeNextPath } from "@/lib/utils";

type Props = {
  params: Promise<{ locale: string }>;
  searchParams: Promise<{ next?: string }>;
};

export async function generateMetadata({ params }: Pick<Props, "params">): Promise<Metadata> {
  const { locale } = await params;
  const t = await getTranslations({ locale, namespace: "nav" });
  return { title: t("register") };
}

export default async function RegisterPage({ params, searchParams }: Props) {
  const { locale } = await params;
  setRequestLocale(locale);
  const { next } = await searchParams;

  const user = await getCurrentUser();
  if (user) {
    redirect({ href: user.profile_complete ? safeNextPath(next) : "/complete-profile", locale });
  }

  const t = await getTranslations("auth.register");
  return (
    <AuthShell title={t("title")} subtitle={t("subtitle")} wide>
      <RegisterForm next={next} />
    </AuthShell>
  );
}
