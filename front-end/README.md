# ReBoot Front-end

The ReBoot storefront, built with Next.js. It talks to the Django API in the repository root
(`/api/v1/`).

## Stack

- **Next.js 16** (App Router) + React 19 + TypeScript
- **Tailwind CSS 4** with ReBoot brand tokens (`src/app/globals.css`)
- **next-intl**: English (`/en/...`) and Arabic (`/ar/...`) with right-to-left layout.
  Texts live in `messages/en.json` and `messages/ar.json`
- **React Hook Form + Zod** for forms and validation
- **Google Identity Services** for "Sign in with Google"

## Running it

The `frontend` service in the root `docker-compose.yml` runs it, so it starts with
`make up` and in Codespaces automatically:

- Website: http://localhost:3000 (in Codespaces: the forwarded port **3000**)
- Logs: `make fe-logs`
- After changing `package.json`: `make fe-install`
- Lint / type check: `make fe-lint`, `make fe-typecheck`

Running it without Docker (Django must be running on port 8000):

```bash
cd front-end
cp .env.example .env.local
npm install
npm run dev
```

Commit `package-lock.json` after the first `npm install` so everyone gets the same versions.

## How authentication works

```
Browser ──► Next.js route handlers (/api/auth/*) ──► Django API (/api/v1/auth/*)
                    │
                    └── stores the Django tokens in httpOnly cookies
```

- The browser never sees the tokens. They are kept in `reboot_access` (30 min) and
  `reboot_refresh` (14 days) httpOnly cookies.
- Server components call `getCurrentUser()` (`src/lib/server/session.ts`). It uses the access
  token and falls back to the refresh token when the access token has expired.
- Pages:
  - `/login`: email, username or phone + password, or Google
  - `/register`: full details, or Google
  - `/complete-profile`: after a Google sign-up, asks for username, phone and any missing names
  - `/account`: profile and log out (signs out on all devices)

## Structure

```
messages/                  en.json, ar.json
src/
  proxy.ts                 adds the locale to URLs (/ → /en)
  i18n/                    next-intl routing, navigation helpers, request config
  app/
    [locale]/              pages: home, login, register, complete-profile, account
    api/auth/*/route.ts    login, register, google, logout, profile (BFF to Django)
  components/
    ui/                    Button, Input, Card, Alert
    auth/                  forms, Google button, form fields
  lib/
    server/                Django client + session cookies (server only)
    validation.ts          Zod schemas (same rules as the API)
```
