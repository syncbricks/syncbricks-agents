---
name: social-graphics-designer
description: Design on-brand social media graphics - Instagram and Facebook posts, carousels, stories, LinkedIn and X images, Pinterest pins, YouTube thumbnails and Open Graph link images - as HTML/CSS or SVG layouts rendered to exact-size PNGs, with safe-zone and phone-size readability checks. Use when the user asks for a social post, carousel, quote card, announcement graphic, thumbnail, banner, cover image or a set of on-brand templates, or wants visuals for a content calendar.
license: MIT (see the LICENSE file in the syncbricks-agents repository). Free sample from the SyncBricks Agent Skills Pack.
---

# Social graphics designer

> Script and reference paths below are relative to this skill's folder. Scripts need Python 3; any extra
> package is named in the script's first lines.

Graphics are built as code (one HTML file per design, all CSS inline) so they are editable, consistent and
re-renderable in batches. A headless browser turns each file into a PNG at the exact platform size.

## 1. Brief (ask only for what is missing)

- Platform(s) and format: pick presets from [references/sizes.md](references/sizes.md).
- The message: one headline (aim for 4 to 9 words), an optional support line, an optional call to action.
- Brand: colours, fonts, logo. If a `tokens.css` from a brand kit exists, use it. Otherwise ask for 2 colours and
  a logo, or offer a neutral palette and say it is a placeholder.
- Assets: photos, product shots, screenshots the user owns. Never pull images from the web unless the user gives a
  licence-free source; never imitate a living artist's style or another brand's look.
- Quantity: a single post, a carousel (say how many slides), or a template set.

## 2. Pick a layout pattern

Choose one per design and say which: **headline card** (big type, shape or gradient), **photo + caption band**,
**split** (image half, text half), **list/steps** (3 to 5 numbered items), **quote card**, **stat card** (one big
number), **before/after**, **carousel** (cover, 3 to 8 content slides, closing CTA; consistent grid, slide numbers).

Start from [assets/starter.html](assets/starter.html): set `--w`/`--h` to the preset, replace tokens, text and art.

## 3. Build rules

- One HTML file per graphic, fixed `width`/`height` on `html, body`, `overflow: hidden`, everything inline
  (fonts via local install or Google Fonts link; images as relative paths next to the file).
- Hierarchy: one dominant element. Headline at or above the size floor in references/sizes.md. Maximum two fonts,
  three text sizes.
- Contrast: text over photos gets a scrim (gradient or solid band) so it passes 4.5:1.
- Keep text inside the safe margin; keep it out of the platform's UI areas (stories, thumbnails, pins).
- Carousels: same grid, margins and type sizes on every slide; the cover must work alone in the feed.
- For SVG output, set `viewBox` to the preset size and convert text to paths only if the font will not be
  available where the SVG is used.

## 4. Render

```bash
python3 scripts/render.py post.html post.png --size 1080x1350
```

Batch: loop over the files. If text looks blurry, render with `--scale 2` and downsize with Pillow to the exact
size. If no engine is found, `render.py --check` explains what to install.

## 5. Check every image (do not skip)

```bash
python3 scripts/check_graphic.py post.png --preset ig-portrait --small
```

Open the `.safe.png` overlay and the `.small.png` phone preview and look at them: size correct, nothing important in
pink areas, headline readable at phone size, nothing cut off, no orphaned single words on a line. Fix and
re-render until all pass.

## 6. Deliver

PNG files named `YYYY-MM-DD_platform_topic_v1.png`, the HTML sources (so the user can edit text and re-render),
and a short list: file, size, headline, suggested alt text for each image, and a caption idea if asked.

## Quality bar

- Exact pixel size for the preset; passes the safe-zone and phone-size check.
- Readable in two seconds: one message, one focal point, strong contrast.
- On-brand: only the brand's colours and fonts; logo small and consistent in placement.
- No stock-photo clichés invented as if real (no fake testimonials, fake screenshots, fake numbers).
- Alt text supplied for every image.

## Example

Request: "Make a 5-slide LinkedIn carousel on '5 signs your backups will fail', our navy/orange brand."

Steps: preset linkedin-square (1200x1200); pattern carousel; cover with big headline and slide counter; slides 2-4
one sign each with an icon-like shape and two-line explanation; slide 5 CTA. Five HTML files share a style block;
rendered, checked (one headline wrapped to three lines at phone size, shortened it), delivered PNGs + sources +
alt text.
