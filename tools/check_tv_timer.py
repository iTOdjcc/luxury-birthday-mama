from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch()
    context = browser.new_context(viewport={"width": 1280, "height": 720})
    page = context.new_page()
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))

    page.goto("http://127.0.0.1:8765/", wait_until="domcontentloaded", timeout=30000)

    page.wait_for_timeout(50000)
    print("at 50s:", page.evaluate("""() => ({
        open: document.getElementById('tvMode').classList.contains('is-open'),
        iframes: document.querySelectorAll('#tvStage iframe').length
    })"""))

    page.wait_for_timeout(13000)
    print("at 63s:", page.evaluate("""() => ({
        open: document.getElementById('tvMode').classList.contains('is-open'),
        ariaHidden: document.getElementById('tvMode').getAttribute('aria-hidden'),
        iframes: document.querySelectorAll('#tvStage iframe').length,
        active: document.activeElement.id || document.activeElement.tagName
    })"""))
    print("page errors:", errors or "none")

    page.keyboard.press("Escape")
    page.wait_for_timeout(500)
    print("after Escape:", page.evaluate("""() => ({
        open: document.getElementById('tvMode').classList.contains('is-open'),
        ariaHidden: document.getElementById('tvMode').getAttribute('aria-hidden')
    })"""))

    context.close()
    browser.close()
