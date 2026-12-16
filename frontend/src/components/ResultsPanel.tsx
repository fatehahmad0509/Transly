"use client";

import FrameList from "./FrameList";
import { Notice, Spinner } from "./ui";
import type { TranslationResult } from "@/lib/types";

const metaText = "width-condensed text-[13px] font-semibold uppercase tracking-[0.1em]";

export default function ResultsPanel({
  submitting,
  error,
  result,
}: {
  submitting: boolean;
  error: string | null;
  result: TranslationResult | null;
}) {
  if (submitting) {
    return (
      <div role="status">
        <p className="flex items-center gap-2.5 border-b border-line-strong pb-3 text-[15px] text-ink-2">
          <Spinner />
          Reading the text in your photo…
        </p>
        {[0, 1, 2].map((i) => (
          <div
            key={i}
            className="grid grid-cols-[3.25rem_minmax(0,1fr)] gap-x-4 border-b border-line py-5 sm:grid-cols-[4rem_minmax(0,1fr)_minmax(0,1.3fr)] sm:gap-x-6"
            aria-hidden="true"
          >
            <span className="width-condensed num text-center text-[30px] font-bold leading-none text-line">
              {String(i + 1).padStart(2, "0")}
            </span>
            <span className="mt-2 block h-3 w-3/4 animate-pulse bg-line" />
            <span className="col-start-2 mt-3 block h-5 w-11/12 animate-pulse bg-line sm:col-start-3 sm:mt-2" />
          </div>
        ))}
      </div>
    );
  }

  if (error) return <Notice>{error}</Notice>;

  if (result) {
    const count = result.translations.length;
    const detected = result.detected_languages.join(", ") || "Unknown";
    return (
      <div>
        <div className="flex flex-wrap items-baseline justify-between gap-x-6 gap-y-1 pb-3">
          <p className="text-[15px] text-ink-2">
            <span className="num font-semibold text-ink">{count}</span> {count === 1 ? "frame" : "frames"} found ·
            detected <span className={`${metaText} text-ink`}>{detected}</span>
          </p>
          <p className="text-[15px] text-ink-2">
            into <span className={`${metaText} text-ink`}>{result.target_language}</span>
          </p>
        </div>
        <FrameList items={result.translations} targetLanguage={result.target_language} develop />
      </div>
    );
  }

  return (
    <div className="border-t border-line-strong pt-6">
      <p className="text-[22px] font-semibold leading-tight">No frames yet</p>
      <p className="mt-2 max-w-[46ch] text-[16px] leading-relaxed text-ink-2">
        Add a photo with text in it: a menu, a street sign, a screenshot. Every piece of text comes back as a
        numbered frame, with its original language next to the translation.
      </p>
    </div>
  );
}
