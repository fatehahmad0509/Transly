import type { TranslationItem } from "@/lib/types";
import LanguagePill from "./LanguagePill";

export default function TranslationTicket({
  item,
  targetLanguage,
}: {
  item: TranslationItem;
  targetLanguage: string;
}) {
  return (
    <div className="ticket grid animate-rise grid-cols-1 md:grid-cols-2">
      <div className="p-5">
        <LanguagePill tone="source">{item.source_language}</LanguagePill>
        <p className="mt-3 whitespace-pre-wrap text-sm leading-relaxed text-ink-muted">
          {item.original}
        </p>
      </div>
      <div className="ticket-seam p-5">
        <span className="scan-light" aria-hidden="true" />
        <LanguagePill tone="target">{targetLanguage}</LanguagePill>
        <p className="mt-3 whitespace-pre-wrap text-sm leading-relaxed text-ink">
          {item.translated}
        </p>
      </div>
    </div>
  );
}
