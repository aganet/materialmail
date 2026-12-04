#!/usr/bin/env python3
"""More screenshots: the side-by-side layout and a phone-sized screen. Usage: shots_extra.py <out-dir> [light|dark]"""
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:8899/"
out = Path(sys.argv[1])
scheme = sys.argv[2] if len(sys.argv) > 2 else "light"
out.mkdir(parents=True, exist_ok=True)


def login(page):
    page.goto(BASE)
    page.wait_for_selector('input[name="Email"]')
    page.fill('input[name="Email"]', "alex@example.test")
    page.fill('input[name="Password"]', "secret")
    page.click(".buttonLogin")
    page.wait_for_selector(".messageListItem", timeout=30000)


def shot(page, name):
    page.wait_for_timeout(700)
    page.screenshot(path=str(out / f"{name}-{scheme}.png"))
    print("saved", name)


def set_layout(page, value):
    page.goto(BASE + "#/settings/general")
    page.wait_for_timeout(1200)
    selects = page.locator("#V-SettingsPane select")
    selects.nth(1).select_option(value)
    page.wait_for_timeout(600)
    selects.nth(2).select_option(index=0)
    page.wait_for_timeout(900)
    page.goto(BASE + "#/mailbox/INBOX")
    page.wait_for_selector(".messageListItem")


with sync_playwright() as p:
    browser = p.chromium.launch()
    ctx = browser.new_context(viewport={"width": 1440, "height": 900}, color_scheme=scheme)
    page = ctx.new_page()
    login(page)
    set_layout(page, "1")
    page.locator(".messageListItem").nth(2).click()
    page.wait_for_timeout(1200)
    shot(page, "10-side-layout")
    set_layout(page, "2")
    page.locator(".messageListItem").nth(4).click()
    page.wait_for_timeout(1200)
    shot(page, "11-bottom-layout")
    set_layout(page, "0")
    ctx.close()

    phone = browser.new_context(viewport={"width": 390, "height": 844}, color_scheme=scheme, is_mobile=True, has_touch=True)
    page = phone.new_page()
    login(page)
    shot(page, "12-phone-inbox")
    page.locator(".messageListItem").nth(2).click()
    page.wait_for_timeout(1200)
    shot(page, "13-phone-message")
    browser.close()
