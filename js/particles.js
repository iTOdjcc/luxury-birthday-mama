/* =========================================================
   Золотые частицы — Canvas 2D, без сотен DOM-элементов
   ========================================================= */
(() => {
  'use strict';

  const canvas = document.getElementById('particles');
  if (!canvas) return;

  const ctx = canvas.getContext('2d');
  if (!ctx) return;

  const motionQuery = window.matchMedia('(prefers-reduced-motion: reduce)');
  const rand = (min, max) => min + Math.random() * (max - min);

  let width = 0;
  let height = 0;
  let dpr = 1;
  let particles = [];
  let sprite = null;
  let raf = 0;
  let running = false;
  let lastTime = 0;
  let resizeRaf = 0;

  /* Мягкая золотая точка рисуется один раз в offscreen-canvas */
  function makeSprite() {
    const size = 64;
    const layer = document.createElement('canvas');
    layer.width = size;
    layer.height = size;

    const lctx = layer.getContext('2d');
    const gradient = lctx.createRadialGradient(size / 2, size / 2, 0, size / 2, size / 2, size / 2);
    gradient.addColorStop(0, 'rgba(245, 236, 214, 0.95)');
    gradient.addColorStop(0.16, 'rgba(232, 216, 180, 0.75)');
    gradient.addColorStop(0.42, 'rgba(197, 164, 90, 0.26)');
    gradient.addColorStop(1, 'rgba(197, 164, 90, 0)');

    lctx.fillStyle = gradient;
    lctx.fillRect(0, 0, size, size);
    return layer;
  }

  function createParticle(initial) {
    return {
      x: rand(0, width),
      y: initial ? rand(0, height) : height + rand(8, 70),
      radius: rand(0.5, 1.9),
      vx: rand(-4.5, 4.5),
      vy: rand(-16, -5),
      alpha: rand(0.16, 0.65),
      phase: rand(0, Math.PI * 2),
      twinkle: rand(0.25, 0.85),
      sway: rand(3, 14),
      swaySpeed: rand(0.08, 0.3)
    };
  }

  function build() {
    dpr = Math.min(window.devicePixelRatio || 1, 2);
    width = window.innerWidth;
    height = window.innerHeight;

    canvas.width = Math.round(width * dpr);
    canvas.height = Math.round(height * dpr);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

    const max = width < 680 ? 30 : 70;
    const areaCount = Math.round((width * height) / 26000);
    const count = Math.max(14, Math.min(max, areaCount));

    particles = Array.from({ length: count }, () => createParticle(true));
  }

  function draw(dt, time) {
    ctx.clearRect(0, 0, width, height);
    ctx.globalCompositeOperation = 'lighter';

    for (let i = 0; i < particles.length; i += 1) {
      const p = particles[i];

      p.x += p.vx * dt + Math.cos(time * p.swaySpeed + p.phase) * p.sway * dt * 0.6;
      p.y += p.vy * dt;

      if (p.y < -30) {
        p.y = height + rand(10, 50);
        p.x = rand(0, width);
      }
      if (p.x < -24) p.x = width + 24;
      else if (p.x > width + 24) p.x = -24;

      const twinkle = 0.55 + 0.45 * Math.sin(time * p.twinkle + p.phase);
      const alpha = Math.max(0, Math.min(1, p.alpha * twinkle));
      const size = p.radius * 12;

      ctx.globalAlpha = alpha;
      ctx.drawImage(sprite, p.x - size / 2, p.y - size / 2, size, size);
    }

    ctx.globalAlpha = 1;
    ctx.globalCompositeOperation = 'source-over';
  }

  function tick(now) {
    if (!running) return;

    const dt = Math.min((now - lastTime) / 1000, 0.05);
    lastTime = now;

    draw(dt, now / 1000);
    raf = window.requestAnimationFrame(tick);
  }

  function start() {
    if (running || motionQuery.matches) return;
    running = true;
    lastTime = window.performance.now();
    raf = window.requestAnimationFrame(tick);
  }

  function stop() {
    running = false;
    if (raf) {
      window.cancelAnimationFrame(raf);
      raf = 0;
    }
  }

  function renderStill() {
    draw(0, 10);
  }

  function handleResize() {
    if (resizeRaf) return;
    resizeRaf = window.requestAnimationFrame(() => {
      resizeRaf = 0;
      build();
      if (!running) renderStill();
    });
  }

  function handleVisibility() {
    if (document.hidden) {
      stop();
    } else if (!motionQuery.matches) {
      start();
    }
  }

  function handleMotionPreference() {
    if (motionQuery.matches) {
      stop();
      renderStill();
    } else {
      start();
    }
  }

  sprite = makeSprite();
  build();
  renderStill();

  if (!motionQuery.matches) start();

  window.addEventListener('resize', handleResize, { passive: true });
  window.addEventListener('orientationchange', handleResize, { passive: true });
  document.addEventListener('visibilitychange', handleVisibility);

  if (typeof motionQuery.addEventListener === 'function') {
    motionQuery.addEventListener('change', handleMotionPreference);
  } else if (typeof motionQuery.addListener === 'function') {
    motionQuery.addListener(handleMotionPreference);
  }
})();
