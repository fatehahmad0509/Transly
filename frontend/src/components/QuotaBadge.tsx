import type { UserProfile } from "@/lib/types";

export default function QuotaBadge({ user }: { user: UserProfile }) {
  const dailyLimit = user.daily_limit;
  const usedToday = user.translations_used_today;
  const remainingToday = user.translations_remaining_today;

  if (dailyLimit === null) {
    return (
      <span className="inline-flex items-center gap-1.5 rounded-full border border-line bg-paper-raised px-3 py-1 font-mono text-xs text-ink-muted">
        <span className="h-1.5 w-1.5 animate-beacon rounded-full bg-success" />
        unlimited
      </span>
    );
  }

  const remaining = remainingToday ?? 0;
  const isLow = remaining === 0;
  const isTight = !isLow && remaining <= Math.max(1, Math.floor(dailyLimit / 3));

  const dotColor = isLow ? "bg-error" : isTight ? "bg-[#E0A72E]" : "bg-success";
  return (
    <span
      title={`${usedToday}/${dailyLimit} translations used today`}
      className="inline-flex items-center gap-1.5 rounded-full border border-line bg-paper-raised px-3 py-1 font-mono text-xs text-ink"
    >
      <span className={`h-1.5 w-1.5 rounded-full ${dotColor} ${!isLow ? "animate-beacon" : ""}`} />
      {remaining}/{dailyLimit} left
    </span>
  );
}
