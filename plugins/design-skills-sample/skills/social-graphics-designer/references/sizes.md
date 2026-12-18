# Sizes and safe zones (checked November 2026; platforms change these, so confirm for paid campaigns)

All sizes in pixels. Design at this size in CSS px, render at `--scale 1` (or `--scale 2` and downsize for extra
sharpness). "Safe" is the area that stays visible after cropping and platform overlays.

| Preset | Size | Use | Keep text inside |
|---|---|---|---|
| ig-square | 1080x1080 | Instagram/Facebook feed square | 60px margin |
| ig-portrait | 1080x1350 | Instagram feed (best reach, 4:5) | 60px margin; grid preview crops to 3:4 centre (1012x1350) |
| story | 1080x1920 | Stories, Reels, TikTok, Shorts covers | top 250px and bottom 340px are covered by UI |
| youtube-thumb | 1280x720 | YouTube thumbnail (16:9, under 2 MB) | bottom-right 220x80 is covered by the duration badge |
| linkedin | 1200x627 | LinkedIn link/post image | 48px margin |
| linkedin-square | 1200x1200 | LinkedIn feed image | 60px margin |
| x-post | 1600x900 | X / Twitter in-feed image (16:9) | 64px margin |
| pinterest | 1000x1500 | Pinterest pin (2:3) | bottom 200px can be covered by UI |
| fb-cover | 1640x624 | Facebook page cover (shows 820x312 desktop) | centre 1640x400 on mobile crop |
| og-image | 1200x630 | Website link preview (Open Graph) | 60px margin |

## Text size floor (at the design size)

- Headline: 64px+ on 1080-wide formats, 90px+ on YouTube thumbnails (viewed at 168px wide on phones).
- Body/support text: 32px+ on 1080-wide formats. If it needs to be smaller, it should not be on the graphic.
- Thumbnails: 3 to 5 words maximum.

## File rules

- PNG for text-heavy graphics; JPG (quality 85-90) for photo-heavy ones where file size matters.
- sRGB colour. No transparency for feed posts (some apps fill it with black).
- Name files `YYYY-MM-DD_platform_topic_v1.png`.
