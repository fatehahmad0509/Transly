"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import AuthGuard from "@/components/AuthGuard";
import Navbar from "@/components/Navbar";
import HistoryItemCard from "@/components/HistoryItemCard";
import { ArrowIcon, Notice, Spinner } from "@/components/ui";
import { useAuth } from "@/lib/auth-context";
import * as api from "@/lib/api";
import { friendlyError } from "@/lib/friendly-error";
import type { PaginatedTranslationHistory } from "@/lib/types";

const PAGE_SIZE = 10;

function HistoryPageContent() {
  const { withAuth } = useAuth();
  const [page, setPage] = useState(1);
  const [data, setData] = useState<PaginatedTranslationHistory | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [clearing, setClearing] = useState(false);

  async function load(targetPage: number) {
    setLoading(true);
    setError(null);
    try {
      const history = await withAuth((token) => api.getHistory(token, targetPage, PAGE_SIZE));
      setData(history);
    } catch (err) {
      setError(friendlyError(err));
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    load(page);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [page]);

  async function handleClearAll() {
    if (!confirm("Are you sure you want to delete your entire translation history? This cannot be undone.")) return;
    setClearing(true);
    try {
      await withAuth((token) => api.deleteHistory(token));
      setPage(1);
      await load(1);
    } catch (err) {
      setError(friendlyError(err));
    } finally {
      setClearing(false);
    }
  }

  const total = data?.pagination.total_items ?? 0;

  return (
    <main className="mx-auto max-w-6xl px-4 pb-16 pt-8 sm:px-8 sm:pt-12">
      <div className="flex flex-wrap items-end justify-between gap-4 border-b border-line-strong pb-4">
        <div>
          <h1 className="text-[32px] font-bold leading-none tracking-[-0.01em] sm:text-[40px]">History</h1>
          <p className="mt-2 text-[15px] text-ink-2">
            {data && total > 0 ? (
              <>
                <span className="num">{total}</span> {total === 1 ? "photo" : "photos"} translated
              </>
            ) : (
              "Photos you’ve translated before."
            )}
          </p>
        </div>
        {data && data.items.length > 0 && (
          <button
            onClick={handleClearAll}
            disabled={clearing}
            className="inline-flex h-10 items-center gap-2 border-[1.5px] border-line-strong px-3.5 text-[14px] font-medium transition-colors hover:bg-ink hover:text-paper disabled:opacity-50"
          >
            {clearing && <Spinner className="h-3.5 w-3.5" />}
            {clearing ? "Deleting…" : "Delete all"}
          </button>
        )}
      </div>

      {error && <Notice className="mt-6">{error}</Notice>}

      {loading && (
        <p className="mt-8 flex items-center gap-2.5 text-[15px] text-ink-3" role="status">
          <Spinner />
          Loading…
        </p>
      )}

      {!loading && data && data.items.length === 0 && (
        <div className="py-14">
          <p className="text-[22px] font-semibold leading-tight">Nothing here yet</p>
          <p className="mt-2 max-w-[46ch] text-[16px] leading-relaxed text-ink-2">
            Every photo you translate is filed here with all of its frames.{" "}
            <Link href="/translate" className="font-medium text-ink underline">
              Translate your first photo
            </Link>
          </p>
        </div>
      )}

      {!loading && data && data.items.length > 0 && (
        <>
          <ul>
            {data.items.map((item) => (
              <HistoryItemCard key={item.id} item={item} />
            ))}
          </ul>

          {data.pagination.total_pages > 1 && (
            <nav className="mt-8 flex items-center justify-between gap-4" aria-label="Pagination">
              <button
                onClick={() => setPage((p) => Math.max(1, p - 1))}
                disabled={page <= 1}
                className="inline-flex h-10 items-center gap-2 px-1 text-[15px] font-medium hover:underline disabled:pointer-events-none disabled:opacity-30"
              >
                <ArrowIcon direction="left" className="h-4 w-4" />
                Newer
              </button>
              <span className="width-condensed num text-[14px] font-semibold uppercase tracking-[0.1em] text-ink-2">
                Page {data.pagination.page} of {data.pagination.total_pages}
              </span>
              <button
                onClick={() => setPage((p) => Math.min(data.pagination.total_pages, p + 1))}
                disabled={page >= data.pagination.total_pages}
                className="inline-flex h-10 items-center gap-2 px-1 text-[15px] font-medium hover:underline disabled:pointer-events-none disabled:opacity-30"
              >
                Older
                <ArrowIcon className="h-4 w-4" />
              </button>
            </nav>
          )}
        </>
      )}
    </main>
  );
}

export default function HistoryPage() {
  return (
    <AuthGuard>
      <Navbar />
      <HistoryPageContent />
    </AuthGuard>
  );
}
