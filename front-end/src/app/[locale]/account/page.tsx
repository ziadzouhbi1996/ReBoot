import type { Metadata } from "next";
import { getTranslations, setRequestLocale } from "next-intl/server";

import { LogoutButton } from "@/components/auth/logout-button";
import { Card } from "@/components/ui/card";
import { redirect } from "@/i18n/navigation";
import { getCurrentUser } from "@/lib/server/session";

type Props = { params: Promise<{ locale: string }> };

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { locale } = await params;
  const t = await getTranslations({ locale, namespace: "account" });
  return { title: t("title") };
}

export default async function AccountPage({ params }: Props) {
  const { locale } = await params;
  setRequestLocale(locale);

  const user = await getCurrentUser();
  if (!user) {
    return redirect({ href: { pathname: "/login", query: { next: "/account" } }, locale });
  }
  if (!user.profile_complete) {
    return redirect({ href: "/complete-profile", locale });
  }

  const t = await getTranslations("account");
  const fullName = [user.first_name, user.middle_name, user.last_name].filter(Boolean).join(" ");
  const methods = [
    user.has_password ? t("passwordSignIn") : null,
    user.has_google ? t("googleSignIn") : null,
  ];

  const rows: { label: string; value: string; ltr?: boolean }[] = [
    { label: t("name"), value: fullName },
    { label: t("email"), value: user.email, ltr: true },
    { label: t("username"), value: user.username ?? "", ltr: true },
    { label: t("phone"), value: user.phone_number ?? "", ltr: true },
  ];

  return (
    <div className="flex flex-1 justify-center bg-surface px-4 py-10 sm:py-16">
      <div className="flex w-full max-w-2xl flex-col gap-6">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h1 className="font-display text-2xl font-bold">
              {t("greeting", { name: user.first_name })}
            </h1>
            {user.is_staff && (
              <span className="mt-1 inline-block rounded-full bg-primary/10 px-2.5 py-0.5 text-xs font-semibold text-primary">
                {t("staff")}
              </span>
            )}
          </div>
          <LogoutButton />
        </div>

        <Card className="p-6">
          <h2 className="mb-4 font-display text-lg font-bold">{t("details")}</h2>
          <dl className="divide-y divide-border">
            {rows.map((row) => (
              <div key={row.label} className="grid grid-cols-3 gap-4 py-3 text-sm">
                <dt className="text-muted-foreground">{row.label}</dt>
                <dd
                  className="col-span-2 font-medium break-words"
                  dir={row.ltr ? "ltr" : undefined}
                >
                  {row.value}
                </dd>
              </div>
            ))}
            <div className="grid grid-cols-3 gap-4 py-3 text-sm">
              <dt className="text-muted-foreground">{t("signIn")}</dt>
              <dd className="col-span-2 font-medium">
                {methods.filter(Boolean).join(" · ") || "—"}
              </dd>
            </div>
          </dl>
          <p className="mt-4 text-xs text-muted-foreground">{t("logoutHint")}</p>
        </Card>
      </div>
    </div>
  );
}
