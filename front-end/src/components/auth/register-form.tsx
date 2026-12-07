"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { useTranslations } from "next-intl";
import type { z } from "zod";

import { Button } from "@/components/ui/button";
import { Alert } from "@/components/ui/card";
import { Link } from "@/i18n/navigation";
import { sendJson } from "@/lib/client-api";
import { applyApiErrors } from "@/lib/forms";
import type { AuthResult } from "@/lib/types";
import { REGISTER_FIELDS, registerSchema } from "@/lib/validation";

import { FormField, PasswordField } from "./form-field";
import { GoogleButton } from "./google-button";
import { OrDivider } from "./or-divider";
import { useAfterAuth, useGoogleSignIn } from "./use-auth-redirect";

export function RegisterForm({ next }: { next?: string }) {
  const t = useTranslations("auth.register");
  const tv = useTranslations("validation");
  const tErrors = useTranslations("errors");
  const afterAuth = useAfterAuth(next);
  const google = useGoogleSignIn(next);
  const [formError, setFormError] = useState<string | null>(null);

  const schema = registerSchema(tv);
  type Values = z.infer<typeof schema>;

  const {
    register,
    handleSubmit,
    setError,
    formState: { errors, isSubmitting },
  } = useForm<Values>({
    resolver: zodResolver(schema),
    defaultValues: {
      first_name: "",
      middle_name: "",
      last_name: "",
      username: "",
      email: "",
      phone_number: "",
      password: "",
      confirm_password: "",
    },
  });

  async function onSubmit({ confirm_password: _confirm, ...values }: Values) {
    setFormError(null);
    const result = await sendJson<AuthResult>("/api/auth/register", values);
    if (result.ok) {
      afterAuth(result.data.user);
      return;
    }
    setFormError(
      result.network
        ? tErrors("network")
        : applyApiErrors(result.error, setError, REGISTER_FIELDS, tErrors("generic")),
    );
  }

  const busy = isSubmitting || google.pending;
  const topError = formError ?? google.error;

  return (
    <div className="flex flex-col gap-6">
      {topError && <Alert>{topError}</Alert>}

      <GoogleButton text="signup_with" onCredential={google.signIn} disabled={busy} />
      <OrDivider />

      <form onSubmit={handleSubmit(onSubmit)} noValidate className="flex flex-col gap-4">
        <div className="grid gap-4 sm:grid-cols-3">
          <FormField
            id="first_name"
            label={t("firstName")}
            autoComplete="given-name"
            error={errors.first_name?.message}
            {...register("first_name")}
          />
          <FormField
            id="middle_name"
            label={t("middleName")}
            optional
            autoComplete="additional-name"
            error={errors.middle_name?.message}
            {...register("middle_name")}
          />
          <FormField
            id="last_name"
            label={t("lastName")}
            autoComplete="family-name"
            error={errors.last_name?.message}
            {...register("last_name")}
          />
        </div>

        <FormField
          id="username"
          label={t("username")}
          hint={t("usernameHint")}
          autoComplete="username"
          autoCapitalize="none"
          spellCheck={false}
          dir="ltr"
          error={errors.username?.message}
          {...register("username")}
        />
        <FormField
          id="email"
          type="email"
          label={t("email")}
          autoComplete="email"
          dir="ltr"
          error={errors.email?.message}
          {...register("email")}
        />
        <FormField
          id="phone_number"
          type="tel"
          label={t("phone")}
          hint={t("phoneHint")}
          autoComplete="tel"
          dir="ltr"
          error={errors.phone_number?.message}
          {...register("phone_number")}
        />
        <PasswordField
          id="password"
          label={t("password")}
          hint={t("passwordHint")}
          autoComplete="new-password"
          error={errors.password?.message}
          {...register("password")}
        />
        <PasswordField
          id="confirm_password"
          label={t("confirmPassword")}
          autoComplete="new-password"
          error={errors.confirm_password?.message}
          {...register("confirm_password")}
        />

        <Button type="submit" width="full" disabled={busy}>
          {isSubmitting ? t("submitting") : t("submit")}
        </Button>
      </form>

      <p className="text-center text-sm text-muted-foreground">
        {t("haveAccount")}{" "}
        <Link
          href={next ? { pathname: "/login", query: { next } } : "/login"}
          className="font-semibold text-primary hover:underline"
        >
          {t("loginLink")}
        </Link>
      </p>
    </div>
  );
}
