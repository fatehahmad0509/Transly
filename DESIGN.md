---
name: Transly
description: Photo text translation, proofed like a darkroom contact sheet.
colors:
  paper: "#18181B"
  paper-bright: "#212125"
  rebate: "#0B0B0C"
  rebate-raised: "#1F1F23"
  rebate-line: "#303036"
  ink: "#ECECE7"
  ink-2: "#BEBEB7"
  ink-3: "#8F8F88"
  on-rebate: "#ECECE7"
  on-rebate-muted: "#A3A39D"
  line: "#2D2D32"
  line-strong: "#CFCFC9"
  edge: "#E58A2E"
  marker: "#D3262E"
  marker-deep: "#B51D25"
  safelight: "#F0B07A"
  safelight-soft: "#2A1C12"
typography:
  display:
    fontFamily: "Archivo, system-ui, Segoe UI, Noto Sans, sans-serif"
    fontSize: "44px"
    fontWeight: 700
    lineHeight: 1.05
    letterSpacing: "-0.02em"
  headline:
    fontFamily: "Archivo, system-ui, Segoe UI, Noto Sans, sans-serif"
    fontSize: "40px"
    fontWeight: 700
    lineHeight: 1
    letterSpacing: "-0.01em"
  frame-numeral:
    fontFamily: "Archivo, system-ui, Segoe UI, Noto Sans, sans-serif"
    fontSize: "32px"
    fontWeight: 700
    lineHeight: 1
    letterSpacing: "-0.025em"
    fontFeature: "tnum"
    fontVariation: "'wdth' 68"
  translation:
    fontFamily: "Archivo, system-ui, Segoe UI, Noto Sans, sans-serif"
    fontSize: "24px"
    fontWeight: 500
    lineHeight: 1.375
  title:
    fontFamily: "Archivo, system-ui, Segoe UI, Noto Sans, sans-serif"
    fontSize: "22px"
    fontWeight: 600
    lineHeight: 1.25
  body:
    fontFamily: "Archivo, system-ui, Segoe UI, Noto Sans, sans-serif"
    fontSize: "16px"
    fontWeight: 400
    lineHeight: 1.625
  body-small:
    fontFamily: "Archivo, system-ui, Segoe UI, Noto Sans, sans-serif"
    fontSize: "15px"
    fontWeight: 400
    lineHeight: 1.5
  label:
    fontFamily: "Archivo, system-ui, Segoe UI, Noto Sans, sans-serif"
    fontSize: "14px"
    fontWeight: 400
    lineHeight: 1.4
  meta:
    fontFamily: "Archivo, system-ui, Segoe UI, Noto Sans, sans-serif"
    fontSize: "13px"
    fontWeight: 600
    lineHeight: 1.3
    letterSpacing: "0.1em"
    fontVariation: "'wdth' 68"
  edge-print:
    fontFamily: "Archivo, system-ui, Segoe UI, Noto Sans, sans-serif"
    fontSize: "11px"
    fontWeight: 600
    lineHeight: 1.3
    letterSpacing: "0.16em"
    fontFeature: "tnum"
    fontVariation: "'wdth' 68"
  wordmark:
    fontFamily: "Archivo, system-ui, Segoe UI, Noto Sans, sans-serif"
    fontSize: "22px"
    fontWeight: 800
    lineHeight: 1
    letterSpacing: "0.04em"
    fontVariation: "'wdth' 68"
rounded:
  none: "0px"
spacing:
  hair: "4px"
  xs: "8px"
  sm: "12px"
  md: "16px"
  frame: "20px"
  lg: "24px"
  xl: "32px"
  2xl: "40px"
  column-gap: "56px"
components:
  button-primary:
    backgroundColor: "{colors.marker}"
    textColor: "#FFFFFF"
    typography: "{typography.body}"
    rounded: "{rounded.none}"
    padding: "0 28px"
    height: "48px"
  button-primary-hover:
    backgroundColor: "{colors.marker-deep}"
    textColor: "#FFFFFF"
  button-secondary:
    backgroundColor: "transparent"
    textColor: "{colors.ink}"
    typography: "{typography.body-small}"
    rounded: "{rounded.none}"
    padding: "0 16px"
    height: "48px"
  button-secondary-hover:
    backgroundColor: "{colors.ink}"
    textColor: "{colors.paper}"
  button-secondary-compact:
    backgroundColor: "transparent"
    textColor: "{colors.ink}"
    typography: "{typography.label}"
    rounded: "{rounded.none}"
    padding: "0 14px"
    height: "40px"
  input-field:
    backgroundColor: "{colors.paper-bright}"
    textColor: "{colors.ink}"
    typography: "{typography.body}"
    rounded: "{rounded.none}"
    padding: "0 14px"
    height: "48px"
  nav-band:
    backgroundColor: "{colors.rebate}"
    textColor: "{colors.on-rebate-muted}"
    typography: "{typography.body-small}"
    height: "64px"
  nav-tab-active:
    backgroundColor: "{colors.rebate}"
    textColor: "{colors.on-rebate}"
    padding: "0 14px"
  proof-frame:
    backgroundColor: "{colors.rebate}"
    textColor: "{colors.edge}"
    typography: "{typography.edge-print}"
    rounded: "{rounded.none}"
    padding: "8px 16px 16px"
  proof-frame-well:
    backgroundColor: "{colors.rebate-raised}"
    textColor: "{colors.on-rebate}"
    rounded: "{rounded.none}"
  frame-row:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.ink}"
    typography: "{typography.translation}"
    padding: "20px 0"
  history-row-hover:
    backgroundColor: "{colors.paper-bright}"
    textColor: "{colors.ink}"
    padding: "20px 12px"
  notice:
    backgroundColor: "{colors.safelight-soft}"
    textColor: "{colors.safelight}"
    typography: "{typography.body-small}"
    rounded: "{rounded.none}"
    padding: "12px 16px"
  exposure-counter:
    backgroundColor: "{colors.rebate}"
    textColor: "{colors.edge}"
    typography: "{typography.meta}"
---

# Design System: Transly

## Overview

**Creative North Star: "The Contact Sheet"**

Every photo is proofed the way a darkroom proofs a roll. The detected text comes back as numbered frames on the darkroom's charcoal ground; the frame being read is circled in china-marker red, and the rest recede. The shell is a strip of film-rebate black, and the only warm colour on that black is the orange of film edge print: counters, file names, frame metadata. Everything else is ink on paper, ruled with hairlines.

The system is dark, flat and typographic: a darkroom, not a dark-mode skin. One face, Archivo, does all the work by moving along its width axis: condensed and heavy for frame numerals and edge print, normal width for reading. Density is calm: one 20px-padded row per frame, translations set large, originals set small beside their short language code (PT, AR; the full name rides in a title and screen-reader text). In a frame row the code never shrinks and the original wraps as its own block, so continuation lines hang under the original, not under the code. Frame rows use columns 4rem / 1fr / 1.3fr. The translate page's controls stack: the language select takes a full row, then Take a photo and Translate share the next. The interface chrome stays black and narrow so the translation gets the attention.

This world replaced an earlier dark-navy shell with glow blobs and a Fraunces + Inter pairing; none of that survives, and none of it comes back.

**Key Characteristics:**
- Darkroom charcoal ground, with a deeper film-rebate black band for the shell and the photo's proof frame.
- Edge-print orange lives only on black. China-marker red is reserved ink.
- One family, Archivo, with the `wdth` axis as the hierarchy device.
- Square corners everywhere; 1px ruled dividers instead of cards.
- Signature move: a two-pass hand-drawn marker loop that draws itself around the current frame numeral.
- Motion is photographic: frames develop in from blur to sharp; unfocused frames fade back.

## Colors

A near-neutral paper-and-ink palette with two warm voices, each confined to its own material: orange to the black film, red to the marker.

### Primary
- **China-Marker Red** (marker): reserved ink. Used for the single primary action on a surface (Translate, Log in, Create account, Capture), the active nav tab's 3px underline, the marker loop around the current frame, and the text caret (the live writing point). Nothing else.
- **Marker Deep** (marker-deep): the pressed/hover state of a marker-red button only.

### Secondary
- **Edge-Print Orange** (edge): film edge print. Proof-frame labels (wordmark, target code, file name, size), the exposure counter and its ticks, the camera dialog's title, and language labels in the sign-in panel's example. Always on rebate black; never on paper.

### Tertiary
- **Safelight Amber** (safelight) on **Safelight Wash** (safelight-soft, a dark amber-brown): errors and warnings, as the bordered Notice. A 30%-alpha safelight border frames it. This exists so red never has to mean "error".

### Neutral
- **Darkroom Charcoal** (paper): the page ground and the `html` background (`color-scheme: dark`). Neutral charcoal, one clear step lighter than the rebate black so the band and proof frame still read as material.
- **Bright Paper** (paper-bright): input and select fills, and the hover wash on history rows.
- **Film-Rebate Black** (rebate): the sticky top band, the photo's proof frame, the sign-in side panel, the camera dialog, and `theme-color`.
- **Rebate Raised** (rebate-raised): the photo well inside the proof frame.
- **Rebate Rule** (rebate-line): dividers on black, and spent ticks in the exposure counter.
- **Ink** (ink): primary text, translations, and the light fill a secondary button inverts to on hover.
- **Ink 2** (ink-2): originals, supporting copy, form labels.
- **Ink 3** (ink-3): time stamps, language codes on paper, quiet status lines.
- **On Rebate** (on-rebate) / **On Rebate Muted** (on-rebate-muted): text on black; muted for inactive tabs, Log out, Close, Cancel.
- **Hairline** (line): the 1px rule under every frame row and history row; also the skeleton bars while loading.
- **Strong Rule** (line-strong): the 1px rule that heads a list (top of the frame list, under the History header and the loading line), and the 1.5px stroke of every control (fields, the language select, outline buttons).

### Named Rules
**The Reserved Ink Rule.** Marker red marks what is current or the one thing to press: one primary button per surface, the active tab, the circled frame, the caret. If a second red element appears on a screen, one of them is wrong.

**The Edge-Print-On-Black Rule.** Edge orange appears only on rebate black. On paper, metadata is set in the same condensed caps but in ink, ink-2 or ink-3.

**The Safelight Rule.** Errors, quota exhaustion and camera failures speak in safelight amber on its dark wash, never in red.

## Typography

**Display Font:** Archivo (variable, with `wdth` axis; fallback system-ui, Segoe UI, Noto Sans, sans-serif)
**Body Font:** Archivo, normal width
**Label/Mono Font:** Archivo condensed (`wdth` 68) with tabular numerals; no separate mono

**Character:** One workhorse grotesque stretched and squeezed like film type: the condensed cut reads as stamped edge print and frame numbers, the normal width reads as plain, honest text. Loaded through next/font with latin, latin-ext and vietnamese subsets; non-Latin scripts fall through to the system stack.

### Hierarchy
- **Display** (700, 44px, 1.05, -0.02em): the sign-in panel statement only, capped at 18ch.
- **Headline** (700, 32px mobile / 40px desktop, 1.0, -0.01em): page titles (History, Log in, Create an account).
- **Frame Numeral** (700, 28px mobile / 32px desktop, condensed `wdth` 68, tabular, tight tracking): the two-digit frame number "01". Also the skeleton numerals at 30px in hairline grey.
- **Translation** (500, 21px mobile / 24px desktop, 1.375): the translated text of a frame, the largest reading text in the product. 18-20px variants carry history first lines and the auth example.
- **Title** (600, 22px, 1.25): empty-state headings ("No frames yet", "Nothing here yet").
- **Body** (400, 15-16px, 1.625 for paragraphs): originals at 15px in ink-2, explanatory copy at 16px, capped at 46ch.
- **Label** (400, 14px): form labels and "Translate into", in ink-2.
- **Meta** (600, 13px, condensed, uppercase, 0.1em; 0.12em in the exposure counter): language names, detected/target codes, page counters.
- **Edge Print** (600, 11px, condensed, uppercase, 0.16em, tabular): the text printed on the proof frame's rebate.
- **Wordmark** (800, 22px, condensed, uppercase, 0.04em): "TRANSLY" in the band and the auth panel.

### Named Rules
**The Width-Axis Rule.** Hierarchy between voices is made with the width axis, not a second family. Condensed (`wdth` 68) is for numbers, codes and printed metadata; normal width is for anything a person reads as language. A `wdth` 82 step exists but is not yet used; reach for it before inventing a new face.

**The Tabular Count Rule.** Every number that counts (frame numerals, quota, totals, sizes, page numbers) uses tabular figures.

## Layout

A single centred container, max 1152px (Tailwind `max-w-6xl`), with 16px side gutters on phones and 32px from 640px up. The translate page is two columns from 1024px: the photo column (max 460px) and the results column (fluid), separated by 56px; below 1024px they stack, photo first, 40px apart.

Frame rows share one baseline grid: numeral column 52px (64px from 640px), then original and translation. On phones the translation drops under the original in the second column and the numeral spans both rows; from 640px the three sit on one baseline with the translation column 1.35 times the original's width. Row padding is 20px top and bottom with 16px (24px desktop) column gaps. History rows use the same rhythm with a 72px/96px date column and indent their expanded frames by 120px on desktop.

The top band is 64px tall on desktop; on phones it wraps into a 56px wordmark row and a 44px tab row ruled off by a rebate-line border. The sign-in pages split 50/50 from 1024px (black panel left, form right, max 400px); on phones the black panel shrinks to the wordmark and a single example frame above the form.

Spacing steps observed: 4, 8, 12, 16, 20, 24, 32, 40, 56px. Controls are 48px tall; compact secondary controls are 40px.

## Elevation & Depth

Flat. There are no drop shadows, no glows and no layered cards. Depth comes from material: the near-black band and proof frame sit against the charcoal ground by value alone, and the photo well is one step lighter than its rebate. The only box-shadow in the system is the active tab's inset 3px marker-red underline, which is a rule, not elevation. The camera dialog sits over a 70% rebate scrim with no shadow.

### Named Rules
**The Paper-And-Film Rule.** Separate things with rules and material, not with lift. A new surface that needs to stand out goes black, or gets a 1px rule; it does not float.

## Shapes

Square corners throughout (0px radius): buttons, inputs, selects, the proof frame, notices, the dialog, skeleton bars. Borders are 1px hairlines for structure and 1.5px strong-rule strokes for interactive controls. Lists are ruled, not boxed: a 1px strong rule heads a list and a 1px hairline closes each row.

The one curve in the system is drawn by hand: the marker loop, an irregular open ring around a numeral. Icons are a single 24px-grid family with 1.75px round-capped, round-joined strokes, sized 14-28px.

## Components

### Buttons
Blunt, rectangular, and loud only once per screen.
- **Shape:** square (0px), 48px tall.
- **Primary (marker):** marker-red fill, white 16px bold label, 28px side padding (full width in forms, 184px wide on the translate page from 640px). An inline Spinner precedes a present-tense label while working ("Translating…", "Logging in…").
- **Hover:** fill shifts to marker deep, a darker red that keeps white text at 6.6:1; colour transition only.
- **Disabled:** dims (opacity 0.5-0.6) with a not-allowed cursor; on the translate page the fill turns a flat dark grey (#2A2A2F), one step above bright paper, with ink-3 text.
- **Secondary (outline):** transparent with a 1.5px strong-rule border and ink text, 15px medium label, optional 18px leading icon. Hover inverts to an ink fill with paper text: a light fill with dark text on this ground. A 40px compact version at 14px handles page-level actions (Delete all).
- **Text buttons:** on black, muted on-rebate text that brightens on hover (Log out, Close, Cancel); on paper, ink text that underlines on hover (pagination Newer/Older, dimmed to 30% when unavailable).

### Inputs / Fields
- **Style:** 48px tall, bright-paper fill, 1.5px strong-rule border, ink text, square, 14px side padding, 16px text. Labels sit above at 14px ink-2 with 6px gap. The language select uses the same field with a 16px chevron set at the right.
- **Focus:** the global focus ring: 2px solid ink outline, offset 2-3px. On black surfaces the ring switches to on-rebate.
- **Error:** form-level errors appear as a Notice above the submit button; fields themselves do not turn red.

### Navigation (the rebate band)
- Sticky, full-width film-rebate black. Wordmark left, then the Translate/History tabs at 15px, then the exposure counter and Log out pushed right.
- **Tabs:** muted on-rebate by default, on-rebate on hover; the active tab is full on-rebate with a 3px inset marker-red underline and `aria-current="page"`.
- **Mobile:** the tabs wrap to their own full-width 44px row under a rebate-line rule.

### Exposure Counter
Today's quota as a roll's frame counter: "14 / 20 frames left today" in edge-orange meta caps ("left" alone on phones). From 768px, plans of 30 or fewer frames show one 4px x 14px tick per frame with 3px gaps; remaining ticks are edge orange, spent ticks rebate-line. Unlimited plans read "Unlimited frames".

### Proof Frame (signature)
The photo is held in a black rebate with edge print above (wordmark, "→ target code") and below (file name, size, or "No photo yet"). The empty well is rebate-raised at 4:3 with an upload icon, a 19px semibold prompt and a 15px muted hint; it lightens slightly on hover. While dragging, a 2px inset edge-orange outline appears. While translating, the photo softens (60% opacity, 1.5px blur). A "Change photo" tag appears bottom-right on hover/focus.

### Frame List (signature)
An ordered list headed by a strong rule. Each row: condensed numeral, the original prefixed by its language in condensed ink-3 caps (isolated with `<bdi>` for RTL), and the translation set large with `dir="auto"`. Frame 01 is marked on arrival. Pointing at, focusing or tapping a frame marks it: the marker loop redraws around its numeral (420ms) and every other frame recedes to 50% opacity over 300ms. On results, rows develop in (700ms, blur 3px and 25% opacity to sharp) staggered 80ms apart. Above the list a summary line reads "N frames found · detected PT" and "into EN", codes in condensed ink caps.

### Marker Loop
Two passes of the same gesture in marker red: a 3.4px wax body and a 1.4px drag-mark at 55% opacity, both drawn with `pathLength=1` and animated by dash offset. Re-keyed to redraw on each new mark; static (`drawing=false`) on the sign-in panel's example.

### Loading State
A status line with Spinner ("Reading the text in your photo…") over a strong rule, then three skeleton frames: hairline-grey numerals 01-03 and pulsing hairline bars where the original and translation will land.

### Notice
Safelight text on safelight wash, with a 30% safelight border, square, 12px x 16px padding, 15px text and an 18px alert icon. Used for every error, the quota-exhausted warning and camera failures.

### History Row
A full-width button on the ruled list: condensed date ("16 DEC", 20px bold) over time, then the first translated line (18px medium, truncated) over "detected → target" meta, then a frame count and a chevron that rotates 180° over 300ms when expanded. Hover washes the row in bright paper. Expanded rows reveal their Frame List.

### Camera Dialog
A rebate-black sheet (bottom-anchored on phones, centred from 640px, max 576px) over a 70% rebate scrim: edge-orange title, true-black video well, Cancel and a marker-red Capture button. Escape closes it.

## Do's and Don'ts

### Do:
- **Do** keep the page ground darkroom charcoal (#18181B) and put chrome, the photo and dialogs on the deeper film-rebate black (#0B0B0C).
- **Do** spend marker red (#D3262E) on exactly one primary action per surface, plus the active tab, the marker loop and the caret.
- **Do** set counts, codes and printed metadata in Archivo condensed (`wdth` 68) caps with tabular figures; set language people read at normal width.
- **Do** separate content with 1px rules (strong rule to head a list, hairline under each row) and keep every corner square.
- **Do** route every error and warning through the safelight Notice.
- **Do** keep each frame's numeral, original-with-language and translation on one shared grid, and let the translation be the largest text in the row.
- **Do** honour reduced motion: develop, draw and recede collapse to near-instant.

### Don't:
- **Don't** put edge orange on paper or use it as a general accent.
- **Don't** use red for errors, badges, links, decoration or a second button.
- **Don't** bring back the old shell: dark navy grounds, glow blobs or blurred colour fields, dot grids, glow shadows, or the Fraunces + Inter pairing.
- **Don't** use rounded corners, drop shadows or floating cards; the only shadow is the active tab's inset underline.
- **Don't** use blur as decoration or as a backdrop. Blur appears only as photographic focus: frames developing in, and the photo softening while it is read.
- **Don't** lighten the ground toward grey or tint it blue; the charcoal stays neutral and one step above the rebate black.
- **Don't** add a second type family; extend Archivo's width axis instead.
