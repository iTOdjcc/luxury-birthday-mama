import sys
from playwright.sync_api import sync_playwright

def log(*args):
    print(*args, flush=True)

log("start")
with sync_playwright() as p:
    log("got playwright")
    b = p.chromium.launch()
    log("launched")
    pg = b.new_page(viewport={"width": 800, "height": 600})
    log("page")
    pg.goto("http://127.0.0.1:8765/", wait_until="domcontentloaded", timeout=20000)
    log("goto done", pg.title())
    pg.wait_for_timeout(1500)
    log("waited")
    log(pg.evaluate("1+1"))
    log(pg.evaluate("document.documentElement.className"))
    b.close()
    log("closed")
log("end")
