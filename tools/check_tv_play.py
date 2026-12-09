from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch()
    context = browser.new_context(viewport={"width": 1280, "height": 720})
    page = context.new_page()
    page.goto("http://127.0.0.1:8765/?tv=now", wait_until="domcontentloaded", timeout=30000)
    page.wait_for_timeout(5000)

    print("before:", page.evaluate("""() => ({
        playing: document.getElementById('tvMode').classList.contains('is-playing'),
        playVisible: getComputedStyle(document.getElementById('tvPlay')).visibility,
        active: document.activeElement.id || document.activeElement.tagName
    })"""))

    page.click("#tvPlay")
    page.wait_for_timeout(5000)

    print("after click:", page.evaluate("""() => ({
        playing: document.getElementById('tvMode').classList.contains('is-playing'),
        playVisible: getComputedStyle(document.getElementById('tvPlay')).visibility,
        active: document.activeElement.id || document.activeElement.tagName,
        paused: document.getElementById('bgMusic').paused
    })"""))

    page.screenshot(path="preview/tv-after-play.png")
    context.close()
    browser.close()
