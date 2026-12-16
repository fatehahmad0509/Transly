import { Wordmark } from "./Navbar";
import { MarkerLoop } from "./ui";

const EXAMPLE = [
  { lang: "Portuguese", original: "Não aceitamos cartões", translated: "We don’t accept cards" },
  { lang: "Japanese", original: "出口", translated: "Exit" },
  { lang: "German", original: "Bitte nicht füttern", translated: "Please don’t feed the animals" },
];

const edgeText = "width-condensed text-[11px] font-semibold uppercase tracking-[0.16em] text-edge";

/** Sign-in pages: the film-rebate panel shows what a proofed photo looks like. */
export default function AuthShell({ children }: { children: React.ReactNode }) {
  return (
    <div className="grid min-h-screen grid-rows-[auto_1fr] lg:grid-cols-[minmax(0,1fr)_minmax(0,1fr)] lg:grid-rows-1">
      <aside className="on-rebate flex flex-col bg-rebate px-5 py-5 text-on-rebate sm:px-10 lg:py-10">
        <Wordmark />
        {/* Compact example for phones: one proofed frame. */}
        <div className="mt-6 lg:hidden">
          <div className={`flex justify-between border-b border-rebate-line pb-2 ${edgeText}`}>
            <span>Example</span>
            <span>→ English</span>
          </div>
          <div className="grid grid-cols-[3.25rem_minmax(0,1fr)] items-baseline gap-x-4 py-4">
            <span className="relative text-center">
              <span className="width-condensed num relative z-10 text-[26px] font-bold leading-none">01</span>
              <MarkerLoop drawing={false} className="-left-3 -top-[19px] h-[56px] w-[72px]" />
            </span>
            <span>
              <span className="block text-[14px] text-on-rebate-muted">
                <span className={`mr-2 ${edgeText}`}>{EXAMPLE[0].lang}</span>
                {EXAMPLE[0].original}
              </span>
              <span className="mt-1 block text-[19px] font-medium leading-snug">{EXAMPLE[0].translated}</span>
            </span>
          </div>
        </div>
        <div className="hidden flex-1 flex-col justify-center lg:flex">
          <p className="max-w-[18ch] text-[44px] font-bold leading-[1.05] tracking-[-0.02em]">
            Every line of text in a photo, translated.
          </p>
          <div className="mt-12 max-w-[520px]">
            <div className={`flex justify-between border-b border-rebate-line pb-2 ${edgeText}`}>
              <span>Example</span>
              <span>→ English</span>
            </div>
            <ol>
              {EXAMPLE.map((f, i) => (
                <li
                  key={f.original}
                  className="grid grid-cols-[3.5rem_minmax(0,1fr)] gap-x-5 border-b border-rebate-line py-4"
                >
                  <span className="relative text-center">
                    <span className="width-condensed num relative z-10 text-[28px] font-bold leading-none">
                      {String(i + 1).padStart(2, "0")}
                    </span>
                    {i === 0 && <MarkerLoop drawing={false} className="-left-2.5 -top-[15px] h-[58px] w-[74px]" />}
                  </span>
                  <span>
                    <span className="block text-[14px] text-on-rebate-muted">
                      <span className={`mr-2 ${edgeText}`}>{f.lang}</span>
                      {f.original}
                    </span>
                    <span className="mt-1 block text-[20px] font-medium leading-snug">{f.translated}</span>
                  </span>
                </li>
              ))}
            </ol>
          </div>
        </div>
      </aside>

      <main className="flex items-start justify-center px-5 py-12 sm:items-center sm:px-10">
        <div className="w-full max-w-[400px]">{children}</div>
      </main>
    </div>
  );
}

export const fieldClass =
  "h-12 w-full border-[1.5px] border-line-strong bg-paper-bright px-3.5 text-[16px] text-ink outline-none focus-visible:outline-2 focus-visible:outline-offset-2";
export const labelClass = "mb-1.5 block text-[14px] text-ink-2";
export const primaryButtonClass =
  "inline-flex h-12 w-full items-center justify-center gap-2 bg-marker text-[16px] font-bold text-white transition-colors hover:bg-marker-deep disabled:cursor-not-allowed disabled:opacity-60";
