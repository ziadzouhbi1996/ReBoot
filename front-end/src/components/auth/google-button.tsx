"use client";

import { useEffect, useRef } from "react";
import { useLocale, useTranslations } from "next-intl";

type GoogleCredentialResponse = { credential: string };

type GoogleIdentity = {
  accounts: {
    id: {
      initialize: (options: {
        client_id: string;
        callback: (response: GoogleCredentialResponse) => void;
        ux_mode?: "popup" | "redirect";
      }) => void;
      renderButton: (
        element: HTMLElement,
        options: {
          theme?: "outline" | "filled_blue" | "filled_black";
          size?: "large" | "medium" | "small";
          text?: "signin_with" | "signup_with" | "continue_with";
          shape?: "rectangular" | "pill";
          width?: number;
          locale?: string;
        },
      ) => void;
    };
  };
};

declare global {
  interface Window {
    google?: GoogleIdentity;
  }
}

const SCRIPT_ID = "google-identity-services";
const CLIENT_ID = process.env.NEXT_PUBLIC_GOOGLE_CLIENT_ID;

function loadGoogleScript(onLoad: () => void) {
  if (window.google?.accounts?.id) {
    onLoad();
    return;
  }
  let script = document.getElementById(SCRIPT_ID) as HTMLScriptElement | null;
  if (!script) {
    script = document.createElement("script");
    script.id = SCRIPT_ID;
    script.src = "https://accounts.google.com/gsi/client";
    script.async = true;
    script.defer = true;
    document.head.appendChild(script);
  }
  script.addEventListener("load", onLoad, { once: true });
}

type GoogleButtonProps = {
  text: "signin_with" | "signup_with";
  onCredential: (credential: string) => void;
  disabled?: boolean;
};

/** "Sign in with Google" button from Google Identity Services (popup, no redirect). */
export function GoogleButton({ text, onCredential, disabled }: GoogleButtonProps) {
  const t = useTranslations("auth");
  const locale = useLocale();
  const container = useRef<HTMLDivElement>(null);
  const callback = useRef(onCredential);

  useEffect(() => {
    callback.current = onCredential;
  }, [onCredential]);

  useEffect(() => {
    if (!CLIENT_ID) return;
    loadGoogleScript(() => {
      const google = window.google;
      if (!google || !container.current) return;
      google.accounts.id.initialize({
        client_id: CLIENT_ID,
        callback: (response) => callback.current(response.credential),
        ux_mode: "popup",
      });
      google.accounts.id.renderButton(container.current, {
        theme: "outline",
        size: "large",
        shape: "rectangular",
        text,
        width: Math.min(container.current.offsetWidth || 400, 400),
        locale,
      });
    });
  }, [text, locale]);

  if (!CLIENT_ID) {
    return <p className="text-center text-sm text-muted-foreground">{t("googleNotConfigured")}</p>;
  }

  return (
    <div
      ref={container}
      aria-busy={disabled}
      className={
        disabled ? "pointer-events-none flex justify-center opacity-60" : "flex justify-center"
      }
    />
  );
}
