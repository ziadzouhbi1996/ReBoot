"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { useTranslations } from "next-intl";
import type { z } from "zod";

import { Button } from "@/components/ui/button";
import { Alert } from "@/components/ui/card";
import { useRouter } from "@/i18n/navigation";
import { sendJson } from "@/lib/client-api";
import { applyApiErrors } from "@/lib/forms";
import type { User } from "@/lib/types";
import { PROFILE_FIELDS, profileSchema } from "@/lib/validation";

import { FormField } from "./form-field";

export function CompleteProfileForm({ user }: { user: User }) {
  const t = useTranslations("auth.register");
  const tc = useTranslations("auth.completeProfile");
  const tv = useTranslations("validation");
  const tErrors = useTranslations("errors");
  const router = useRouter();
  const [formError, setFormError] = useState<string | null>(null);

  const schema = profileSchema(tv);
  type Values = z.infer<typeof schema>;

  const {
    register,
    handleSubmit,
    setError,
    formState: { errors, isSubmitting },
  } = useForm<Values>({
    resolver: zodResolver(schema),
    defaultValues: {
      first_name: user.first_name,
      middle_name: user.middle_name,
      last_name: user.last_name,
      username: user.username ?? "",
      phone_number: user.phone_number ?? "",
    },
  });

  async function onSubmit(values: Values) {
    setFormError(null);
    const result = await sendJson<User>("/api/auth/profile", values, "PATCH");
    if (result.ok) {
      router.replace("/account");
      router.refresh();
      return;
    }
    if (result.status === 401) {
      router.replace("/login");
      return;
    }
    setFormError(
      result.network
        ? tErrors("network")
        : applyApiErrors(result.error, setError, PROFILE_FIELDS, tErrors("generic")),
    );
  }

  return (
    <form onSubmit={handleSubmit(onSubmit)} noValidate className="flex flex-col gap-4">
      {formError && <Alert>{formError}</Alert>}

      <FormField id="email" label={t("email")} value={user.email} readOnly disabled dir="ltr" />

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
        readOnly={Boolean(user.username)}
        error={errors.username?.message}
        {...register("username")}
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

      <Button type="submit" width="full" disabled={isSubmitting}>
        {isSubmitting ? tc("submitting") : tc("submit")}
      </Button>
    </form>
  );
}
