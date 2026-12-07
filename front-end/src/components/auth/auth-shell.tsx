import type { ReactNode } from "react";

import { Card } from "@/components/ui/card";
import { cn } from "@/lib/utils";

export function AuthShell({
  title,
  subtitle,
  children,
  wide,
}: {
  title: string;
  subtitle: string;
  children: ReactNode;
  wide?: boolean;
}) {
  return (
    <div className="flex flex-1 items-start justify-center bg-surface px-4 py-10 sm:py-16">
      <Card className={cn("w-full p-6 sm:p-8", wide ? "max-w-2xl" : "max-w-md")}>
        <div className="mb-6 flex flex-col gap-1.5">
          <h1 className="font-display text-2xl font-bold">{title}</h1>
          <p className="text-sm text-muted-foreground">{subtitle}</p>
        </div>
        {children}
      </Card>
    </div>
  );
}
