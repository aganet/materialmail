#!/usr/bin/env python3
"""Visual regression test against the dev SnappyMail.

Walks through the pages and states below, in light and dark, and compares each
with its reference image in tests/reference/. Dates are masked: they change
with the clock.

    visual.py            compare, exit 1 on a difference
    visual.py --update   write the reference images
"""
import os
import sys
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:8899/"
HERE = Path(__file__).resolve().parent
REF = HERE / "reference"
OUT = HERE / "output"
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "")
# a pixel counts as changed above this difference (0 to 255) on any channel
PIXEL_TOLERANCE = 24
# share of changed pixels a page may have before it fails
MAX_CHANGED = 0.002
# SnappyMail remembers the sidebar and list sizes the user dragged: pin them
PIN = ".sm-msgView-side #V-MailMessageList .messageList { width: 35vw !important; } .sm-msgView-bottom #V-MailMessageList .messageList { height: 35vh !important; } #rl-left:not(:has(#V-SettingsMenu:not([hidden]))) { width: 256px !important; } html.rl-left-panel-disabled #rl-left:not(:has(#V-SettingsMenu:not([hidden]))) { width: 72px !important; }"


def login(page):
    page.goto(BASE)
    page.wait_for_selector('input[name="Email"]')
    page.fill('input[name="Email"]', "alex@example.test")
    page.fill('input[name="Password"]', "secret")
    page.click(".buttonLogin")
    page.wait_for_selector(".messageListItem", timeout=30000)
    page.keyboard.press("Escape")
    page.add_style_tag(content=PIN)


def settings(page, layout=None, floating=None, collapsed=None):
    """Set the layout (0, 1, 2), the small compose window and the sidebar state."""
    page.goto(BASE + "#/settings/general")
    page.wait_for_timeout(1200)
    selects = page.locator("#V-SettingsPane select")
    if layout is not None:
        selects.nth(1).select_option(layout)
        page.wait_for_timeout(500)
    selects.nth(2).select_option(index=0)
    page.wait_for_timeout(400)
    if floating is not None:
        box = page.locator('[data-bind*="composeFloating"]').first
        if ("☑" in box.inner_text()) != floating:
            box.scroll_into_view_if_needed()
            box.click()
            page.wait_for_timeout(600)
    page.goto(BASE + "#/mailbox/INBOX")
    page.wait_for_selector(".messageListItem")
    if collapsed is not None:
        is_collapsed = "rl-left-panel-disabled" in page.evaluate("() => document.documentElement.className")
        if is_collapsed != collapsed:
            page.locator(".b-folders .toggleLeft").click()
            page.wait_for_timeout(600)


def compose(page):
    page.locator(".b-folders .buttonCompose").click()
    page.wait_for_timeout(1200)
    page.locator("#V-PopupsCompose .emailaddresses-input input").first.fill("maya@northwind.test")
    page.keyboard.press("Enter")
    page.locator('#V-PopupsCompose input[name="subject"]').fill("Re: Q4 roadmap review")
    page.locator("#V-PopupsCompose .squire-wysiwyg").click()
    page.keyboard.type("Hi Maya, the numbers are in the sheet.")


def close_compose(page):
    page.locator("#V-PopupsCompose > header .close").click()
    page.wait_for_timeout(500)
    page.keyboard.press("Enter")
    page.wait_for_timeout(500)


def desktop(page):
    """Yield (name, masked locators) with the browser showing that state."""
    times = [page.locator("time")]
    page.goto(BASE)
    page.wait_for_selector('input[name="Email"]')
    yield "login", []
    login(page)

    settings(page, layout="0", floating=False, collapsed=False)
    yield "inbox", times
    page.locator(".messageListItem .checkboxMessage").nth(1).click()
    page.locator(".messageListItem .checkboxMessage").nth(3).click()
    page.locator(".messageListItem").nth(6).hover()
    yield "inbox-checked", times
    page.locator(".messageListItem .checkboxMessage").nth(1).click()
    page.locator(".messageListItem .checkboxMessage").nth(3).click()
    page.locator(".messageListItem").nth(2).click()
    page.wait_for_timeout(1200)
    yield "message", times
    page.locator("#V-MailMessageView .buttonClose").click()
    page.wait_for_selector(".messageListItem")
    compose(page)
    yield "compose", times
    close_compose(page)
    page.locator("#V-MailMessageList .buttonMoreSearch").click()
    yield "advanced-search", times
    page.keyboard.press("Escape")
    page.locator("#top-system-dropdown-id").click()
    yield "account-menu", times
    page.locator('#V-SystemDropDown [data-i18n="TOP_TOOLBAR/BUTTON_ADD_ACCOUNT"]').click()
    yield "add-account", times
    page.keyboard.press("Escape")

    settings(page, layout="1", floating=True)
    page.locator(".messageListItem").nth(2).click()
    page.wait_for_timeout(1200)
    yield "split", times
    page.locator("#more-list-dropdown-id").click()
    yield "split-list-menu", times
    page.keyboard.press("Escape")
    page.locator("#sort-list-dropdown-id").click()
    yield "split-sort-menu", times
    page.keyboard.press("Escape")
    page.locator("#more-view-dropdown-id").click()
    yield "split-message-menu", times
    page.keyboard.press("Escape")
    compose(page)
    yield "split-compose-small", times
    close_compose(page)

    settings(page, layout="2")
    page.locator(".messageListItem").nth(4).click()
    page.wait_for_timeout(1200)
    yield "bottom", times

    settings(page, layout="1", collapsed=True)
    yield "collapsed", times
    page.goto(BASE + "#/settings/general")
    page.wait_for_timeout(1500)
    yield "settings", []
    page.goto(BASE + "#/settings/folders")
    page.wait_for_timeout(1500)
    yield "settings-folders", []
    page.goto(BASE + "#/settings/themes")
    page.wait_for_timeout(1500)
    yield "themes", []
    settings(page, layout="1", floating=True, collapsed=False)


def narrow(page):
    login(page)
    page.locator(".messageListItem").nth(2).click()
    page.wait_for_timeout(1200)
    page.locator("#more-list-dropdown-id").click()
    yield "narrow-split-menu", [page.locator("time")]


def phone(page):
    login(page)
    yield "phone-inbox", [page.locator("time")]
    page.locator(".messageListItem").nth(2).click()
    page.wait_for_timeout(1200)
    yield "phone-message", [page.locator("time")]


def admin(page):
    page.goto(BASE + "?admin")
    page.wait_for_selector('input[type="password"]')
    yield "admin-login", []
    page.locator('input[type="text"]').first.fill("admin")
    page.locator('input[type="password"]').first.fill(ADMIN_PASSWORD)
    page.locator(".buttonLogin").click()
    page.wait_for_timeout(2500)
    yield "admin", []


def changed_share(a, b):
    if a.size != b.size:
        return 1.0
    diff = ImageChops.difference(a.convert("RGB"), b.convert("RGB")).convert("L")
    changed = sum(1 for v in diff.getdata() if v > PIXEL_TOLERANCE)
    return changed / (a.size[0] * a.size[1])


def main():
    update = "--update" in sys.argv
    (REF if update else OUT).mkdir(parents=True, exist_ok=True)
    runs = [(desktop, {"viewport": {"width": 1440, "height": 900}}, ("light", "dark")),
            (narrow, {"viewport": {"width": 1100, "height": 800}}, ("light",)),
            (phone, {"viewport": {"width": 390, "height": 844}, "is_mobile": True, "has_touch": True}, ("light", "dark"))]
    if ADMIN_PASSWORD:
        runs.append((admin, {"viewport": {"width": 1440, "height": 900}}, ("light", "dark")))
    failed, count = [], 0
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for pages, options, schemes in runs:
            for scheme in schemes:
                ctx = browser.new_context(color_scheme=scheme, **options)
                page = ctx.new_page()
                for name, masks in pages(page):
                    page.mouse.move(700, 5) if name != "inbox-checked" else None
                    page.wait_for_timeout(700)
                    file = f"{name}-{scheme}.png"
                    count += 1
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
    print(f"{count} pictures")
    if failed:
        print("\n".join(["", "Differences (see tests/output/):"] + failed))
        sys.exit(1)


if __name__ == "__main__":
    main()
