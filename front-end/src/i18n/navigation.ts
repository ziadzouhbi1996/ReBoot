import { createNavigation } from "next-intl/navigation";

import { routing } from "./routing";

// Locale-aware versions of Next.js navigation helpers: /login → /en/login or /ar/login
export const { Link, redirect, usePathname, useRouter, getPathname } = createNavigation(routing);
