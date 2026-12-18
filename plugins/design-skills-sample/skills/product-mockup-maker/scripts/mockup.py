#!/usr/bin/env python3
"""Compose listing images from REAL product files (PNG/JPG, or PDF pages via Poppler's pdftoppm).

  python3 mockup.py hero    out.png page1.png --title "Budget Planner 2027" --sub "Excel + Google Sheets" --badge "12 sheets"
  python3 mockup.py paper   out.png page.png  [--tilt 3]
  python3 mockup.py stack   out.png p1.png p2.png p3.png
  python3 mockup.py tablet  out.png screen.png
  python3 mockup.py laptop  out.png screen.png
  python3 mockup.py phone   out.png screen.png
  python3 mockup.py grid    out.png p1.png p2.png p3.png p4.png ... --title "What's inside"
  python3 mockup.py pdf2png pages/ file.pdf [--dpi 110]          # extract PDF pages to PNG first

Common options: --size 2000x2000 (default; 1280x720 for a Gumroad cover), --bg "#EEF1F5", --bg2 "#DCE3EC"
(gradient), --accent "#1F4E79", --title/--sub (text band), --note "Digital download - no physical item",
--font path/to/font.ttf. Needs Pillow. Images are scaled, never redrawn or altered in content.
"""
import argparse
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONT_CANDIDATES = [
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf", "/System/Library/Fonts/Supplemental/Arial.ttf",
    "/System/Library/Fonts/Helvetica.ttc", "C:/Windows/Fonts/arialbd.ttf", "C:/Windows/Fonts/arial.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
]


def hexrgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def font(path, size, bold=True):
    cands = [path] if path else []
    cands += [c for c in FONT_CANDIDATES if (("Bold" in c or "bd" in c) == bold)] + FONT_CANDIDATES
    for c in cands:
        if c and Path(c).exists():
            try:
                return ImageFont.truetype(c, size)
            except OSError:
                continue
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


def background(size, c1, c2):
    w, h = size
    top, bot = hexrgb(c1), hexrgb(c2 or c1)
    bg = Image.new("RGB", size, top)
    if c2:
        d = ImageDraw.Draw(bg)
        for y in range(h):
            t = y / max(1, h - 1)
            d.line([(0, y), (w, y)], fill=tuple(round(a + (b - a) * t) for a, b in zip(top, bot)))
    return bg


def shadowed(canvas, img, xy, radius=0, blur=28, offset=(0, 18), opacity=70):
    x, y = xy
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, img.size[0] - 1, img.size[1] - 1], radius=radius, fill=255)
    pad = blur * 3
    sh = Image.new("RGBA", (img.size[0] + pad * 2, img.size[1] + pad * 2), (0, 0, 0, 0))
    sh_mask = Image.new("L", sh.size, 0)
    sh_mask.paste(mask.point(lambda v: v * opacity // 100), (pad, pad))
    sh_mask = sh_mask.filter(ImageFilter.GaussianBlur(blur))
    canvas.paste((20, 25, 35), (x - pad + offset[0], y - pad + offset[1]), sh_mask)
    canvas.paste(img.convert("RGB"), (x, y), mask)


def fit(img, box_w, box_h):
    r = min(box_w / img.width, box_h / img.height)
    return img.resize((max(1, round(img.width * r)), max(1, round(img.height * r))), Image.LANCZOS)


def text_band(canvas, a, top=True, height_frac=0.24):
    if not (a.title or a.sub):
        return 0
    W, H = canvas.size
    d = ImageDraw.Draw(canvas)
    band = round(H * height_frac)
    y0 = 0 if top else H - band
    t_size = round(min(W, H) * 0.062)
    f1, f2 = font(a.font, t_size, True), font(a.font, round(t_size * 0.5), False)
    ty = y0 + round(band * 0.28)
    if a.title:
        tw = d.textlength(a.title, font=f1)
        while tw > W * 0.9 and t_size > 20:
            t_size -= 4
            f1 = font(a.font, t_size, True)
            tw = d.textlength(a.title, font=f1)
        d.text(((W - tw) / 2, ty), a.title, font=f1, fill=hexrgb(a.ink))
        ty += round(t_size * 1.25)
    if a.sub:
        sw = d.textlength(a.sub, font=f2)
        d.text(((W - sw) / 2, ty), a.sub, font=f2, fill=hexrgb(a.accent))
    return band


def badge(canvas, a):
    if not a.badge:
        return
    W, H = canvas.size
    d = ImageDraw.Draw(canvas)
    f = font(a.font, round(min(W, H) * 0.032), True)
    tw = d.textlength(a.badge, font=f)
    pad = round(min(W, H) * 0.022)
    x1, y1 = W - round(W * 0.06), H - round(H * 0.06)
    x0, y0 = x1 - tw - pad * 2, y1 - f.size - pad * 2
    d.rounded_rectangle([x0, y0, x1, y1], radius=(y1 - y0) // 2, fill=hexrgb(a.accent))
    d.text((x0 + pad, y0 + pad - round(f.size * 0.08)), a.badge, font=f, fill=(255, 255, 255))


def note(canvas, a):
    if not a.note:
        return
    W, H = canvas.size
    d = ImageDraw.Draw(canvas)
    f = font(a.font, round(min(W, H) * 0.022), False)
    tw = d.textlength(a.note, font=f)
    d.text(((W - tw) / 2, H - round(H * 0.045)), a.note, font=f, fill=hexrgb(a.ink))


def crop_to_ratio(img, ratio):
    """Keep the top of a long screenshot so it fills a device screen of width/height = ratio."""
    if img.width / img.height < ratio * 0.95:
        return img.crop((0, 0, img.width, round(img.width / ratio)))
    return img


def device(canvas, screen, box, kind):
    """Draw a simple, generic device frame (no brand features) around the screen image."""
    bx, by, bw, bh = box
    screen = crop_to_ratio(screen, {"tablet": 3 / 4 if screen.width < screen.height else 4 / 3,
                                    "phone": 9 / 19.5, "laptop": 16 / 10}[kind])
    d = ImageDraw.Draw(canvas)
    if kind == "laptop":
        bez = round(bw * 0.025)
        sw, sh = bw - 2 * bez, round((bw - 2 * bez) * screen.height / screen.width)
        sh = min(sh, round(bh * 0.82) - 2 * bez)
        scr = fit(screen, sw, sh)
        lid = (bx + (bw - scr.width) // 2 - bez, by, scr.width + 2 * bez, scr.height + 2 * bez)
        frame = Image.new("RGB", (lid[2], lid[3]), (32, 34, 38))
        frame.paste(scr, (bez, bez))
        shadowed(canvas, frame, (lid[0], lid[1]), radius=round(bez * 0.9), blur=24)
        base_y = lid[1] + lid[3]
        d.rounded_rectangle([bx - round(bw * 0.06), base_y, bx + bw + round(bw * 0.06), base_y + round(bw * 0.035)],
                            radius=round(bw * 0.012), fill=(196, 200, 206))
        d.rectangle([bx + bw // 2 - round(bw * 0.08), base_y, bx + bw // 2 + round(bw * 0.08), base_y + round(bw * 0.008)], fill=(160, 164, 170))
        return
    bez_frac = 0.045 if kind == "tablet" else 0.05
    rad_frac = 0.06 if kind == "tablet" else 0.14
    scr = fit(screen, bw, bh)
    bez = round(min(scr.width, scr.height) * bez_frac) + 4
    fw, fh = scr.width + 2 * bez, scr.height + 2 * bez
    if fw > bw or fh > bh:
        scr = fit(screen, bw - 2 * bez, bh - 2 * bez)
        fw, fh = scr.width + 2 * bez, scr.height + 2 * bez
    frame = Image.new("RGB", (fw, fh), (24, 26, 30))
    inner = Image.new("L", scr.size, 0)
    ImageDraw.Draw(inner).rounded_rectangle([0, 0, scr.width - 1, scr.height - 1], radius=round(min(fw, fh) * rad_frac * 0.7), fill=255)
    frame.paste(scr, (bez, bez), inner)
    shadowed(canvas, frame, (bx + (bw - fw) // 2, by + (bh - fh) // 2), radius=round(min(fw, fh) * rad_frac), blur=30)


def pdf2png(outdir, pdf, dpi):
    Path(outdir).mkdir(parents=True, exist_ok=True)
    if shutil.which("pdftoppm"):
        subprocess.run(["pdftoppm", "-png", "-r", str(dpi), pdf, str(Path(outdir) / "page")], check=True)
    elif shutil.which("qlmanage"):
        subprocess.run(["qlmanage", "-t", "-s", "2000", "-o", outdir, pdf], check=True, capture_output=True)
        print("note: Quick Look renders only the first page; install Poppler (pdftoppm) for all pages")
    else:
        try:
            import fitz  # PyMuPDF
            doc = fitz.open(pdf)
            for i, p in enumerate(doc, 1):
                p.get_pixmap(dpi=dpi).save(str(Path(outdir) / f"page-{i}.png"))
        except ImportError:
            sys.exit("needs pdftoppm (Poppler) or PyMuPDF (pip install pymupdf) to read PDF pages")
    print("pages:", ", ".join(sorted(p.name for p in Path(outdir).glob("*.png"))))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("scene", choices=["hero", "paper", "stack", "tablet", "laptop", "phone", "grid", "pdf2png"])
    ap.add_argument("out")
    ap.add_argument("inputs", nargs="+")
    ap.add_argument("--size", default="2000x2000")
    ap.add_argument("--bg", default="#EEF1F5")
    ap.add_argument("--bg2", default="#DCE3EC")
    ap.add_argument("--ink", default="#1B2430")
    ap.add_argument("--accent", default="#1F4E79")
    ap.add_argument("--title")
    ap.add_argument("--sub")
    ap.add_argument("--badge")
    ap.add_argument("--note")
    ap.add_argument("--tilt", type=float, default=0)
    ap.add_argument("--font")
    ap.add_argument("--dpi", type=int, default=110)
    a = ap.parse_args()
    if a.scene == "pdf2png":
        pdf2png(a.out, a.inputs[0], a.dpi)
        return
    W, H = (int(v) for v in a.size.lower().split("x"))
    canvas = background((W, H), a.bg, a.bg2)
    imgs = [Image.open(p).convert("RGB") for p in a.inputs]
    top = text_band(canvas, a, top=True)
    m = round(min(W, H) * 0.07)
    y0 = top + round(m * 0.4) if top else m
    area = (m, y0, W - 2 * m, H - y0 - round(m * 1.6))
    ax, ay, aw, ah = area

    if a.scene in ("hero", "paper"):
        im = fit(imgs[0], aw, ah)
        if a.tilt:
            im = fit(imgs[0], round(aw * 0.92), round(ah * 0.92)).convert("RGBA")
            im = im.rotate(a.tilt, expand=True, resample=Image.BICUBIC)
            px, py = ax + (aw - im.width) // 2, ay + (ah - im.height) // 2
            alpha = im.split()[3]
            blur = 26
            sh = Image.new("L", (im.width + blur * 6, im.height + blur * 6), 0)
            sh.paste(alpha.point(lambda v: v * 70 // 100), (blur * 3, blur * 3))
            sh = sh.filter(ImageFilter.GaussianBlur(blur))
            canvas.paste((20, 25, 35), (px - blur * 3, py - blur * 3 + 18), sh)
            canvas.paste(im, (px, py), im)
        else:
            shadowed(canvas, im, (ax + (aw - im.width) // 2, ay + (ah - im.height) // 2), radius=6)
    elif a.scene == "stack":
        n = len(imgs)
        step = round(aw * 0.07)
        pw, ph = aw - step * (n - 1), ah - step * (n - 1) // 2
        for k in range(n - 1, -1, -1):  # back page first; the first input ends up on top, front-left
            f = fit(imgs[k], pw, ph)
            shadowed(canvas, f, (ax + step * k + (pw - f.width) // 2, ay + (step // 2) * k + (ph - f.height) // 2),
                     radius=4, blur=20)
    elif a.scene in ("tablet", "phone", "laptop"):
        device(canvas, imgs[0], area, a.scene)
    elif a.scene == "grid":
        n = len(imgs)
        cols = 2 if n <= 4 else 3
        rows = -(-n // cols)
        gap = round(m * 0.5)
        cw, ch = (aw - gap * (cols - 1)) // cols, (ah - gap * (rows - 1)) // rows
        for i, im in enumerate(imgs):
            r, c = divmod(i, cols)
            f = fit(im, cw, ch)
            shadowed(canvas, f, (ax + c * (cw + gap) + (cw - f.width) // 2, ay + r * (ch + gap) + (ch - f.height) // 2), radius=4, blur=14, offset=(0, 8))
    badge(canvas, a)
    note(canvas, a)
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    canvas.save(a.out, quality=92)
    print(f"wrote {a.out} ({W}x{H}, scene {a.scene}, {len(imgs)} source image(s))")


if __name__ == "__main__":
    main()
