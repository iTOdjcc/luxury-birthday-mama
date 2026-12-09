from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:8765/"


def dump(page):
    return page.evaluate(
        """() => {
            const tv = document.getElementById('tvMode');
            const dialog = document.querySelector('.tv__dialog');
            const stage = document.getElementById('tvStage');
            const play = document.getElementById('tvPlay');
            const close = document.getElementById('tvClose');
            const dr = dialog.getBoundingClientRect();
            const sr = stage.getBoundingClientRect();
            const cr = close.getBoundingClientRect();
            return {
                open: tv.classList.contains('is-open'),
                playing: tv.classList.contains('is-playing'),
                ariaHidden: tv.getAttribute('aria-hidden'),
                bodyClass: document.body.className,
                mainInert: document.querySelector('main').hasAttribute('inert'),
                soundInert: document.getElementById('sound').hasAttribute('inert'),
                ytIframes: document.querySelectorAll('#ytPlayer iframe').length,
                stageIframes: document.querySelectorAll('#tvStage iframe').length,
                stageSrc: (document.querySelector('#tvStage iframe') || {}).src || null,
                playVisible: play ? !play.hidden && getComputedStyle(play).visibility !== 'hidden' : null,
                playRect: play ? [Math.round(play.getBoundingClientRect().width), Math.round(play.getBoundingClientRect().height)] : null,
                dialogRect: [Math.round(dr.left), Math.round(dr.top), Math.round(dr.width), Math.round(dr.height)],
                stageRect: [Math.round(sr.width), Math.round(sr.height)],
                closeRect: [Math.round(cr.left), Math.round(cr.top), Math.round(cr.width), Math.round(cr.height)],
                vw: innerWidth,
                vh: innerHeight,
                overflow: document.documentElement.scrollWidth - document.documentElement.clientWidth,
                active: document.activeElement ? document.activeElement.id || document.activeElement.tagName : null
            };
        }"""
    )


with sync_playwright() as p:
    browser = p.chromium.launch()

    for label, width, height, mobile in (
        ("desktop-1280x720", 1280, 720, False),
        ("desktop-1440x900", 1440, 900, False),
        ("iphone-390x844", 390, 844, True),
        ("small-320x568", 320, 568, True),
    ):
        context = browser.new_context(
            viewport={"width": width, "height": height},
            is_mobile=mobile,
            has_touch=mobile,
        )
        page = context.new_page()
        errors = []
        console_errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on(
            "console",
            lambda msg: console_errors.append(msg.text) if msg.type == "error" else None,
        )

        page.goto(BASE + "?tv=now", wait_until="domcontentloaded", timeout=30000)
        page.wait_for_timeout(4500)

        print("\n==", label, "open ==")
        print(dump(page))

        if mobile:
            page.tap("#tvSkip")
        else:
            page.click("#tvSkip")
        page.wait_for_timeout(600)
        print(label, "after close:", dump(page))

        if label == "desktop-1440x900":
            page.screenshot(path="preview/tv-overlay-desktop.png")
        if label == "iphone-390x844":
            page.screenshot(path="preview/tv-overlay-mobile.png")

        print(label, "page errors:", errors or "none")
        print(label, "console errors:", console_errors or "none")
        context.close()

    # default: overlay must not appear immediately
    context = browser.new_context(viewport={"width": 1280, "height": 720})
    page = context.new_page()
    page.goto(BASE, wait_until="domcontentloaded", timeout=30000)
    page.wait_for_timeout(2500)
    print("\n== default 2.5s ==")
    print(dump(page))
    context.close()

    # ?tv=off: overlay must not appear
    context = browser.new_context(viewport={"width": 1280, "height": 720})
    page = context.new_page()
    page.goto(BASE + "?tv=off", wait_until="domcontentloaded", timeout=30000)
    page.wait_for_timeout(1500)
    print("\n== tv=off ==")
    print(dump(page))
    context.close()

    browser.close()
