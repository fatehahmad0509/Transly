"use client";

import { useEffect, useRef, useState } from "react";
import { TARGET_LANGUAGES } from "@/lib/types";
import CameraCapture from "./CameraCapture";
import { CameraIcon, Spinner, UploadIcon } from "./ui";

function formatSize(bytes: number) {
  if (bytes < 1024 * 1024) return `${Math.max(1, Math.round(bytes / 1024))} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

const edgeText = "width-condensed num text-[11px] font-semibold uppercase tracking-[0.16em] text-edge";

export default function UploadCard({
  submitting,
  onSubmit,
}: {
  submitting: boolean;
  onSubmit: (file: File, targetLanguage: string) => void;
}) {
  const [file, setFile] = useState<File | null>(null);
  const [preview, setPreview] = useState<string | null>(null);
  const [targetLanguage, setTargetLanguage] = useState<string>(TARGET_LANGUAGES[0].value);
  const [dragOver, setDragOver] = useState(false);
  const [cameraOpen, setCameraOpen] = useState(false);
  const inputRef = useRef<HTMLInputElement>(null);

  const targetCode = TARGET_LANGUAGES.find((l) => l.value === targetLanguage)?.code ?? "";

  // Release the previous object URL when the preview changes or on unmount.
  useEffect(() => {
    return () => {
      if (preview) URL.revokeObjectURL(preview);
    };
  }, [preview]);

  function pickFile(f: File) {
    setFile(f);
    setPreview(URL.createObjectURL(f));
  }

  function handleCapture(f: File) {
    pickFile(f);
    setCameraOpen(false);
  }

  function handleDrop(e: React.DragEvent) {
    e.preventDefault();
    setDragOver(false);
    const dropped = e.dataTransfer.files?.[0];
    if (dropped) pickFile(dropped);
  }

  return (
    <div>
      {/* The proof frame: film-rebate black around the photo, edge print above and below. */}
      <div className="bg-rebate px-3 pb-3 pt-2 sm:px-4 sm:pb-4">
        <div className={`flex justify-between pb-2 ${edgeText}`} aria-hidden="true">
          <span>Transly</span>
          <span>→ {targetCode}</span>
        </div>

        <div
          onDragOver={(e) => {
            e.preventDefault();
            setDragOver(true);
          }}
          onDragLeave={() => setDragOver(false)}
          onDrop={handleDrop}
          className={`relative transition-[outline-color] duration-200 ${
            dragOver ? "outline outline-2 -outline-offset-2 outline-edge" : ""
          }`}
        >
          <input
            ref={inputRef}
            id="photo-input"
            type="file"
            accept="image/jpeg,image/png,image/webp"
            className="sr-only"
            onChange={(e) => {
              const picked = e.target.files?.[0];
              if (picked) pickFile(picked);
              e.target.value = "";
            }}
          />
          {preview ? (
            <button
              type="button"
              onClick={() => inputRef.current?.click()}
              className="group relative block w-full bg-rebate-raised"
              aria-label="Choose a different photo"
            >
              {/* eslint-disable-next-line @next/next/no-img-element */}
              <img
                src={preview}
                alt="Selected photo"
                className={`mx-auto max-h-[min(56vh,440px)] w-full object-contain transition-[filter,opacity] duration-500 ${
                  submitting ? "opacity-60 blur-[1.5px]" : ""
                }`}
              />
              <span className="absolute bottom-3 right-3 bg-rebate/85 px-2.5 py-1 text-[13px] text-on-rebate opacity-0 transition-opacity group-hover:opacity-100 group-focus-visible:opacity-100">
                Change photo
              </span>
            </button>
          ) : (
            <button
              type="button"
              onClick={() => inputRef.current?.click()}
              className="flex aspect-[4/3] w-full flex-col items-center justify-center gap-3 bg-rebate-raised px-6 text-center text-on-rebate transition-colors hover:bg-[#2D2D32]"
            >
              <UploadIcon className="h-7 w-7 text-on-rebate-muted" />
              <span className="text-[19px] font-semibold">Drop a photo here</span>
              <span className="text-[15px] text-on-rebate-muted">or click to choose one · JPEG, PNG or WebP</span>
            </button>
          )}
        </div>

        <div className={`flex justify-between gap-4 pt-2.5 ${edgeText}`}>
          <span className="truncate">{file ? file.name : "No photo yet"}</span>
          {file && <span className="shrink-0">{formatSize(file.size)}</span>}
        </div>
      </div>

      {cameraOpen && <CameraCapture onCapture={handleCapture} onClose={() => setCameraOpen(false)} />}

      <div className="mt-5 grid grid-cols-[minmax(0,1fr)_auto] gap-3">
        <label className="col-span-2 block">
          <span className="mb-1.5 block text-[14px] text-ink-2">Translate into</span>
          <span className="relative block">
            <select
              value={targetLanguage}
              onChange={(e) => setTargetLanguage(e.target.value)}
              className="h-12 w-full appearance-none border-[1.5px] border-line-strong bg-paper-bright pl-3.5 pr-10 text-[16px] font-medium text-ink outline-none focus-visible:outline-2 focus-visible:outline-offset-2"
            >
              {TARGET_LANGUAGES.map((lang) => (
                <option key={lang.code} value={lang.value}>
                  {lang.label}
                </option>
              ))}
            </select>
            <svg
              viewBox="0 0 24 24"
              aria-hidden="true"
              className="pointer-events-none absolute right-3 top-1/2 h-4 w-4 -translate-y-1/2"
              fill="none"
              stroke="currentColor"
              strokeWidth="2"
              strokeLinecap="round"
              strokeLinejoin="round"
            >
              <path d="m6 9 6 6 6-6" />
            </svg>
          </span>
        </label>

        <button
          type="button"
          onClick={() => setCameraOpen(true)}
          className="inline-flex h-12 items-center justify-center gap-2 border-[1.5px] border-line-strong px-4 text-[15px] font-medium transition-colors hover:bg-ink hover:text-paper"
        >
          <CameraIcon className="h-[18px] w-[18px]" />
          Take a photo
        </button>

        <button
          type="button"
          disabled={!file || submitting}
          onClick={() => file && onSubmit(file, targetLanguage)}
          className="inline-flex h-12 items-center sm:w-[11.5rem] justify-center gap-2 bg-marker px-7 text-[16px] font-bold text-white transition-colors hover:bg-marker-deep disabled:cursor-not-allowed disabled:bg-[#C9C9C3] disabled:text-ink-3"
        >
          {submitting && <Spinner className="h-4 w-4" />}
          {submitting ? "Translating…" : "Translate"}
        </button>
      </div>
    </div>
  );
}
