import { getTranslations, setRequestLocale } from "next-intl/server";

import { Logo } from "@/components/logo";
import { buttonVariants } from "@/components/ui/button";
import { Link } from "@/i18n/navigation";

export default async function HomePage({ params }: { params: Promise<{ locale: string }> }) {
  const { locale } = await params;
  setRequestLocale(locale);
  const t = await getTranslations("home");

  const points = [
    { title: t("point1Title"), text: t("point1Text") },
    { title: t("point2Title"), text: t("point2Text") },
    { title: t("point3Title"), text: t("point3Text") },
  ];

  return (
    <div className="flex flex-1 flex-col">
      <section className="bg-[#0b1220] text-white">
        <div className="mx-auto flex max-w-6xl flex-col items-start gap-6 px-4 py-16 sm:py-24">
          <span className="rounded-full border border-white/20 px-3 py-1 text-xs font-semibold tracking-wide text-green-300 uppercase">
            {t("badge")}
          </span>
          <Logo className="text-5xl sm:text-6xl" />
          <h1 className="max-w-2xl font-display text-3xl font-bold sm:text-4xl">{t("title")}</h1>
          <p className="max-w-xl text-lg text-slate-300">{t("subtitle")}</p>
          <div className="flex flex-wrap gap-3">
            <Link href="/register" className={buttonVariants({ variant: "primary" })}>
              {t("ctaRegister")}
            </Link>
            <Link
              href="/login"
              className={buttonVariants({
                variant: "outline",
                className: "border-white/30 bg-transparent text-white hover:bg-white/10",
              })}
            >
              {t("ctaLogin")}
            </Link>
          </div>
        </div>
      </section>

      <section className="mx-auto grid w-full max-w-6xl gap-6 px-4 py-12 sm:grid-cols-3">
        {points.map((point) => (
          <div key={point.title} className="rounded-lg bg-surface p-6">
            <h2 className="font-display text-lg font-bold">{point.title}</h2>
            <p className="mt-2 text-sm text-muted-foreground">{point.text}</p>
          </div>
        ))}
      </section>
    </div>
  );
}
