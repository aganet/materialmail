#!/usr/bin/env python3
"""Screenshots of dialogs and the admin panel. Usage: shots_dialogs.py <out-dir> [light|dark] [admin-password]"""
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:8899/"
out = Path(sys.argv[1])
scheme = sys.argv[2] if len(sys.argv) > 2 else "light"
admin_password = sys.argv[3] if len(sys.argv) > 3 else ""
out.mkdir(parents=True, exist_ok=True)


def shot(page, name):
    page.wait_for_timeout(700)
    page.screenshot(path=str(out / f"{name}-{scheme}.png"))
    print("saved", name)


with sync_playwright() as p:
    browser = p.chromium.launch()
    ctx = browser.new_context(viewport={"width": 1440, "height": 900}, color_scheme=scheme)
    page = ctx.new_page()
    page.goto(BASE)
    page.wait_for_selector('input[name="Email"]')
    page.fill('input[name="Email"]', "alex@example.test")
    page.fill('input[name="Password"]', "secret")
    page.click(".buttonLogin")
    page.wait_for_selector(".messageListItem", timeout=30000)
    page.locator("#V-MailMessageList .buttonMoreSearch").click()
    shot(page, "20-advanced-search")
    page.keyboard.press("Escape")
    page.locator("#top-system-dropdown-id").click()
    page.locator('#V-SystemDropDown [data-i18n="TOP_TOOLBAR/BUTTON_ADD_ACCOUNT"]').click()
    shot(page, "21-add-account")
    page.keyboard.press("Escape")
    page.locator("#more-list-dropdown-id").click()
    shot(page, "22-list-menu")
    page.keyboard.press("Escape")
    page.goto(BASE + "#/settings/folders")
    page.wait_for_timeout(1200)
    shot(page, "23-settings-folders")
    page.goto(BASE + "#/settings/themes")
    page.wait_for_timeout(1200)
    shot(page, "24-settings-themes")
    ctx.close()
    if admin_password:
        ctx = browser.new_context(viewport={"width": 1440, "height": 900}, color_scheme=scheme)
        page = ctx.new_page()
        page.goto(BASE + "?admin")
        page.wait_for_selector('input[name="Login"], input[type="text"]')
        shot(page, "30-admin-login")
        page.locator('input[type="text"]').first.fill("admin")
        page.locator('input[type="password"]').first.fill(admin_password)
        page.locator(".buttonLogin").click()
        page.wait_for_timeout(2500)
        shot(page, "31-admin")
    browser.close()
