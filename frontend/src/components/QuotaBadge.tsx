import type { UserProfile } from "@/lib/types";

// Today's quota as a roll's exposure counter: one tick per frame, spent
// frames go dark. Plans with large limits show the count alone.
const MAX_TICKS = 30;

export default function QuotaBadge({ user }: { user: UserProfile }) {
  const dailyLimit = user.daily_limit;

  if (dailyLimit === null) {
    return (
      <span className="width-condensed text-[13px] font-semibold uppercase tracking-[0.12em] text-edge">
        Unlimited frames
      </span>
    );
  }

  const remaining = Math.max(0, user.translations_remaining_today ?? 0);
  const showTicks = dailyLimit <= MAX_TICKS;

  return (
    <span
      className="flex items-center gap-3"
      title={`${user.translations_used_today} of ${dailyLimit} translations used today`}
    >
      <span className="width-condensed num text-[13px] font-semibold uppercase tracking-[0.12em] text-edge">
        {remaining} / {dailyLimit}
        <span className="hidden sm:inline"> frames left today</span>
        <span className="sm:hidden"> left</span>
      </span>
      {showTicks && (
        <span className="hidden items-center gap-[3px] md:flex" aria-hidden="true">
          {Array.from({ length: dailyLimit }, (_, i) => (
            <i key={i} className={`block h-3.5 w-1 ${i < remaining ? "bg-edge" : "bg-rebate-line"}`} />
          ))}
        </span>
      )}
    </span>
  );
}
