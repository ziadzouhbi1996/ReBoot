"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { useTranslations } from "next-intl";
import { z } from "zod";

import { Button } from "@/components/ui/button";
import { Alert } from "@/components/ui/card";
import { Link } from "@/i18n/navigation";
import { sendJson } from "@/lib/client-api";
import { applyApiErrors } from "@/lib/forms";
import type { AuthResult } from "@/lib/types";

import { FormField, PasswordField } from "./form-field";
import { GoogleButton } from "./google-button";
import { OrDivider } from "./or-divider";
import { useAfterAuth, useGoogleSignIn } from "./use-auth-redirect";

export function LoginForm({ next }: { next?: string }) {
  const t = useTranslations("auth.login");
  const tv = useTranslations("validation");
  const tErrors = useTranslations("errors");
  const afterAuth = useAfterAuth(next);
  const google = useGoogleSignIn(next);
  const [formError, setFormError] = useState<string | null>(null);

  const schema = z.object({
    identifier: z.string().trim().min(1, tv("required")),
    password: z.string().min(1, tv("required")),
  });
  type Values = z.infer<typeof schema>;

  const {
    register,
    handleSubmit,
    setError,
    formState: { errors, isSubmitting },
  } = useForm<Values>({
    resolver: zodResolver(schema),
    defaultValues: { identifier: "", password: "" },
  });

  async function onSubmit(values: Values) {
    setFormError(null);
    const result = await sendJson<AuthResult>("/api/auth/login", values);
    if (result.ok) {
      afterAuth(result.data.user);
      return;
    }
    setFormError(
      result.network
        ? tErrors("network")
        : applyApiErrors(result.error, setError, ["identifier", "password"], tErrors("generic")),
    );
  }

  const busy = isSubmitting || google.pending;
  const topError = formError ?? google.error;

  return (
    <div className="flex flex-col gap-6">
      {topError && <Alert>{topError}</Alert>}

      <GoogleButton text="signin_with" onCredential={google.signIn} disabled={busy} />
      <OrDivider />

      <form onSubmit={handleSubmit(onSubmit)} noValidate className="flex flex-col gap-4">
        <FormField
          id="identifier"
          label={t("identifier")}
          autoComplete="username"
          autoCapitalize="none"
          spellCheck={false}
          error={errors.identifier?.message}
          {...register("identifier")}
        />
        <PasswordField
          id="password"
          label={t("password")}
          autoComplete="current-password"
          error={errors.password?.message}
          {...register("password")}
        />
        <Button type="submit" width="full" disabled={busy}>
          {isSubmitting ? t("submitting") : t("submit")}
        </Button>
      </form>

      <p className="text-center text-sm text-muted-foreground">
        {t("noAccount")}{" "}
        <Link
          href={next ? { pathname: "/register", query: { next } } : "/register"}
          className="font-semibold text-primary hover:underline"
        >
          {t("registerLink")}
        </Link>
      </p>
    </div>
  );
}
