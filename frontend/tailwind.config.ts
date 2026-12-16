import type { Config } from "tailwindcss";

// Contact-sheet palette: fibre paper, film-rebate black, edge-print orange
// (only ever on black) and china-marker red, which is reserved ink: the
// active mark, the single primary action and the active tab.
const config: Config = {
  content: ["./src/**/*.{js,ts,jsx,tsx,mdx}"],
  theme: {
    extend: {
      colors: {
        paper: "#F3F3F0",
        "paper-bright": "#FBFBF9",
        rebate: "#17171A",
        "rebate-raised": "#26262A",
        "rebate-line": "#3A3A3F",
        ink: "#17171A",
        "ink-2": "#45453F",
        "ink-3": "#66665F",
        "on-rebate": "#F3F3F0",
        "on-rebate-muted": "#A8A8A2",
        line: "#D4D4CE",
        "line-strong": "#17171A",
        edge: "#E58A2E",
        marker: "#D3262E",
        "marker-deep": "#B01E25",
        safelight: "#8A3D0A",
        "safelight-soft": "#F6E7D6",
      },
      fontFamily: {
        sans: [
          "var(--font-archivo)",
          "system-ui",
          "Segoe UI",
          "Noto Sans",
          "sans-serif",
        ],
      },
      keyframes: {
        develop: {
          "0%": { opacity: "0.25", filter: "blur(3px)" },
          "100%": { opacity: "1", filter: "blur(0)" },
        },
        draw: {
          "0%": { strokeDashoffset: "1" },
          "100%": { strokeDashoffset: "0" },
        },
        spin: { to: { transform: "rotate(360deg)" } },
      },
      animation: {
        develop: "develop 700ms cubic-bezier(0.16, 1, 0.3, 1) both",
        draw: "draw 420ms cubic-bezier(0.22, 1, 0.36, 1) both",
      },
    },
  },
  plugins: [],
};

export default config;
