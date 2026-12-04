#!/usr/bin/env python3
"""Screenshots of the dev SnappyMail for visual review. Usage: shots.py <out-dir> [light|dark] [name-prefix]"""
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:8899/"
out = Path(sys.argv[1])
scheme = sys.argv[2] if len(sys.argv) > 2 else "light"
prefix = sys.argv[3] if len(sys.argv) > 3 else ""
out.mkdir(parents=True, exist_ok=True)


def shot(page, name):
    page.wait_for_timeout(600)
    page.screenshot(path=str(out / f"{prefix}{name}-{scheme}.png"))
    print("saved", name)


with sync_playwright() as p:
    browser = p.chromium.launch()
    ctx = browser.new_context(viewport={"width": 1440, "height": 900}, color_scheme=scheme, device_scale_factor=1)
    page = ctx.new_page()
    page.goto(BASE)
    page.wait_for_selector('input[name="Email"]')
    shot(page, "01-login")
    page.fill('input[name="Email"]', "alex@example.test")
    page.fill('input[name="Password"]', "secret")
    page.click(".buttonLogin")
    page.wait_for_selector(".messageListItem", timeout=30000)
    page.keyboard.press("Escape")
    shot(page, "02-inbox")
    page.locator(".messageListItem").nth(2).click()
    page.wait_for_timeout(1200)
    shot(page, "03-message")
    page.locator("#top-system-dropdown-id").click()
    shot(page, "04-account-menu")
    page.keyboard.press("Escape")
    page.locator(".b-folders .buttonCompose").click()
    page.wait_for_timeout(1200)
    page.locator("#V-PopupsCompose .emailaddresses-input input").first.fill("maya@northwind.test")
    page.keyboard.press("Enter")
    page.locator('#V-PopupsCompose input[name="subject"]').fill("Re: Q4 roadmap review")
    page.locator("#V-PopupsCompose .squire-wysiwyg").click()
    page.keyboard.type("Hi Maya, the numbers are in the sheet. Thursday works for me.")
    shot(page, "05-compose")
    page.locator("#V-PopupsCompose > header .close").click()
    page.wait_for_timeout(500)
    page.keyboard.press("Enter")
    page.goto(BASE + "#/settings/general")
    page.wait_for_timeout(1500)
    shot(page, "07-settings")
    floating = page.locator('[data-bind*="composeFloating"]').first
    if floating.count() and "\u2611" not in floating.inner_text():
        floating.scroll_into_view_if_needed()
        floating.click()
        page.wait_for_timeout(800)
    page.goto(BASE + "#/mailbox/INBOX")
    page.wait_for_selector(".messageListItem")
    page.locator(".messageListItem .checkboxMessage").nth(1).click()
    page.locator(".messageListItem .checkboxMessage").nth(3).click()
    page.locator(".messageListItem").nth(6).hover()
    shot(page, "08-inbox-checked")
    page.locator(".messageListItem .checkboxMessage").nth(1).click()
    page.locator(".messageListItem .checkboxMessage").nth(3).click()
    page.locator(".b-folders .buttonCompose").click()
    page.wait_for_timeout(1200)
    if page.locator("#V-PopupsCompose.floating").count():
        page.locator("#V-PopupsCompose .emailaddresses-input input").first.fill("maya@northwind.test")
        page.keyboard.press("Enter")
        page.locator('#V-PopupsCompose input[name="subject"]').fill("Re: Q4 roadmap review")
        page.locator("#V-PopupsCompose .squire-wysiwyg").click()
        page.keyboard.type("Hi Maya, the numbers are in the sheet. Thursday works for me.")
        shot(page, "06-compose-floating")
    else:
        print("floating compose not active")
    browser.close()
