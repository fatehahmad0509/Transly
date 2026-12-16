// Small shared pieces of the contact-sheet system: icons (one 1.75px
// stroke family), the loading indicator, and the safelight notice used
// for errors and warnings so marker red stays reserved.

type IconProps = { className?: string };

function Svg({ className, children }: IconProps & { children: React.ReactNode }) {
  return (
    <svg
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.75"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
      className={className ?? "h-5 w-5"}
    >
      {children}
    </svg>
  );
}

export function CameraIcon(props: IconProps) {
  return (
    <Svg {...props}>
      <path d="M4 8h3l1.6-2.4h6.8L17 8h3v11H4z" />
      <circle cx="12" cy="13.2" r="3.4" />
    </Svg>
  );
}

export function UploadIcon(props: IconProps) {
  return (
    <Svg {...props}>
      <path d="M12 15V4M7.5 8.5 12 4l4.5 4.5" />
      <path d="M4 14v6h16v-6" />
    </Svg>
  );
}

export function ArrowIcon(props: IconProps & { direction?: "left" | "right" }) {
  return (
    <Svg {...props}>
      {props.direction === "left" ? <path d="M19 12H5m5-5-5 5 5 5" /> : <path d="M5 12h14m-5-5 5 5-5 5" />}
    </Svg>
  );
}

export function ChevronIcon(props: IconProps) {
  return (
    <Svg {...props}>
      <path d="m6 9 6 6 6-6" />
    </Svg>
  );
}

export function AlertIcon(props: IconProps) {
  return (
    <Svg {...props}>
      <path d="M12 3.5 21.5 20h-19z" />
      <path d="M12 10v4.5M12 17.4v.1" />
    </Svg>
  );
}

export function Spinner({ className = "h-4 w-4" }: { className?: string }) {
  return (
    <svg viewBox="0 0 24 24" aria-hidden="true" className={`animate-[spin_0.9s_linear_infinite] ${className}`}>
      <circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" strokeOpacity="0.25" strokeWidth="2.5" />
      <path d="M21 12a9 9 0 0 0-9-9" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" />
    </svg>
  );
}

export function LoadingScreen() {
  return (
    <main className="flex min-h-screen items-center justify-center">
      <p className="flex items-center gap-2.5 text-sm text-ink-3" role="status">
        <Spinner />
        Loading…
      </p>
    </main>
  );
}

export function Notice({ children, className = "" }: { children: React.ReactNode; className?: string }) {
  return (
    <div
      role="alert"
      className={`flex items-start gap-3 border border-safelight/30 bg-safelight-soft px-4 py-3 text-[15px] leading-snug text-safelight ${className}`}
    >
      <AlertIcon className="mt-px h-[18px] w-[18px] shrink-0" />
      <p>{children}</p>
    </div>
  );
}

/** The hand-drawn china-marker ring. Re-keyed by the caller to redraw. */
export function MarkerLoop({ drawing = true, className = "" }: { drawing?: boolean; className?: string }) {
  return (
    <svg
      viewBox="0 0 80 56"
      aria-hidden="true"
      className={`marker-loop pointer-events-none absolute ${drawing ? "is-drawing" : ""} ${className}`}
    >
      {/* Two passes of the same gesture: a heavy wax body and a thin, offset
          drag-mark, so the ring reads as grease pencil rather than a vector. */}
      <path
        pathLength={1}
        d="M10 31C7 15 29 5 52 8c19 2.6 24 17 17 28-7.5 11.6-34 15-50 9C7 41 4 30 12 20"
        fill="none"
        stroke="#D3262E"
        strokeWidth="3.4"
        strokeLinecap="round"
      />
      <path
        pathLength={1}
        d="M12 29C10 16 31 7.5 53 10.5c17 2.4 21.5 15.5 15 25.5-7 10.5-32 13.5-47 8C9.5 40 7 31 15 22.5 19 18 24 15.5 29 13.6"
        fill="none"
        stroke="#D3262E"
        strokeOpacity="0.55"
        strokeWidth="1.4"
        strokeLinecap="round"
      />
    </svg>
  );
}
