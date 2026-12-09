from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch()
    context = browser.new_context(viewport={"width": 1280, "height": 720})
    page = context.new_page()
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.route("**/iframe_api", lambda route: route.abort())

    page.goto("http://127.0.0.1:8765/?tv=now", wait_until="domcontentloaded", timeout=30000)
    page.wait_for_timeout(9500)

    print("fallback open:", page.evaluate("""() => {
        const frame = document.querySelector('#tvStage iframe.tv__frame');
        return {
            open: document.getElementById('tvMode').classList.contains('is-open'),
            frame: Boolean(frame),
            src: frame ? frame.src : null,
            playExists: Boolean(document.getElementById('tvPlay')),
            iframes: document.querySelectorAll('#tvStage iframe').length
        };
    }"""))

    page.click("#tvClose")
    page.wait_for_timeout(600)
    print("after close:", page.evaluate("""() => {
        const frame = document.querySelector('#tvStage iframe.tv__frame');
        return {
            open: document.getElementById('tvMode').classList.contains('is-open'),
            src: frame ? frame.src : null
        };
    }"""))
    print("page errors:", errors or "none")

    context.close()
    browser.close()
