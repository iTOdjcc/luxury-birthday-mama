from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:8765/"

with sync_playwright() as p:
    browser = p.chromium.launch()

    context = browser.new_context(viewport={"width": 1440, "height": 900})
    page = context.new_page()
    page.goto(BASE, wait_until="networkidle")
    page.wait_for_timeout(2600)

    print("FONTS:", page.evaluate("""() => [...document.fonts].map(f => ({
        family: f.family, weight: f.weight, style: f.style, status: f.status
    }))"""))

    print("COMPUTED FONTS:", page.evaluate("""() => {
        const pick = (sel) => {
            const el = document.querySelector(sel);
            const cs = getComputedStyle(el);
            return cs.fontFamily + ' | ' + cs.fontWeight + ' | ' + cs.fontSize;
        };
        return {
            title: pick('.intro__title'),
            lead: pick('.intro__lead'),
            eyebrow: pick('.eyebrow'),
            btn: pick('.btn'),
            birthdayMain: pick('.birthday__main'),
            letterBody: pick('.letter__body p'),
            sign: pick('.letter__sign span')
        };
    }"""))

    print("RECTS INTRO:", page.evaluate("""() => {
        const rect = (sel) => {
            const r = document.querySelector(sel).getBoundingClientRect();
            return {top: Math.round(r.top), bottom: Math.round(r.bottom), left: Math.round(r.left), right: Math.round(r.right)};
        };
        return {
            frame: rect('.frame'),
            intro: rect('.intro'),
            title: rect('.intro__title'),
            btn: rect('.btn'),
            note: rect('.intro__note'),
            vh: innerHeight, vw: innerWidth
        };
    }"""))

    page.evaluate("document.getElementById('birthday').scrollIntoView({behavior:'instant'})")
    page.wait_for_timeout(1800)
    print("RECTS BIRTHDAY:", page.evaluate("""() => {
        const rect = (sel) => {
            const r = document.querySelector(sel).getBoundingClientRect();
            return {top: Math.round(r.top), bottom: Math.round(r.bottom), left: Math.round(r.left), right: Math.round(r.right)};
        };
        const title = document.querySelector('.birthday__title');
        const scrollHint = document.querySelector('.scroll-hint');
        return {
            birthday: rect('.birthday'),
            title: rect('.birthday__title'),
            scrollHint: rect('.scroll-hint'),
            titleText: title.innerText,
            vh: innerHeight,
            hidden: [...document.querySelectorAll('#birthday [data-reveal]')].map(el => getComputedStyle(el).opacity)
        };
    }"""))

    page.evaluate("document.getElementById('letter').scrollIntoView({behavior:'instant'})")
    page.wait_for_timeout(2000)
    print("RECTS LETTER:", page.evaluate("""() => {
        const rect = (sel) => {
            const r = document.querySelector(sel).getBoundingClientRect();
            return {top: Math.round(r.top), bottom: Math.round(r.bottom), left: Math.round(r.left), right: Math.round(r.right), width: Math.round(r.width)};
        };
        return {
            letter: rect('.letter'),
            title: rect('.letter__title'),
            closing: rect('.letter__closing'),
            sign: rect('.letter__sign'),
            hidden: [...document.querySelectorAll('#letter [data-reveal]')].map(el => getComputedStyle(el).opacity),
            overflowX: document.documentElement.scrollWidth - document.documentElement.clientWidth
        };
    }"""))

    page.screenshot(path="preview/check-letter.png")

    context.close()

    # mobile 320 layout
    context = browser.new_context(viewport={"width": 320, "height": 568}, is_mobile=True, has_touch=True)
    page = context.new_page()
    page.goto(BASE, wait_until="networkidle")
    page.wait_for_timeout(2400)
    print("MOBILE 320 INTRO:", page.evaluate("""() => {
        const rect = (sel) => {
            const r = document.querySelector(sel).getBoundingClientRect();
            return {top: Math.round(r.top), bottom: Math.round(r.bottom), left: Math.round(r.left), right: Math.round(r.right)};
        };
        return {
            intro: rect('.intro'),
            title: rect('.intro__title'),
            btn: rect('.btn'),
            note: rect('.intro__note'),
            sound: rect('.sound'),
            overflow: document.documentElement.scrollWidth - document.documentElement.clientWidth
        };
    }"""))
    page.evaluate("document.getElementById('birthday').scrollIntoView({behavior:'instant'})")
    page.wait_for_timeout(1600)
    print("MOBILE 320 BIRTHDAY:", page.evaluate("""() => {
        const rect = (sel) => {
            const r = document.querySelector(sel).getBoundingClientRect();
            return {top: Math.round(r.top), bottom: Math.round(r.bottom), left: Math.round(r.left), right: Math.round(r.right)};
        };
        return {
            birthday: rect('.birthday'),
            title: rect('.birthday__title'),
            hint: rect('.scroll-hint'),
            overflow: document.documentElement.scrollWidth - document.documentElement.clientWidth
        };
    }"""))
    page.evaluate("document.getElementById('letter').scrollIntoView({behavior:'instant'})")
    page.wait_for_timeout(1800)
    print("MOBILE 320 LETTER:", page.evaluate("""() => {
        const rect = (sel) => {
            const r = document.querySelector(sel).getBoundingClientRect();
            return {top: Math.round(r.top), bottom: Math.round(r.bottom), left: Math.round(r.left), right: Math.round(r.right)};
        };
        return {
            letter: rect('.letter'),
            sign: rect('.letter__sign'),
            overflow: document.documentElement.scrollWidth - document.documentElement.clientWidth
        };
    }"""))
    context.close()
    browser.close()
