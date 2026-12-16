import type { Config } from "tailwindcss";

// Contact-sheet palette, darkroom edition: charcoal ground, film-rebate black, edge-print orange
// (only ever on black) and china-marker red, which is reserved ink: the
// active mark, the single primary action and the active tab.
const config: Config = {
  content: ["./src/**/*.{js,ts,jsx,tsx,mdx}"],
  theme: {
    extend: {
      colors: {
        // Darkroom: charcoal ground, deeper film-rebate black for the shell.
        paper: "#18181B",
        "paper-bright": "#212125",
        rebate: "#0B0B0C",
        "rebate-raised": "#1F1F23",
        "rebate-line": "#303036",
        ink: "#ECECE7",
        "ink-2": "#BEBEB7",
        "ink-3": "#8F8F88",
        "on-rebate": "#ECECE7",
        "on-rebate-muted": "#A3A39D",
        line: "#2D2D32",
        "line-strong": "#CFCFC9",
        edge: "#E58A2E",
        marker: "#D3262E",
        "marker-deep": "#B51D25",
        safelight: "#F0B07A",
        "safelight-soft": "#2A1C12",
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
