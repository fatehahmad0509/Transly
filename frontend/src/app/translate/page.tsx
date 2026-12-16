"use client";

import { useState } from "react";
import AuthGuard from "@/components/AuthGuard";
import Navbar from "@/components/Navbar";
import UploadCard from "@/components/UploadCard";
import ResultsPanel from "@/components/ResultsPanel";
import { Notice } from "@/components/ui";
import { useAuth } from "@/lib/auth-context";
import * as api from "@/lib/api";
import { friendlyError, friendlyAIError } from "@/lib/friendly-error";
import type { TranslationResult } from "@/lib/types";

function TranslatePageContent() {
  const { user, withAuth, refreshProfile } = useAuth();
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<TranslationResult | null>(null);

  const quotaExhausted =
    user?.daily_limit !== null &&
    user?.daily_limit !== undefined &&
    (user.translations_remaining_today ?? 0) <= 0;

  async function handleSubmit(file: File, targetLanguage: string) {
    setSubmitting(true);
    setError(null);
    setResult(null);

    try {
      const translated = await withAuth((token) => api.translateImage(token, file, targetLanguage));

      if (translated.success) {
        setResult(translated);
      } else {
        // The request reached the backend successfully, but the translation
        // itself failed at the model level (e.g. no readable text in the image) -
        // show the reason.
        setError(friendlyAIError(translated.error));
      }
    } catch (err) {
      setError(friendlyError(err));
      setSubmitting(false);
      return;
    }

    setSubmitting(false);

    // Quota only changes server-side after a successful translation -
    // refetch so the navbar badge reflects the new remaining count.
    // Separate try/catch: even if refreshing the quota badge fails, the
    // translation itself already succeeded, so we shouldn't surface an error.
    try {
      await refreshProfile();
    } catch (err) {
      console.error("Failed to refresh quota info:", err);
    }
  }

  return (
    <main className="mx-auto max-w-6xl px-4 pb-16 pt-6 sm:px-8 sm:pt-10">
      <h1 className="sr-only">Translate a photo</h1>

      {quotaExhausted && (
        <Notice className="mb-6">You&apos;ve used up today&apos;s translation quota. You can try again tomorrow.</Notice>
      )}

      <div className="grid gap-10 lg:grid-cols-[minmax(0,460px)_minmax(0,1fr)] lg:gap-14">
        <section aria-label="Photo">
          <UploadCard submitting={submitting} onSubmit={handleSubmit} />
        </section>
        <section aria-label="Translation" aria-live="polite">
          <ResultsPanel submitting={submitting} error={error} result={result} />
        </section>
      </div>
    </main>
  );
}

export default function TranslatePage() {
  return (
    <AuthGuard>
      <Navbar />
      <TranslatePageContent />
    </AuthGuard>
  );
}
