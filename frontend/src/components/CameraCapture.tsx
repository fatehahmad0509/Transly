"use client";

import { useEffect, useRef, useState } from "react";
import { CameraIcon, Notice } from "./ui";

export default function CameraCapture({
  onCapture,
  onClose,
}: {
  onCapture: (file: File) => void;
  onClose: () => void;
}) {
  const videoRef = useRef<HTMLVideoElement>(null);
  const streamRef = useRef<MediaStream | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [ready, setReady] = useState(false);

  useEffect(() => {
    let cancelled = false;

    async function startCamera() {
      try {
        const stream = await navigator.mediaDevices.getUserMedia({
          video: { facingMode: "environment" },
          audio: false,
        });

        if (cancelled) {
          stream.getTracks().forEach((track) => track.stop());
          return;
        }

        streamRef.current = stream;
        if (videoRef.current) {
          videoRef.current.srcObject = stream;
        }
        setReady(true);
      } catch {
        if (!cancelled) {
          setError(
            "Could not access the camera. Make sure you've granted camera permission in your browser settings."
          );
        }
      }
    }

    startCamera();

    return () => {
      cancelled = true;
      streamRef.current?.getTracks().forEach((track) => track.stop());
      streamRef.current = null;
    };
  }, []);

  function handleClose() {
    streamRef.current?.getTracks().forEach((track) => track.stop());
    streamRef.current = null;
    onClose();
  }

  function handleCapture() {
    const video = videoRef.current;
    if (!video || !video.videoWidth || !video.videoHeight) return;

    const canvas = document.createElement("canvas");
    // The API rejects images larger than 4000px per side, so cap the capture.
    const scale = Math.min(1, 4000 / Math.max(video.videoWidth, video.videoHeight));
    canvas.width = Math.round(video.videoWidth * scale);
    canvas.height = Math.round(video.videoHeight * scale);

    const ctx = canvas.getContext("2d");
    if (!ctx) return;
    ctx.drawImage(video, 0, 0, canvas.width, canvas.height);

    canvas.toBlob(
      (blob) => {
        if (!blob) {
          setError("Could not create the photo. Please try again.");
          return;
        }
        const file = new File([blob], `camera-${Date.now()}.jpg`, { type: "image/jpeg" });
        streamRef.current?.getTracks().forEach((track) => track.stop());
        streamRef.current = null;
        onCapture(file);
      },
      "image/jpeg",
      0.92
    );
  }

  return (
    <div
      className="fixed inset-0 z-50 flex items-end justify-center bg-rebate/70 sm:items-center sm:p-6"
      role="dialog"
      aria-modal="true"
      aria-label="Take a photo"
      onKeyDown={(e) => e.key === "Escape" && handleClose()}
    >
      <div className="on-rebate w-full max-w-xl bg-rebate text-on-rebate">
        <div className="flex items-center justify-between px-4 py-3 sm:px-5">
          <h2 className="width-condensed text-[15px] font-semibold uppercase tracking-[0.14em] text-edge">
            Take a photo
          </h2>
          <button onClick={handleClose} className="text-[15px] text-on-rebate-muted hover:text-on-rebate">
            Close
          </button>
        </div>

        <div className="bg-black">
          {error ? (
            <div className="flex min-h-[280px] items-center justify-center p-6">
              <Notice>{error}</Notice>
            </div>
          ) : (
            <video ref={videoRef} autoPlay playsInline muted className="max-h-[64vh] w-full object-contain" />
          )}
        </div>

        <div className="flex items-center justify-end gap-3 px-4 py-4 sm:px-5">
          <button
            onClick={handleClose}
            className="h-12 px-4 text-[15px] text-on-rebate-muted hover:text-on-rebate"
          >
            Cancel
          </button>
          <button
            onClick={handleCapture}
            disabled={!ready || !!error}
            autoFocus
            className="inline-flex h-12 items-center gap-2 bg-marker px-6 text-[16px] font-bold text-white transition-colors hover:bg-marker-deep disabled:cursor-not-allowed disabled:opacity-50"
          >
            <CameraIcon className="h-[18px] w-[18px]" />
            Capture
          </button>
        </div>
      </div>
    </div>
  );
}
