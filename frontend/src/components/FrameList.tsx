"use client";

import { useState } from "react";
import { TARGET_LANGUAGES, type TranslationItem } from "@/lib/types";
import { MarkerLoop } from "./ui";

/** Short code for a language name the API returns ("Portuguese" → "PT"); unknown names pass through. */
function languageCode(name: string) {
  const match = TARGET_LANGUAGES.find((l) => l.value.toLowerCase() === name.trim().toLowerCase());
  return match ? match.code.toUpperCase() : name;
}

function frameNumber(i: number) {
  return String(i + 1).padStart(2, "0");
}

/**
 * Detected text segments as numbered frames on a contact sheet. Each row
 * keeps the same baseline grid: numeral, original (with its language),
 * translation. The frame being read is circled in marker red; while one
 * is pointed at or focused, the others recede.
 */
export default function FrameList({
  items,
  targetLanguage,
  develop = false,
}: {
  items: TranslationItem[];
  targetLanguage: string;
  develop?: boolean;
}) {
  const [marked, setMarked] = useState(0);
  const [active, setActive] = useState<number | null>(null);
  const current = active ?? marked;

  function mark(i: number) {
    setMarked(i);
    setActive(i);
  }

  return (
    <ol
      className="border-t border-line-strong"
      onMouseLeave={() => setActive(null)}
      aria-label={`Translated into ${targetLanguage}`}
    >
      {items.map((item, i) => {
        const isCurrent = current === i;
        const recede = active !== null && !isCurrent;
        return (
          <li
            key={i}
            tabIndex={0}
            onMouseEnter={() => mark(i)}
            onFocus={() => mark(i)}
            onBlur={() => setActive(null)}
            onClick={() => mark(i)}
            style={develop ? { animationDelay: `${i * 80}ms` } : undefined}
            className={`grid cursor-default grid-cols-[3.25rem_minmax(0,1fr)] items-baseline gap-x-4 gap-y-1.5 border-b border-line py-5 outline-offset-[-2px] transition-opacity duration-300 sm:grid-cols-[4rem_minmax(0,1fr)_minmax(0,1.3fr)] sm:gap-x-6 ${
              develop ? "animate-develop" : ""
            } ${recede ? "opacity-50" : "opacity-100"}`}
          >
            <span className="relative row-span-2 text-center sm:row-span-1">
              <span className="width-condensed num relative z-10 text-[28px] font-bold leading-none tracking-tight sm:text-[32px]">
                {frameNumber(i)}
              </span>
              {isCurrent && (
                <MarkerLoop key={`${i}-${marked}`} className="-left-3 -top-[20px] h-[60px] w-[76px] sm:-left-2.5 sm:-top-[18px]" />
              )}
            </span>

            {/* Language code inline before the original; the original is its own
                bidi isolate so RTL text stays next to its label. */}
            <p className="flex min-w-0 items-baseline gap-2 text-[15px] leading-relaxed text-ink-2">
              <span
                title={item.source_language || "Unknown"}
                className="width-condensed shrink-0 text-[12px] font-semibold uppercase tracking-[0.1em] text-ink-3"
              >
                <span aria-hidden="true">{languageCode(item.source_language || "Unknown")}</span>
                <span className="sr-only">{item.source_language || "Unknown"}</span>
              </span>
              <bdi className="min-w-0 flex-1 whitespace-pre-wrap break-words text-left">{item.original}</bdi>
            </p>

            <p
              dir="auto"
              className="col-start-2 min-w-0 whitespace-pre-wrap break-words text-[21px] font-medium leading-snug text-ink sm:col-start-3 sm:text-[24px]"
            >
              {item.translated}
            </p>
          </li>
        );
      })}
    </ol>
  );
}
