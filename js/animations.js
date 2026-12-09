/* =========================================================
   GSAP: появление текста и масок (запускается при показе секции)
   ========================================================= */
(() => {
  'use strict';

  const root = document.documentElement;
  const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const gsap = window.gsap;

  /* ---------- Если анимации недоступны или отключены — показываем всё сразу ---------- */
  if (reduceMotion || !gsap) {
    root.classList.add('no-anim');
    document.querySelectorAll('[data-reveal]').forEach((el) => {
      el.style.opacity = '1';
      el.style.transform = 'none';
    });
    document.querySelectorAll('.mask .line').forEach((el) => {
      el.style.transform = 'none';
    });
    return;
  }

  gsap.defaults({ ease: 'power3.out', duration: 1 });

  /* CSS прячет строки через translateY(112%). GSAP читает это как y в px,
     поэтому сразу переводим маски в проценты. */
  gsap.set('.mask .line', { yPercent: 112, y: 0 });

  /* ---------- Анимация показа секции ---------- */
  window.revealSection = (id) => {
    const section = document.getElementById(id);
    if (!section) return;

    const lineEls = section.querySelectorAll('.mask .line');
    const itemEls = section.querySelectorAll('[data-reveal]');

    const tl = gsap.timeline();

    if (lineEls.length) {
      tl.fromTo(lineEls,
        { yPercent: 112 },
        { yPercent: 0, duration: 1.3, stagger: 0.14, ease: 'power4.out' }, 0);
    }

    if (itemEls.length) {
      tl.fromTo(itemEls,
        { opacity: 0, y: 26 },
        { opacity: 1, y: 0, duration: 1, stagger: 0.13, ease: 'power3.out' }, 0.2);
    }

    /* Страховка: если по какой-то причине аменация застряла,
       через 3 секунды принудительно показываем все элементы секции */
    window.setTimeout(() => {
      itemEls.forEach((el) => {
        el.style.opacity = '1';
        el.style.transform = 'none';
      });
    }, 3000);
  };

  /* ---------- Первая секция при загрузке ---------- */
  window.revealSection('invitation');

})();
