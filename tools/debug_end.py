from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1280, "height": 800})
    errors = []
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.goto("http://127.0.0.1:8765/", wait_until="domcontentloaded", timeout=30000)
    pg.wait_for_timeout(3000)

    print("before:", pg.evaluate("""() => ({
        scrollY: Math.round(scrollY),
        max: document.documentElement.scrollHeight - innerHeight,
        glow: getComputedStyle(document.getElementById('endGlow')).opacity,
        dim: getComputedStyle(document.querySelector('.bg__dim')).opacity,
        triggers: window.ScrollTrigger ? ScrollTrigger.getAll().map(t => ({trigger: t.trigger && t.trigger.id, start: Math.round(t.start), end: Math.round(t.end), progress: t.progress})) : null
    })"""))

    pg.evaluate("window.scrollTo(0, document.documentElement.scrollHeight)")
    for wait in (300, 1000, 2000, 3000):
        pg.wait_for_timeout(wait if wait == 300 else wait - 0)
        print("wait", wait, pg.evaluate("""() => ({
            scrollY: Math.round(scrollY),
            max: document.documentElement.scrollHeight - innerHeight,
            glow: getComputedStyle(document.getElementById('endGlow')).opacity,
            dim: getComputedStyle(document.querySelector('.bg__dim')).opacity,
            glowStyle: document.getElementById('endGlow').getAttribute('style'),
            dimStyle: document.querySelector('.bg__dim').getAttribute('style'),
            triggers: window.ScrollTrigger ? ScrollTrigger.getAll().map(t => ({trigger: t.trigger && (t.trigger.id || t.trigger.className), start: Math.round(t.start), end: Math.round(t.end), progress: Number(t.progress.toFixed(3))})) : null
        })"""))

    print("errors:", errors or "none")
    b.close()
