---
name: product-mockup-maker
description: Make honest listing images and mockups for digital and print products from the real files - hero image with title, page on paper, fanned page stack, generic tablet, laptop and phone frames, and a what's-inside grid - at marketplace sizes (2000x2000 square, 1280x720 cover). Use when the user needs product photos, listing images, thumbnails, previews or mockups for Etsy, Gumroad, Payhip, Shopify, KDP or a website for templates, planners, spreadsheets, ebooks, printables, courses or apps.
license: MIT (see the LICENSE file in the syncbricks-agents repository). Free sample from the SyncBricks Agent Skills Pack.
---

# Product mockup maker

> Script and reference paths below are relative to this skill's folder. Scripts need Python 3; any extra
> package is named in the script's first lines.

Builds a set of listing images with Pillow from the product's own pages and screenshots. The rule that matters most:
**the images show what the buyer actually gets.** Nothing is redrawn, improved or invented.

## 1. Collect the real files

- PDFs: extract pages first: `python3 scripts/mockup.py pdf2png pages/ product.pdf --dpi 110`
- Spreadsheets: export the sheets to PDF from Excel/Google Sheets/Numbers (or ask the user for screenshots), then
  extract pages. Show filled-in sample data, not empty grids.
- Apps and websites: real screenshots (the `render.py` from the UI mockup skill or the browser's screenshot tool).
- Notion/Canva/other templates: the user's own screenshots.
Look at every page image before using it: crisp, no personal data, no placeholder text the buyer will not get.

## 2. Plan the set (6 to 8 images)

| # | Image | Scene |
|---|---|---|
| 1 | Hero: product name + the one-line benefit + format badge | `hero` |
| 2 | What's inside: 4 to 9 pages | `grid` |
| 3 | Best page close up, on paper or in a device | `paper` / `tablet` / `laptop` |
| 4 | A feature in use (filled-in example) | `tablet` or `paper` |
| 5 | Variety: several pages fanned | `stack` |
| 6 | Phone view, if it works on phones | `phone` |
| 7 | Formats and compatibility (text card made as HTML or with `hero` and a plain page) | `hero` |
| 8 | How delivery works: "instant download, no physical item" | `hero` |

Write the plan with headlines (under 6 words each) before rendering.

## 3. Render

```bash
python3 scripts/mockup.py hero   mockups/01-hero.png pages/page-1.png --title "Home Budget Planner" --sub "Excel and Google Sheets" --badge "Instant download"
python3 scripts/mockup.py grid   mockups/02-inside.png pages/page-{1,2,3,4,5,6}.png --title "What's inside"
python3 scripts/mockup.py tablet mockups/03-tablet.png pages/page-3.png --title "Track every bill" --sub "Totals update automatically"
python3 scripts/mockup.py stack  mockups/05-stack.png pages/page-2.png pages/page-4.png pages/page-6.png
```

Options: `--size 2000x2000` (default) or `1280x720`, `--bg/--bg2` gradient colours from the brand, `--accent` for
subtitles and badge, `--note "Digital download - no physical item"`, `--font` for a brand font file.

## 4. Check each image (open it and look)

- Product content legible at 25% size (marketplace search results are small).
- Headline does not cover the product; text stays inside the margins.
- Colours consistent across the set; same background family on every image.
- First image readable as a thumbnail: product name plus one clear visual.
- No device brand marks, logos of software you do not own, or props that are not included.
Re-render anything that fails.

## 5. Deliver

The `mockups/` folder numbered in listing order, plus a short list with the alt text/caption for each image and the
recommended first image.

## Quality bar

- Every image comes from the real product files; previews match the download exactly.
- Correct size for the marketplace; sharp (source pages at 100+ dpi for 2000px images).
- Says "digital download" clearly when nothing physical ships.
- Generic devices only; no trademarks or brand-specific hardware shapes; no stock people or AI-generated scenes
  presented as customers.

## Example

Request: "Mockups for my 12-sheet budget spreadsheet; I exported a PDF of the sheets."

Steps: `pdf2png` gave 12 page images; picked the dashboard, monthly tracker, debt planner and savings goals; planned
7 images; rendered hero (dashboard page with title and "Excel + Google Sheets" badge), what's-inside grid of 9,
two close-ups, stack, compatibility card, delivery card; at thumbnail size the hero subtitle was unreadable, so it
was shortened and enlarged; delivered numbered PNGs with alt text.
