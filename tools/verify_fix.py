from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1440, "height": 900})
    pg.goto("http://127.0.0.1:8765/", wait_until="domcontentloaded", timeout=20000)
    pg.wait_for_timeout(3800)
    print("INTRO:", pg.evaluate("""() => {
        const lines = [...document.querySelectorAll('#invitation .mask .line')];
        return lines.map(l => ({style: l.style.transform, y: Math.round(l.getBoundingClientRect().top)}));
    }"""))
    pg.evaluate("document.getElementById('birthday').scrollIntoView({behavior:'instant'})")
    pg.wait_for_timeout(2000)
    print("BIRTHDAY:", pg.evaluate("""() => {
        const lines = [...document.querySelectorAll('#birthday .mask .line')];
        return lines.map(l => ({style: l.style.transform, y: Math.round(l.getBoundingClientRect().top)}));
    }"""))
    pg.evaluate("document.getElementById('letter').scrollIntoView({behavior:'instant'})")
    pg.wait_for_timeout(2000)
    print("LETTER:", pg.evaluate("""() => {
        const lines = [...document.querySelectorAll('#letter .mask .line')];
        return lines.map(l => ({style: l.style.transform, y: Math.round(l.getBoundingClientRect().top)}));
    }"""))
    b.close()
