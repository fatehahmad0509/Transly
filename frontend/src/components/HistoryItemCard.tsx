"use client";

import { useId, useState } from "react";
import type { TranslationHistoryItem } from "@/lib/types";
import FrameList from "./FrameList";
import { ArrowIcon, ChevronIcon } from "./ui";

function formatDate(iso: string): { day: string; time: string } {
  const d = new Date(iso);
  return {
    day: d.toLocaleDateString("en-US", { day: "2-digit", month: "short" }),
    time: d.toLocaleTimeString("en-US", { hour: "2-digit", minute: "2-digit" }),
  };
}

const metaText = "width-condensed text-[13px] font-semibold uppercase tracking-[0.1em]";

/** One past photo, filed like a roll: date, languages, first line; expands to its frames. */
export default function HistoryItemCard({ item }: { item: TranslationHistoryItem }) {
  const [expanded, setExpanded] = useState(false);
  const panelId = useId();
  const translations = item.response_json.translations;
  const first = translations[0];
  const { day, time } = formatDate(item.created_at);
  const count = translations.length;

  return (
    <li className="border-b border-line">
      <button
        onClick={() => setExpanded((v) => !v)}
        aria-expanded={expanded}
        aria-controls={panelId}
        className="grid w-full grid-cols-[4.5rem_minmax(0,1fr)_auto] items-baseline gap-x-4 py-5 text-left transition-colors hover:bg-paper-bright sm:grid-cols-[6rem_minmax(0,1fr)_auto] sm:gap-x-6 sm:px-3"
      >
        <span className="width-condensed num leading-tight">
          <span className="block text-[20px] font-bold uppercase">{day}</span>
          <span className="block text-[13px] text-ink-3">{time}</span>
        </span>

        <span className="min-w-0">
          {first && (
            <span dir="auto" className="block truncate text-[18px] font-medium text-ink">
              {first.translated}
            </span>
          )}
          <span className={`mt-1.5 flex flex-wrap items-center gap-x-2 ${metaText} text-ink-3`}>
            {item.detected_languages.join(", ") || "Unknown"}
            <ArrowIcon className="h-3.5 w-3.5" />
            <span className="text-ink-2">{item.target_language}</span>
          </span>
        </span>

        <span className="flex items-center gap-2 self-center text-[14px] text-ink-3">
          <span className="num hidden sm:inline">
            {count} {count === 1 ? "frame" : "frames"}
          </span>
          <ChevronIcon className={`h-5 w-5 text-ink transition-transform duration-300 ${expanded ? "rotate-180" : ""}`} />
        </span>
      </button>

      {expanded && (
        <div id={panelId} className="pb-6 sm:pl-[7.5rem]">
          <FrameList items={translations} targetLanguage={item.target_language} develop />
        </div>
      )}
    </li>
  );
}
