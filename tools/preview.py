"""Quick visual + functional check with Playwright."""

from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:8765/"
OUT = Path(__file__).resolve().parent.parent / "preview"
OUT.mkdir(exist_ok=True)

console_errors = []


def attach(page, label):
    page.on("console", lambda msg: console_errors.append((label, msg.type, msg.text))
            if msg.type == "error" else None)
    page.on("pageerror", lambda err: console_errors.append((label, "pageerror", str(err))))


with sync_playwright() as p:
    browser = p.chromium.launch()

    # ---------- desktop ----------
    context = browser.new_context(viewport={"width": 1440, "height": 900})
    page = context.new_page()
    attach(page, "desktop")
    page.goto(BASE, wait_until="networkidle")
    page.wait_for_timeout(2600)

    info = page.evaluate("""() => ({
        fonts: {
            cormorant: document.fonts.check('16px "Cormorant Garamond"'),
            montserrat: document.fonts.check('16px "Montserrat"'),
            cinzel: document.fonts.check('16px "Cinzel"')
        },
        overflow: document.documentElement.scrollWidth - document.documentElement.clientWidth,
        gsap: typeof window.gsap,
        scrollTrigger: typeof window.ScrollTrigger,
        audio: (() => {
            const a = document.getElementById('bgMusic');
            return { readyState: a.readyState, duration: a.duration, error: a.error && a.error.code, paused: a.paused };
        })()
    })""")
    print("DESKTOP INFO:", info)

    page.screenshot(path=str(OUT / "desktop-1-invitation.png"))

    page.click("#openBtn")
    page.wait_for_timeout(2300)

    audio_state = page.evaluate("""() => {
        const a = document.getElementById('bgMusic');
        return {
            paused: a.paused, currentTime: a.currentTime, volume: a.volume,
            pressed: document.getElementById('soundToggle').getAttribute('aria-pressed'),
            scrollY: Math.round(window.scrollY)
        };
    }""")
    print("AUDIO AFTER OPEN:", audio_state)
    page.screenshot(path=str(OUT / "desktop-2-birthday.png"))

    page.evaluate("document.getElementById('letter').scrollIntoView({behavior:'instant'})")
    page.wait_for_timeout(2200)
    page.screenshot(path=str(OUT / "desktop-3-letter.png"))

    page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
    page.wait_for_timeout(1200)
    page.screenshot(path=str(OUT / "desktop-4-letter-end.png"))

    page.screenshot(path=str(OUT / "desktop-5-full.png"), full_page=True)
    context.close()

    # ---------- tablet ----------
    context = browser.new_context(viewport={"width": 834, "height": 1112})
    page = context.new_page()
    attach(page, "tablet")
    page.goto(BASE, wait_until="networkidle")
    page.wait_for_timeout(2400)
    page.screenshot(path=str(OUT / "tablet-1-invitation.png"))
    print("TABLET OVERFLOW:", page.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth"))
    context.close()

    # ---------- mobile ----------
    for width, height, name in ((390, 844, "iphone"), (320, 568, "small")):
        context = browser.new_context(
            viewport={"width": width, "height": height},
            is_mobile=True,
            has_touch=True,
            device_scale_factor=2,
        )
        page = context.new_page()
        attach(page, name)
        page.goto(BASE, wait_until="networkidle")
        page.wait_for_timeout(2400)
        overflow = page.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
        page.screenshot(path=str(OUT / f"{name}-1-invitation.png"))

        page.tap("#openBtn")
        page.wait_for_timeout(2000)
        page.screenshot(path=str(OUT / f"{name}-2-birthday.png"))

        page.evaluate("document.getElementById('letter').scrollIntoView({behavior:'instant'})")
        page.wait_for_timeout(2000)
        page.screenshot(path=str(OUT / f"{name}-3-letter.png"))
        page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        page.wait_for_timeout(900)
        page.screenshot(path=str(OUT / f"{name}-4-letter-end.png"))

        print(f"{name.upper()} OVERFLOW:", overflow)
        context.close()

    # ---------- reduced motion ----------
    context = browser.new_context(
        viewport={"width": 1440, "height": 900},
        reduced_motion="reduce",
    )
    page = context.new_page()
    attach(page, "reduced")
    page.goto(BASE, wait_until="networkidle")
    page.wait_for_timeout(1200)
    visible = page.evaluate("""() => {
        const el = document.querySelector('#invitation [data-reveal]');
        const line = document.querySelector('#invitation .mask .line');
        return {
            revealOpacity: getComputedStyle(el).opacity,
            lineTransform: getComputedStyle(line).transform,
            noAnim: document.documentElement.classList.contains('no-anim')
        };
    }""")
    print("REDUCED MOTION:", visible)
    page.screenshot(path=str(OUT / "reduced-1-invitation.png"))
    context.close()

    browser.close()

print("\nCONSOLE ERRORS:")
if console_errors:
    for item in console_errors:
        print(item)
else:
    print("none")
