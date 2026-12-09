from pathlib import Path
from playwright.sync_api import sync_playwright

url = (Path(__file__).resolve().parent.parent / "index.html").as_uri()
print("URL:", url)

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1280, "height": 800})
    errors = []
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.goto(url, wait_until="domcontentloaded", timeout=20000)
    pg.wait_for_timeout(3500)
    print(pg.evaluate("""() => ({
        gsap: typeof window.gsap,
        lines: [...document.querySelectorAll('#invitation .mask .line')].map(l => getComputedStyle(l).transform),
        audioReady: document.getElementById('bgMusic').readyState,
        audioError: document.getElementById('bgMusic').error && document.getElementById('bgMusic').error.code
    })"""))
    pg.click("#openBtn")
    pg.wait_for_timeout(1600)
    print(pg.evaluate("""() => ({
        paused: document.getElementById('bgMusic').paused,
        scrollY: Math.round(scrollY),
        pressed: document.getElementById('soundToggle').getAttribute('aria-pressed')
    })"""))
    b.close()
print("errors:", errors)
