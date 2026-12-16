---
version: 1
slug: "frontend-src-app-translate-page-tsx"
primary_target: "frontend/src/app/translate/page.tsx"
related_targets: ["frontend/src/app/history/page.tsx","frontend/src/app/login/page.tsx","frontend/src/app/register/page.tsx"]
---

# Transly app surfaces: translate, history, auth

Mode: Operate. A light ground, chosen from the scene: a phone held at a café table or a street corner in daylight, or a laptop at a desk with a screenshot. Built code-first.

Scope: replaces the night-tower / boarding-pass look (dark navy, blurred amber/teal glow, dot grid, glow shadows, Fraunces + Inter) on every route. Product behaviour, copy and API usage stay as they are.

## Direction contract

THESIS: Each photo is proofed like a darkroom contact sheet. Detected text comes back as numbered frames, and the one being read gets circled in china-marker red. Rejected: the translator category's two-pane, blue-accent layout, and the dark glowing "AI tool" shell.

OWN-WORLD: Neutral fibre-paper ground (#F3F3F0), never cream. A film-rebate black band (#17171A) carries the shell. Edge-print orange (#E58A2E) appears only on black, for counters and frame metadata. China-marker red (#D3262E) is reserved ink: the active mark, the single primary action, the active tab, and nothing else. Errors use a darkroom-safelight amber-brown so red stays reserved. One face, Archivo, with its width axis: condensed and heavy for frame numerals and edge print, normal width for reading. Square corners and ruled 1px dividers; no cards, glows or blur.

STORY: The visitor drops in or snaps a photo, picks a language, presses the one red button, and reads numbered frames: each original with its language beside a large translation. They can tell how many frames are left today.

FIRST VIEWPORT: Black band at the top: wordmark, Translate/History tabs, an exposure counter ("14 / 20 frames left today" with tick marks), Log out. Below it on desktop, two columns. The left (~520px) is the photo in a black proof frame with edge print (target code, file name, size), then "Translate into" select, Take photo, and the red Translate button. The right is a header rule "5 frames · detected PT → EN", then frame rows: condensed numeral, small original plus language code, large translation. On mobile the columns stack and the photo comes first.

FORM: Contact sheet, position 6 of 7 on the grounded list; seed:a36a3528f2783c0c. Signature move: a hand-drawn china-marker loop draws itself around the numeral of the focused or tapped frame, while the other frames recede. When results land, the frames develop in (blur and fade to sharp) and frame 01 is marked. Raises: shared baseline grid for every pair (botanical); quota as an exposure counter (j-card); the focused frame burns brightest while the others recede (transit); marker red as reserved ink (orienteering).

FINISH: unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance
