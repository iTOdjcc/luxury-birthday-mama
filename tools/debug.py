from playwright.sync_api import sync_playwright
import numpy as np
from PIL import Image

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1440, "height": 900})
    pg.goto("http://127.0.0.1:8765/", wait_until="domcontentloaded", timeout=20000)
    pg.wait_for_timeout(4000)
    print(pg.evaluate("""() => {
        const line = document.querySelector('#invitation .mask .line');
        const reveal = document.querySelector('#invitation [data-reveal]');
        return {
            ready: document.readyState,
            htmlClass: document.documentElement.className,
            gsap: typeof window.gsap,
            ScrollTrigger: typeof window.ScrollTrigger,
            lineStyle: line.getAttribute('style'),
            lineComputed: getComputedStyle(line).transform,
            revealStyle: reveal.getAttribute('style'),
            revealComputed: getComputedStyle(reveal).opacity,
            yPercent: window.gsap.getProperty(line, 'yPercent'),
            y: window.gsap.getProperty(line, 'y'),
            lineTweens: window.gsap.getTweensOf(line).map(t => ({
                progress: t.progress(), active: t.isActive(), paused: t.paused(),
                time: t.time(), duration: t.duration(), start: t.startTime(),
                parentProgress: t.parent ? t.parent.progress() : null,
                parentPaused: t.parent ? t.parent.paused() : null
            })),
            timelines: window.gsap.globalTimeline.getChildren(false, false, true).map(t => ({
                p: t.progress(), dur: t.duration(), paused: t.paused(), delay: t.delay()
            }))
        };
    }"""))
    pg.screenshot(path="preview/debug-before.png")
    pg.evaluate("window.gsap.set('#invitation .mask .line', {yPercent:0, y:0})")
    pg.wait_for_timeout(400)
    print(pg.evaluate("""() => {
        const line = document.querySelector('#invitation .mask .line');
        return {style: line.getAttribute('style'), transform: getComputedStyle(line).transform,
                rect: line.getBoundingClientRect().toJSON()};
    }"""))
    pg.screenshot(path="preview/debug-after.png")
    b.close()

for name in ("debug-before", "debug-after"):
    img = np.asarray(Image.open(f"preview/{name}.png").convert("RGB")).astype(np.float32)
    crop = img[240:640, 300:1150]
    lum = crop.mean(axis=2)
    print(name, "avg", round(float(lum.mean()), 2), "bright%", round(float((lum > 90).mean() * 100), 2),
          "gold%", round(float(((crop[:, :, 0] > crop[:, :, 2] + 12) & (crop[:, :, 0] > 80)).mean() * 100), 2))
