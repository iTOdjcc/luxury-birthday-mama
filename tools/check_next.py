from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    b = p.chromium.launch()
    for w, h, mobile in ((1440, 900, False), (390, 844, True), (320, 568, True)):
        ctx = b.new_context(
            viewport={"width": w, "height": h},
            is_mobile=mobile,
            has_touch=mobile,
        )
        pg = ctx.new_page()
        errors = []
        pg.on("pageerror", lambda e: errors.append(str(e)))
        pg.goto("http://127.0.0.1:8765/", wait_until="domcontentloaded", timeout=20000)
        pg.wait_for_timeout(2200)
        pg.evaluate("document.getElementById('birthday').scrollIntoView({behavior:'instant'})")
        pg.wait_for_timeout(2200)
        info = pg.evaluate("""() => {
            const btn = document.getElementById('nextBtn');
            const hint = document.getElementById('scrollHint');
            const br = btn.getBoundingClientRect();
            const hr = hint.getBoundingClientRect();
            return {
                btnText: btn.innerText.trim(),
                btnOpacity: getComputedStyle(btn).opacity,
                btnRect: [Math.round(br.top), Math.round(br.bottom), Math.round(br.width)],
                hintRect: [Math.round(hr.top), Math.round(hr.bottom)],
                overlap: br.bottom > hr.top,
                vh: innerHeight,
                overflow: document.documentElement.scrollWidth - document.documentElement.clientWidth
            };
        }""")
        if mobile:
            pg.tap("#nextBtn")
        else:
            pg.click("#nextBtn")
        pg.wait_for_timeout(1900)
        after = pg.evaluate("""() => ({
            scrollY: Math.round(scrollY),
            letterTop: Math.round(document.getElementById('letter').getBoundingClientRect().top),
            focused: document.activeElement.id,
            letterOpacity: getComputedStyle(document.querySelector('.letter')).opacity
        })""")
        print(w, h, info, "->", after, "errors:", errors)
        ctx.close()
    b.close()
