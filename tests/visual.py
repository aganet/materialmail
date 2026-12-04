#!/usr/bin/env python3
"""Visual regression test against the dev SnappyMail.

Takes the pages below in light and dark and compares each with its reference
image in tests/reference/. Dates are masked: they change with the clock.

    visual.py            compare, exit 1 on a difference
    visual.py --update   write the reference images
"""
import sys
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:8899/"
HERE = Path(__file__).resolve().parent
REF = HERE / "reference"
OUT = HERE / "output"
# a pixel counts as changed above this difference (0 to 255) on any channel
PIXEL_TOLERANCE = 24
# share of changed pixels a page may have before it fails
MAX_CHANGED = 0.002


def pages(page):
    """Yield (name, masked locators) with the browser on that page."""
    page.goto(BASE)
    page.wait_for_selector('input[name="Email"]')
    yield "login", []
    page.fill('input[name="Email"]', "alex@example.test")
    page.fill('input[name="Password"]', "secret")
    page.click(".buttonLogin")
    page.wait_for_selector(".messageListItem", timeout=30000)
    page.keyboard.press("Escape")
    # SnappyMail remembers a sidebar width the user dragged: pin it
    page.add_style_tag(content="#rl-left { width: 256px !important; }")
    page.mouse.move(700, 5)
    yield "inbox", [page.locator("time")]
    page.locator(".messageListItem").nth(2).click()
    page.wait_for_timeout(1200)
    page.mouse.move(700, 5)
    yield "message", [page.locator("time")]
    page.goto(BASE + "#/settings/general")
    page.wait_for_timeout(1500)
    yield "settings", []
    page.goto(BASE + "#/settings/themes")
    page.wait_for_timeout(1500)
    yield "themes", []


def changed_share(a, b):
    if a.size != b.size:
        return 1.0
    diff = ImageChops.difference(a.convert("RGB"), b.convert("RGB")).convert("L")
    changed = sum(1 for v in diff.getdata() if v > PIXEL_TOLERANCE)
    return changed / (a.size[0] * a.size[1])


def main():
    update = "--update" in sys.argv
    (REF if update else OUT).mkdir(parents=True, exist_ok=True)
    failed = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for scheme in ("light", "dark"):
            ctx = browser.new_context(viewport={"width": 1440, "height": 900}, color_scheme=scheme)
            page = ctx.new_page()
            for name, masks in pages(page):
                page.wait_for_timeout(700)
                file = f"{name}-{scheme}.png"
                target = (REF if update else OUT) / file
                page.screenshot(path=str(target), mask=masks, mask_color="#808080", animations="disabled")
                if update:
                    print("reference", file)
                    continue
                if not (REF / file).exists():
                    failed.append(f"{file}: no reference image")
                    continue
                share = changed_share(Image.open(REF / file), Image.open(target))
                ok = share <= MAX_CHANGED
                print(f"{'ok  ' if ok else 'FAIL'} {file} {share:.4%} changed")
                if not ok:
                    failed.append(f"{file}: {share:.2%} of the pixels changed")
            ctx.close()
        browser.close()
    if failed:
        print("\n".join(["", "Differences (see tests/output/):"] + failed))
        sys.exit(1)


if __name__ == "__main__":
    main()
