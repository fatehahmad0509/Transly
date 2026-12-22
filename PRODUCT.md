# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

General audience; no single primary persona has been chosen yet (open decision). Anyone who meets text they cannot read in a photo: a menu, a sign, a document, a screenshot. Phone and desktop use are equally first-class: snapping with the camera on mobile, and dropping a file or screenshot on desktop.

## Product Purpose

Transly takes a photo, finds every piece of readable text in it, identifies each piece's source language, and translates it into the language the user picks. Success: the user uploads or snaps a photo and quickly reads a clean, segment-by-segment breakdown of what it says.

The project is currently a portfolio / demo piece: it is evaluated by people judging the author's engineering and product craft, as well as by anyone trying it.

## Positioning

Not a general text translator: the input is a photo, and the output is a structured breakdown. Each detected text segment is shown as its original next to its translation, with the source language per segment (a single photo can contain several languages).

## Operating Context

- Routes: `/login`, `/register`, `/translate` (main task), `/history`. The root route redirects based on auth state.
- Translate flow: choose a file (drag-and-drop or picker; JPEG/PNG/WebP) or capture from the device camera → choose the target language (64 languages, each shown by its native name) → Translate → results list.
- History: a paginated list (10 per page) of past translations that expand to show the full breakdown, plus "delete all".
- Accounts: email/password with JWT; per-plan daily quotas (FREE / PLUS / DEVELOPER; DEVELOPER is unlimited). The remaining daily quota is always visible.

## Capabilities and Constraints

- Frontend: Next.js 16 (App Router), React 18, TypeScript, Tailwind CSS 3. Backend: FastAPI, PostgreSQL, Redis, and a Groq vision model.
- Images are limited to 4000px per side; camera captures are scaled down to fit.
- Error states the UI must handle: daily limit exceeded, invalid image, payload too large, no readable text, AI service unavailable, rate limited, blocked user, offline.
- Translation output can be in any script, including RTL scripts (Arabic, Hebrew, Urdu, Persian) and CJK and Indic scripts; the source text can be too.
- The UI copy is in English.

## Evidence on Hand

No testimonials, user counts, benchmarks, or pricing exist. Do not invent any.

## Product Principles

- The translation is the product: the original and translated text get the most attention; the interface chrome stays out of the way.
- One photo, many segments: keep each detected segment and its source language legible as a unit.
- Honest states: quota, failures, and "no readable text" are stated plainly, never hidden.
- Works in the hand and at the desk: camera capture and drag-and-drop are equal paths.

## Accessibility & Inclusion

Mixed-script and RTL content must render correctly. Respect reduced-motion preferences. Keyboard access is needed for upload, language choice, and history expansion.
