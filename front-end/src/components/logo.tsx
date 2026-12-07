import { cn } from "@/lib/utils";

/** ReBoot wordmark: the first "o" is a power symbol (logo concept 1). */
export function Logo({ className }: { className?: string }) {
  return (
    <span
      dir="ltr"
      className={cn(
        "inline-flex items-baseline font-display text-2xl leading-none font-bold tracking-tight",
        className,
      )}
      aria-label="ReBoot"
      role="img"
    >
      <span aria-hidden="true">ReB</span>
      <svg
        aria-hidden="true"
        viewBox="0 0 24 24"
        className="mx-px h-[0.62em] w-[0.62em] text-brand"
        fill="none"
        stroke="currentColor"
        strokeWidth="4.2"
        strokeLinecap="round"
      >
        <path d="M18.36 6.64a9 9 0 1 1-12.73 0" />
        <line x1="12" y1="2" x2="12" y2="12" />
      </svg>
      <span aria-hidden="true">ot</span>
    </span>
  );
}
