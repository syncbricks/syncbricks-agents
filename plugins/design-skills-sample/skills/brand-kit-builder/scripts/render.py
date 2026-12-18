#!/usr/bin/env python3
"""Render a local HTML file to PNG or PDF with whatever engine this machine has.

Usage:
  python3 render.py page.html out.png --size 1080x1350          # screenshot at exact size
  python3 render.py page.html out.png --size 1440x900 --full    # full-page screenshot (needs Playwright)
  python3 render.py page.html out.pdf                            # PDF; page size comes from CSS @page
  python3 render.py --check                                      # say which engines are available

Engines, tried in order: Playwright (python), a Chromium-family browser in headless mode
(Chrome, Chromium, Edge, Brave), WeasyPrint (PDF only). Standard library only; no network access.
Exit code 0 on success, 2 when no engine is available (the message says what to install).
"""
import argparse
import os
import platform
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

CANDIDATES = {
    "Darwin": [
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
        "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
        "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
    ],
    "Windows": [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    ],
    "Linux": [],
}
PATH_NAMES = ["google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "microsoft-edge", "msedge", "brave-browser"]


def find_browser():
    env = os.environ.get("CHROME_PATH")
    if env and Path(env).exists():
        return env
    for p in CANDIDATES.get(platform.system(), []):
        if Path(p).exists():
            return p
    for n in PATH_NAMES:
        p = shutil.which(n)
        if p:
            return p
    return None


def have_playwright():
    try:
        import playwright.sync_api  # noqa: F401
        return True
    except Exception:
        return False


def have_weasyprint():
    import contextlib
    import io
    try:
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            import weasyprint  # noqa: F401
        return True
    except Exception:
        return False


def via_playwright(src, out, w, h, full, scale):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=scale)
        pg.goto(src.as_uri(), wait_until="networkidle")
        pg.wait_for_timeout(300)
        if out.suffix.lower() == ".pdf":
            pg.pdf(path=str(out), prefer_css_page_size=True, print_background=True)
        else:
            pg.screenshot(path=str(out), full_page=full)
        b.close()


def via_browser(exe, src, out, w, h, scale):
    # Headless Chrome never lays a window out narrower than 500 px; for phone widths, load the page in an
    # iframe of the exact width so media queries see the real viewport, then capture just that area.
    wrapper = None
    if out.suffix.lower() != ".pdf" and w < 500:
        wrapper = src.parent / f".render_{w}_{src.name}"
        wrapper.write_text(f'<!doctype html><html><body style="margin:0;overflow:hidden;background:#fff">'
                           f'<iframe src="{src.name}" style="border:0;display:block;width:{w}px;height:{h}px"></iframe></body></html>')
        src = wrapper
    try:
        _browser_shot(exe, src, out, w, h, scale)
    finally:
        if wrapper:
            wrapper.unlink(missing_ok=True)


def _browser_shot(exe, src, out, w, h, scale):
    with tempfile.TemporaryDirectory() as prof:
        args = [exe, "--headless=new", "--disable-gpu", "--no-first-run", "--no-default-browser-check",
                "--hide-scrollbars", f"--user-data-dir={prof}", "--virtual-time-budget=3000",
                f"--force-device-scale-factor={scale}"]
        if out.suffix.lower() == ".pdf":
            args += ["--no-pdf-header-footer", f"--print-to-pdf={out}"]
        else:
            args += [f"--window-size={w},{h}", f"--screenshot={out}"]
        args.append(src.as_uri())
        r = subprocess.run(args, capture_output=True, text=True, timeout=120)
        if not out.exists():
            raise RuntimeError(r.stderr[-800:])


def via_weasyprint(src, out):
    from weasyprint import HTML
    HTML(filename=str(src)).write_pdf(str(out))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("html", nargs="?")
    ap.add_argument("out", nargs="?")
    ap.add_argument("--size", default="1200x800", help="viewport WIDTHxHEIGHT in CSS px (PNG output)")
    ap.add_argument("--scale", type=float, default=1.0, help="device scale factor, 2 for retina-sharp PNGs")
    ap.add_argument("--full", action="store_true", help="capture the full scrolling page (Playwright only)")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()

    browser = find_browser()
    engines = {"playwright": have_playwright(), "browser": browser,
               "weasyprint": have_weasyprint() if (a.check or (a.out or "").lower().endswith(".pdf")) else False}
    if a.check:
        for k, v in engines.items():
            print(f"{k:11} {v if v else 'not found'}")
        sys.exit(0 if any(engines.values()) else 2)
    if not (a.html and a.out):
        ap.error("html and out are required")

    src, out = Path(a.html).resolve(), Path(a.out).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.exists():
        out.unlink()
    w, h = (int(x) for x in a.size.lower().split("x"))
    errors = []
    if engines["playwright"]:
        try:
            via_playwright(src, out, w, h, a.full, a.scale)
            print(f"rendered {out} (playwright)")
            return
        except Exception as e:  # fall through to the next engine
            errors.append(f"playwright: {e}")
    if browser:
        if a.full:
            print("note: --full needs Playwright; capturing the viewport only. Make --size tall enough.")
        try:
            via_browser(browser, src, out, w, h, a.scale)
            print(f"rendered {out} ({Path(browser).name})")
            return
        except Exception as e:
            errors.append(f"browser: {e}")
    if out.suffix.lower() == ".pdf" and engines["weasyprint"]:
        via_weasyprint(src, out)
        print(f"rendered {out} (weasyprint)")
        return
    print("No rendering engine worked.", *errors, sep="\n  ")
    print("Install one of: Google Chrome / Chromium / Edge, or `pip install playwright && playwright install chromium`,"
          " or (PDF only) `pip install weasyprint`. You can also open the HTML in a browser and print or screenshot it.")
    sys.exit(2)


if __name__ == "__main__":
    main()
