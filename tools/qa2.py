from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:8765/"
errors = []

with sync_playwright() as p:
    browser = p.chromium.launch()

    context = browser.new_context(viewport={"width": 1280, "height": 800})
    page = context.new_page()
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto(BASE, wait_until="networkidle")
    page.wait_for_timeout(2200)

    print("TITLE:", page.title())
    print("REQUIRED TEXTS:", page.evaluate("""() => {
        const text = document.body.innerText;
        return {
            intro: text.includes('Сегодня') && text.includes('особенный') && text.includes('И у меня есть кое-что для тебя...'),
            birthday: text.includes('С днём рождения,') && text.includes('мамочка!'),
            main: text.includes('Ты — самое дорогое, что у меня есть.'),
            sub: text.includes('Пусть каждый новый день приносит тебе счастье, тепло'),
            closing: text.includes('Я очень тебя люблю, мамочка!'),
            sign: text.includes('С любовью,') && text.includes('твой сын'),
            openBtn: document.getElementById('openBtn').innerText.trim()
        };
    }"""))

    # volume control
    print("VOLUME UI:", page.evaluate("""() => {
        const s = document.getElementById('sound').getBoundingClientRect();
        const r = document.getElementById('volume').getBoundingClientRect();
        return {sound: [Math.round(s.left), Math.round(s.top), Math.round(s.width)], range: [Math.round(r.width), Math.round(r.height)], disabled: document.getElementById('volume').disabled};
    }"""))

    page.click("#openBtn")
    page.wait_for_timeout(1800)
    print("AFTER OPEN:", page.evaluate("""() => ({
        scrollY: Math.round(scrollY),
        birthdayTop: Math.round(document.getElementById('birthday').getBoundingClientRect().top),
        paused: document.getElementById('bgMusic').paused,
        time: document.getElementById('bgMusic').currentTime.toFixed(1),
        veil: getComputedStyle(document.getElementById('veil')).opacity,
        titleOpacity: getComputedStyle(document.getElementById('birthdayTitle')).opacity
    })"""))

    # pause / resume
    page.click("#soundToggle")
    page.wait_for_timeout(400)
    print("PAUSED:", page.evaluate("""() => ({paused: document.getElementById('bgMusic').paused, pressed: document.getElementById('soundToggle').getAttribute('aria-pressed')})"""))
    page.click("#soundToggle")
    page.wait_for_timeout(500)
    print("RESUMED:", page.evaluate("""() => ({paused: document.getElementById('bgMusic').paused, pressed: document.getElementById('soundToggle').getAttribute('aria-pressed')})"""))

    # volume
    page.evaluate("""() => {
        const r = document.getElementById('volume');
        r.value = '0.7';
        r.dispatchEvent(new Event('input', {bubbles: true}));
    }""")
    page.wait_for_timeout(200)
    print("VOLUME SET:", page.evaluate("""() => ({volume: document.getElementById('bgMusic').volume, stored: localStorage.getItem('luxury-birthday-volume')})"""))

    # scroll hint
    page.click("#scrollHint")
    page.wait_for_timeout(1800)
    print("AFTER HINT:", page.evaluate("""() => ({
        scrollY: Math.round(scrollY),
        letterTop: Math.round(document.getElementById('letter').getBoundingClientRect().top),
        focused: document.activeElement.id,
        letterOpacity: getComputedStyle(document.querySelector('.letter')).opacity
    })"""))

    # end glow + dim
    page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
    page.wait_for_timeout(1500)
    print("END:", page.evaluate("""() => ({
        glow: getComputedStyle(document.getElementById('endGlow')).opacity,
        dim: getComputedStyle(document.querySelector('.bg__dim')).opacity,
        scrollY: Math.round(scrollY)
    })"""))

    page.screenshot(path="preview/check-end.png")
    context.close()

    # ---- music file missing ----
    context = browser.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
    page = context.new_page()
    page.route("**/background.mp3", lambda route: route.abort())
    page.goto(BASE, wait_until="networkidle")
    page.wait_for_timeout(1800)
    state = page.evaluate("""() => ({
        unavailable: document.getElementById('sound').classList.contains('is-unavailable'),
        disabled: document.getElementById('soundToggle').disabled,
        label: document.getElementById('soundToggle').getAttribute('aria-label'),
        panel: getComputedStyle(document.querySelector('.sound__panel')).display
    })""")
    print("MISSING AUDIO:", state)
    page.tap("#openBtn")
    page.wait_for_timeout(1200)
    print("MISSING AUDIO NAV:", page.evaluate("""() => ({
        scrollY: Math.round(scrollY),
        birthdayTop: Math.round(document.getElementById('birthday').getBoundingClientRect().top)
    })"""))

    page.screenshot(path="preview/check-missing-audio-mobile.png")
    context.close()
    browser.close()

print("PAGE ERRORS:", errors or "none")
