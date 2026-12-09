from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:8765/"

with sync_playwright() as p:
    browser = p.chromium.launch()

    for width, height, mobile in (
        (320, 568, True),
        (390, 844, True),
        (834, 1112, True),
        (1440, 900, False),
    ):
        context = browser.new_context(
            viewport={"width": width, "height": height},
            is_mobile=mobile,
            has_touch=mobile,
        )
        page = context.new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(BASE, wait_until="domcontentloaded", timeout=30000)
        page.wait_for_timeout(2500)

        state = page.evaluate(
            """() => ({
                overflowX: document.documentElement.scrollWidth - document.documentElement.clientWidth,
                tvOpen: document.getElementById('tvMode').classList.contains('is-open'),
                title: document.title,
                texts: {
                    intro: document.body.innerText.includes('Сегодня особенный день'),
                    lead: document.body.innerText.includes('И у меня есть кое-что для тебя...'),
                    birthday: document.body.innerText.includes('С днём рождения, мамочка!'),
                    main: document.body.innerText.includes('Ты — самое дорогое, что у меня есть.'),
                    closing: document.body.innerText.includes('Я очень тебя люблю, мамочка!'),
                    sign: document.body.innerText.includes('твой сын')
                }
            })"""
        )
        print(width, height, state, "errors:", errors or "none")
        context.close()

    context = browser.new_context(
        viewport={"width": 390, "height": 844},
        is_mobile=True,
        has_touch=True,
        reduced_motion="reduce",
    )
    page = context.new_page()
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto(BASE, wait_until="domcontentloaded", timeout=30000)
    page.wait_for_timeout(1500)
    state = page.evaluate(
        """() => ({
            noAnim: document.documentElement.classList.contains('no-anim'),
            revealOpacity: getComputedStyle(document.querySelector('#invitation [data-reveal]')).opacity,
            lineTransform: getComputedStyle(document.querySelector('#invitation .mask .line')).transform,
            overflowX: document.documentElement.scrollWidth - document.documentElement.clientWidth,
            scrollBehavior: getComputedStyle(document.documentElement).scrollBehavior
        })"""
    )
    print("reduced motion:", state, "errors:", errors or "none")
    context.close()

    context = browser.new_context(viewport={"width": 1280, "height": 720})
    page = context.new_page()
    page.goto(BASE + "?tv=now", wait_until="domcontentloaded", timeout=30000)
    page.wait_for_timeout(1500)
    page.click(".tv__backdrop", position={"x": 10, "y": 10})
    page.wait_for_timeout(400)
    print(
        "backdrop close:",
        page.evaluate(
            """() => ({
                open: document.getElementById('tvMode').classList.contains('is-open'),
                ariaHidden: document.getElementById('tvMode').getAttribute('aria-hidden')
            })"""
        ),
    )
    context.close()

    browser.close()
