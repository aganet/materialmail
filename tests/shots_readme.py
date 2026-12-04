#!/usr/bin/env python3
"""The README's main screenshots: vertical split with the small compose window. Usage: shots_readme.py <out-dir>"""
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:8899/"
out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)


def login(page):
    page.goto(BASE)
    page.wait_for_selector('input[name="Email"]')
    page.fill('input[name="Email"]', "alex@example.test")
    page.fill('input[name="Password"]', "secret")
    page.click(".buttonLogin")
    page.wait_for_selector(".messageListItem", timeout=30000)
    page.add_style_tag(content="#rl-left { width: 256px !important; }")


def settings(page, layout, floating):
    page.goto(BASE + "#/settings/general")
    page.wait_for_timeout(1200)
    selects = page.locator("#V-SettingsPane select")
    selects.nth(1).select_option(layout)
    page.wait_for_timeout(500)
    selects.nth(2).select_option(index=0)
    page.wait_for_timeout(500)
    box = page.locator('[data-bind*="composeFloating"]').first
    if ("☑" in box.inner_text()) != floating:
        box.scroll_into_view_if_needed()
        box.click()
    page.wait_for_timeout(800)
    page.goto(BASE + "#/mailbox/INBOX")
    page.wait_for_selector(".messageListItem")


def shot(page, name):
    page.mouse.move(700, 5)
    page.wait_for_timeout(700)
    page.screenshot(path=str(out / f"{name}.png"))
    print("saved", name)


def compose(page):
    page.locator(".b-folders .buttonCompose").click()
    page.wait_for_timeout(1200)
    page.locator("#V-PopupsCompose .emailaddresses-input input").first.fill("maya@northwind.test")
    page.keyboard.press("Enter")
    page.locator('#V-PopupsCompose input[name="subject"]').fill("Re: Q4 roadmap review")
    page.locator("#V-PopupsCompose .squire-wysiwyg").click()
    page.keyboard.type("Hi Maya, the numbers are in the sheet. Thursday works for me.")


with sync_playwright() as p:
    browser = p.chromium.launch()
    for scheme in ("light", "dark"):
        ctx = browser.new_context(viewport={"width": 1440, "height": 900}, color_scheme=scheme)
        page = ctx.new_page()
        login(page)
        settings(page, "1", True)
        page.locator(".messageListItem").nth(2).click()
        page.wait_for_timeout(1200)
        shot(page, f"inbox-{scheme}")
        compose(page)
        shot(page, f"compose-floating-{scheme}")
        ctx.close()
    ctx = browser.new_context(viewport={"width": 1440, "height": 900}, color_scheme="light")
    page = ctx.new_page()
    login(page)
    settings(page, "0", True)
    shot(page, "no-split-light")
    settings(page, "1", True)
    ctx.close()
    browser.close()
