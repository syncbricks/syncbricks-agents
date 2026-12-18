---
name: brand-kit-builder
description: Build a small brand kit from a few inputs - a business name plus one to three colours, a logo file or a mood - and deliver colour scales with accessible text pairs, a type scale, CSS and JSON design tokens, and a one-page brand guide with logo do and don't rules rendered to PDF and PNG. Use when someone asks for a brand kit, brand guidelines, a style guide, colour palette, design tokens, font pairing, or "make my brand consistent" for a business, channel, product or client, and before other design work when no brand exists yet.
license: MIT (see the LICENSE file in the syncbricks-agents repository). Free sample from the SyncBricks Agent Skills Pack.
---

# Brand kit builder

> Script and reference paths below are relative to this skill's folder. Scripts need Python 3; any extra
> package is named in the script's first lines.

Produces a usable mini brand system that later design work (social posts, slides, print, UI mockups) can read from
one place: `tokens.css` / `tokens.json`. Keep it small and correct rather than long.

## 1. Gather inputs (ask once, in one message)

Required: **brand name**. Strongly wanted: **one primary colour** (hex), or a logo or image to take it from.
Optional: secondary/accent colour, neutral tone (cool grey, warm grey), preferred fonts, three personality words
(for example "calm, expert, local"), a tagline, where it will be used most (web, print, video).

If the user gives no colours, propose **three directions** as a short table (name, primary, accent, neutral, the
mood each gives) and let them pick. If they cannot decide, pick the first and say so.

Taking colours from a logo: open the image, find its two or three dominant non-white colours (Pillow
`getcolors` on a reduced copy works), round to hex, show them, and confirm before building.

## 2. Choose fonts

Use fonts the user is allowed to use: system fonts or open-licence families (for example Google Fonts under the
SIL Open Font Licence). Pair by contrast of role, not by novelty: one display/heading family with personality,
one highly legible body family; one family in two weights is fine. See
[references/pairing-and-colour.md](references/pairing-and-colour.md) for pairings by personality and the colour rules.
Never use a font copied from another company's brand assets.

## 3. Generate the tokens and guide

Run the bundled script (standard library Python 3, no network):

```bash
python3 scripts/brand_tokens.py --name "NAME" --primary "#HEX" [--accent "#HEX"] [--secondary "#HEX"] \
  [--neutral "#HEX"] --heading-font "FONT" --body-font "FONT" [--google-fonts] \
  [--logo logo.svg] [--logo-dark logo-white.svg] [--tagline "..."] [--ratio 1.25] --out brand-kit/
```

- `--ratio`: 1.2 for dense apps and dashboards, 1.25 general purpose, 1.333 editorial and marketing.
- Without a logo the guide uses a text wordmark; say clearly that it is a placeholder, not a designed logo.

## 4. Fix contrast before anything else

Read `brand-kit/contrast.md`. Every body-text pair must be 4.5:1 or better, large text and icons 3:1. If a pair
fails, adjust the *input* colour slightly (darker for text use, or use the 600/700 step for links and buttons) and
re-run. Do not hand-edit the generated files; they are rebuilt each run.

## 5. Render and check

Render the guide to a PDF and a PNG preview with `scripts/render.py` (uses Playwright, or Chrome/Edge headless,
or WeasyPrint for PDF):

```bash
python3 scripts/render.py brand-kit/brand-guide.html brand-kit/brand-guide.pdf
python3 scripts/render.py brand-kit/brand-guide.html brand-kit/brand-guide.png --size 1200x2400
```

Open the PNG and look at it. Check: logo tiles not cropped, chips readable, the type ramp does not overflow, the
dark tile uses the light logo. Fix and re-render until clean. If no engine is available, deliver the HTML and tell
the user to open it in a browser and print to PDF.

## 6. Deliver

Hand over the folder and a five-line summary: primary/accent hex, fonts, ratio, contrast result, and how to use the
tokens (`<link rel="stylesheet" href="tokens.css">` then `var(--brand)`, `var(--text-lg)`). Mention the files other
skills can reuse.

## Quality bar

- All required contrast pairs pass; the report is included.
- At most three brand hues plus one neutral; each scale has a clear 500 step that equals the input.
- Type scale is a consistent ratio; body 16px or larger on screen.
- Logo rules are concrete (clear space, minimum size, light/dark versions, no stretching or recolouring).
- Nothing implies trademark clearance. If the name or logo looks close to a known brand, say so and suggest a check.

## Example

Input: "Brand kit for Harbour Coffee, a small roastery. Navy and burnt orange, friendly but premium."

Steps taken: picked navy `#1F4E79` (primary), burnt orange `#E07A2F` (accent), warm grey `#3A3F45`; fonts Fraunces
(headings) + Inter (body), ratio 1.25; ran the script; `on-accent` failed 4.5:1 with white, so the script chose dark
text on orange automatically; rendered PDF and PNG; delivered the folder with the summary.
