#!/usr/bin/env python3
"""Turn a few brand inputs into design tokens, a contrast report and a one-page brand guide.

Example:
  python3 brand_tokens.py --name "Harbour Coffee" --primary "#1F4E79" --accent "#E07A2F" \
      --neutral "#3A3F45" --heading-font "Fraunces" --body-font "Inter" \
      --logo logo.svg --logo-dark logo-white.svg --out brand-kit/

Writes into --out:
  tokens.json   colour scales, semantic roles, type scale, spacing, radius
  tokens.css    the same as CSS custom properties (:root)
  contrast.md   WCAG 2.x contrast of every text/background pair the guide uses, PASS/FAIL
  brand-guide.html  colours, type scale, logo usage do/don't page (render it with render.py)

Standard library only. Colours: 6-digit hex. Fonts: names only; the guide links Google Fonts when
--google-fonts is given, otherwise it falls back to system fonts.
"""
import argparse
import colorsys
import html
import json
import shutil
from pathlib import Path

STEPS = [50, 100, 200, 300, 400, 500, 600, 700, 800, 900]
# How far to move towards white (tints) or a deep shade (shades) for each step; 500 is the input colour.
MIX = {50: 0.92, 100: 0.84, 200: 0.68, 300: 0.50, 400: 0.26, 500: 0.0, 600: 0.16, 700: 0.34, 800: 0.52, 900: 0.68}


def hex_to_rgb(h):
    h = h.strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if len(h) != 6:
        raise SystemExit(f"bad hex colour: {h}")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def rgb_to_hex(rgb):
    return "#" + "".join(f"{round(max(0, min(1, c)) * 255):02X}" for c in rgb)


def lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def luminance(hexc):
    r, g, b = (lin(c) for c in hex_to_rgb(hexc))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def mix(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def scale(hexc):
    base = hex_to_rgb(hexc)
    h, l, s = colorsys.rgb_to_hls(*base)
    deep = colorsys.hls_to_rgb(h, 0.08, min(1, s * 0.9))  # same hue, very dark: shades keep their colour
    out = {}
    for st in STEPS:
        if st < 500:
            out[st] = rgb_to_hex(mix(base, (1, 1, 1), MIX[st]))
        elif st == 500:
            out[st] = rgb_to_hex(base)
        else:
            out[st] = rgb_to_hex(mix(base, deep, MIX[st]))
    return out


def best_on(bg, light="#FFFFFF", dark="#111418"):
    return light if contrast(bg, light) >= contrast(bg, dark) else dark


def type_scale(base, ratio):
    names = ["xs", "sm", "base", "lg", "xl", "2xl", "3xl", "4xl", "5xl"]
    return {n: round(base * ratio ** (i - 2), 1) for i, n in enumerate(names)}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--name", required=True)
    ap.add_argument("--primary", required=True)
    ap.add_argument("--secondary")
    ap.add_argument("--accent")
    ap.add_argument("--neutral", default="#4B5563")
    ap.add_argument("--heading-font", default="Inter")
    ap.add_argument("--body-font", default="Inter")
    ap.add_argument("--google-fonts", action="store_true", help="link the fonts from Google Fonts in the guide")
    ap.add_argument("--base", type=float, default=16, help="body size in px")
    ap.add_argument("--ratio", type=float, default=1.25, help="type scale ratio: 1.2 compact, 1.25 default, 1.333 editorial")
    ap.add_argument("--logo", help="primary logo file (SVG or PNG), copied next to the guide")
    ap.add_argument("--logo-dark", help="logo version for dark backgrounds")
    ap.add_argument("--tagline", default="")
    ap.add_argument("--out", default="brand-kit")
    a = ap.parse_args()

    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    palettes = {"primary": a.primary, "neutral": a.neutral}
    if a.secondary:
        palettes["secondary"] = a.secondary
    if a.accent:
        palettes["accent"] = a.accent
    scales = {k: scale(v) for k, v in palettes.items()}
    n, p = scales["neutral"], scales["primary"]
    acc = scales.get("accent", scales.get("secondary", p))
    roles = {
        "bg": "#FFFFFF", "surface": n[50], "border": n[200], "text": n[900], "text-muted": next((n[st] for st in (400, 500, 600, 700) if contrast(n[st], "#FFFFFF") >= 4.6), n[700]),
        "brand": p[500], "brand-strong": p[700], "on-brand": best_on(p[500]),
        "accent": acc[500], "on-accent": best_on(acc[500]), "link": p[600] if contrast(p[600], "#FFFFFF") >= 4.5 else p[700],
        "dark-bg": n[900], "dark-surface": n[800], "dark-text": n[50], "dark-brand": p[300],
    }
    sizes = type_scale(a.base, a.ratio)
    tokens = {
        "name": a.name, "inputs": palettes, "color": {k: {str(s): c for s, c in v.items()} for k, v in scales.items()},
        "role": roles,
        "font": {"heading": a.heading_font, "body": a.body_font},
        "type": {"base_px": a.base, "ratio": a.ratio, "size_px": sizes,
                 "line_height": {"tight": 1.15, "snug": 1.3, "body": 1.55}, "weight": {"regular": 400, "medium": 500, "bold": 700}},
        "space_px": {str(i): v for i, v in enumerate([0, 4, 8, 12, 16, 24, 32, 48, 64, 96])},
        "radius_px": {"sm": 4, "md": 8, "lg": 16, "pill": 999},
    }
    (out / "tokens.json").write_text(json.dumps(tokens, indent=2))

    css = [":root {"]
    for k, v in scales.items():
        css += [f"  --color-{k}-{s}: {c};" for s, c in v.items()]
    css += [f"  --{k}: {v};" for k, v in roles.items()]
    css += [f"  --font-heading: '{a.heading_font}', system-ui, sans-serif;", f"  --font-body: '{a.body_font}', system-ui, sans-serif;"]
    css += [f"  --text-{k}: {v / 16:.3f}rem;" for k, v in sizes.items()]
    css += [f"  --space-{k}: {v}px;" for k, v in tokens["space_px"].items()]
    css += [f"  --radius-{k}: {v}px;" for k, v in tokens["radius_px"].items()]
    css.append("}")
    (out / "tokens.css").write_text("\n".join(css) + "\n")

    pairs = [("text", "bg"), ("text-muted", "bg"), ("text", "surface"), ("link", "bg"), ("on-brand", "brand"),
             ("on-accent", "accent"), ("brand", "bg"), ("dark-text", "dark-bg"), ("dark-brand", "dark-bg")]
    lines = [f"# Contrast report: {a.name}", "", "WCAG 2.x: 4.5:1 body text (AA), 3:1 large text (24px+, or 18.5px+ bold) and UI shapes.", "",
             "| Foreground | Background | Ratio | Body text | Large text |", "|---|---|---|---|---|"]
    fails = 0
    for f, b in pairs:
        r = contrast(roles[f], roles[b])
        body, large = r >= 4.5, r >= 3
        fails += (not body and f not in ("brand", "dark-brand")) or not large
        lines.append(f"| {f} {roles[f]} | {b} {roles[b]} | {r:.2f}:1 | {'PASS' if body else 'FAIL'} | {'PASS' if large else 'FAIL'} |")
    lines += ["", "`brand` on `bg` is for headings, icons and shapes, so only the large-text column must pass.",
              f"Problems: {fails}" if fails else "All required pairs pass."]
    (out / "contrast.md").write_text("\n".join(lines) + "\n")

    def copy_logo(src, label):
        if not src:
            return None
        s = Path(src)
        dst = out / f"logo-{label}{s.suffix.lower()}"
        shutil.copyfile(s, dst)
        return dst.name

    logo, logo_dark = copy_logo(a.logo, "primary"), copy_logo(a.logo_dark, "on-dark")
    (out / "brand-guide.html").write_text(guide_html(a, scales, roles, sizes, logo, logo_dark))
    print(f"wrote {out}/tokens.json, tokens.css, contrast.md, brand-guide.html" + (f"  ({fails} contrast problem(s))" if fails else ""))


def guide_html(a, scales, roles, sizes, logo, logo_dark):
    e = html.escape
    fonts = ""
    if a.google_fonts:
        fam = "&".join(f"family={f.replace(' ', '+')}:wght@400;500;700" for f in dict.fromkeys([a.heading_font, a.body_font]))
        fonts = f'<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?{fam}&display=swap" rel="stylesheet">'

    def mark(cls="", style="", dark=False):
        f = logo_dark if (dark and logo_dark) else logo
        if f:
            return f'<img src="{e(f)}" alt="{e(a.name)} logo" class="logo {cls}" style="{style}">'
        return f'<div class="logo wordmark {cls}" style="{style}">{e(a.name)}</div>'

    sw = []
    for k, v in scales.items():
        cells = "".join(f'<div class="chip" style="background:{c};color:{best_on(c)}"><b>{s}</b><span>{c}</span></div>' for s, c in v.items())
        sw.append(f'<div class="scale"><h3>{e(k.title())} <small>{e(v[500])}</small></h3><div class="chips">{cells}</div></div>')
    ts = "".join(f'<div class="ts"><span class="lab">{k} · {v:g}px</span><span style="font-size:{v}px;font-family:var(--fh);line-height:1.15">{e(a.name)}</span></div>'
                 for k, v in reversed(list(sizes.items())) if k not in ("xs",))
    roles_html = "".join(f'<tr><td><span class="dot" style="background:{v}"></span>{e(k)}</td><td><code>{v}</code></td></tr>' for k, v in roles.items())
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(a.name)} brand guide</title>{fonts}
<style>
:root{{--fh:'{e(a.heading_font)}',system-ui,sans-serif;--fb:'{e(a.body_font)}',system-ui,sans-serif;--brand:{roles['brand']};--text:{roles['text']};--muted:{roles['text-muted']};--surface:{roles['surface']};--border:{roles['border']};--accent:{roles['accent']};--darkbg:{roles['dark-bg']}}}
*{{box-sizing:border-box}}body{{margin:0;font-family:var(--fb);color:var(--text);background:#fff;line-height:1.55}}
@page{{size:A4;margin:14mm}} .wrap{{max-width:1040px;margin:0 auto;padding:48px 32px}}
header{{display:flex;justify-content:space-between;align-items:flex-end;border-bottom:4px solid var(--brand);padding-bottom:20px;margin-bottom:36px}}
h1{{font-family:var(--fh);font-size:{sizes['4xl']}px;line-height:1.1;margin:0}} h2{{font-family:var(--fh);font-size:{sizes['2xl']}px;margin:48px 0 16px;break-after:avoid}}
h3{{font-size:{sizes['base']}px;margin:16px 0 8px}} h3 small{{color:var(--muted);font-weight:400}} .muted{{color:var(--muted)}}
.logo{{max-height:72px;max-width:260px}} .wordmark{{font-family:var(--fh);font-weight:700;font-size:{sizes['2xl']}px;color:var(--brand)}}
.chips{{display:grid;grid-template-columns:repeat(10,1fr);gap:4px}} .chip{{border-radius:6px;padding:28px 6px 6px;font-size:10px;display:flex;flex-direction:column}} .chip span{{opacity:.85}}
.scale{{break-inside:avoid}} table{{border-collapse:collapse;width:100%;font-size:13px}} td{{padding:6px 8px;border-bottom:1px solid var(--border)}}
.dot{{display:inline-block;width:14px;height:14px;border-radius:50%;margin-right:8px;vertical-align:-2px;border:1px solid rgba(0,0,0,.1)}}
.ts{{display:flex;align-items:baseline;gap:20px;border-bottom:1px solid var(--border);padding:8px 0;overflow:hidden;white-space:nowrap}} .lab{{width:110px;flex:none;font-size:12px;color:var(--muted)}}
.grid{{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}} .tile{{min-width:0;overflow:hidden;border:1px solid var(--border);border-radius:12px;padding:28px;min-height:150px;display:flex;align-items:center;justify-content:center;flex-direction:column;gap:10px;break-inside:avoid}}
.tile p{{margin:0;font-size:12px;text-align:center}} .ok{{color:#1B7F3B;font-weight:700}} .no{{color:#B42318;font-weight:700}}
.clear{{outline:2px dashed var(--accent);outline-offset:14px;margin:16px 0 22px}} .sample{{background:var(--surface);border-radius:12px;padding:28px;margin-top:12px}}
.btn{{display:inline-block;background:var(--brand);color:{roles['on-brand']};padding:10px 18px;border-radius:8px;font-weight:700;text-decoration:none}} .btn2{{display:inline-block;background:var(--accent);color:{roles['on-accent']};padding:10px 18px;border-radius:8px;font-weight:700;margin-left:8px}}
@media (max-width:700px){{.chips{{grid-template-columns:repeat(5,1fr)}}.grid{{grid-template-columns:1fr}}header{{flex-direction:column;align-items:flex-start;gap:12px}}}}
</style></head><body><div class="wrap">
<header><div><p class="muted" style="margin:0 0 6px">Brand guide</p><h1>{e(a.name)}</h1>{f'<p class="muted" style="margin:8px 0 0">{e(a.tagline)}</p>' if a.tagline else ''}</div>{mark()}</header>
<h2>Colour</h2><p class="muted">Use the 500 step as the brand colour. Lighter steps are backgrounds and fills; darker steps are text and pressed states.</p>
{''.join(sw)}
<h3 style="margin-top:28px">Roles</h3><table>{roles_html}</table>
<h2>Typography</h2><p>Headings: <b style="font-family:var(--fh)">{e(a.heading_font)}</b> · Body: <b>{e(a.body_font)}</b> · Base {a.base:g}px, ratio {a.ratio}</p>
{ts}
<div class="sample"><h3 style="font-family:var(--fh);font-size:{sizes['xl']}px;margin-top:0">A heading in the brand voice</h3><p style="max-width:62ch">Body copy sits at {a.base:g}px with a 1.55 line height and lines no longer than about 65 characters. Links use the link colour and keep their underline.</p><span class="btn">Primary action</span><span class="btn2">Accent action</span></div>
<h2>Logo usage</h2>
<div class="grid">
<div class="tile"><div class="clear">{mark()}</div><p><span class="ok">Do</span> keep clear space on every side equal to the height of the logo's first letter.</p></div>
<div class="tile" style="background:var(--darkbg)">{mark(dark=True)}<p style="color:#fff"><span class="ok" style="color:#7EE2A0">Do</span> use the light version on dark or photo backgrounds.</p></div>
<div class="tile">{mark(style='max-height:24px')}<p><span class="ok">Do</span> keep it at least 24px tall on screen, 10mm in print.</p></div>
<div class="tile">{mark(style='transform:scaleX(1.35);max-width:170px')}<p><span class="no">Don't</span> stretch, squash or skew it.</p></div>
<div class="tile">{mark(style='filter:hue-rotate(120deg) saturate(2)')}<p><span class="no">Don't</span> recolour it outside the palette.</p></div>
<div class="tile" style="background:{scales['primary'][400]}">{mark()}<p><span class="no">Don't</span> place it on busy or low-contrast backgrounds.</p></div>
</div>
<p class="muted" style="margin-top:40px;font-size:12px">Tokens: tokens.css / tokens.json. Contrast checks: contrast.md.</p>
</div></body></html>"""


if __name__ == "__main__":
    main()
