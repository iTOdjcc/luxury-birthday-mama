/* =========================================================
   Навигация, переход между экранами и музыка
   ========================================================= */
(() => {
  'use strict';

  const $ = (id) => document.getElementById(id);
  const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)');

  const birthday = $('birthday');
  const letter = $('letter');

  /* ---------- Поэкранная навигация (только по кнопкам) ---------- */
  const sections = document.querySelectorAll('.section');

  function showSection(id) {
    sections.forEach((sec) => sec.classList.remove('is-active'));
    const target = document.getElementById(id);
    if (target) {
      target.classList.add('is-active');
      if (typeof window.revealSection === 'function') {
        window.revealSection(id);
      }
    }
  }

  /* ---------- Музыка ---------- */
  const audio = $('bgMusic');
  const sound = $('sound');
  const toggle = $('soundToggle');
  const range = $('volume');
  const VOLUME_KEY = 'luxury-birthday-volume';
  let available = Boolean(audio && toggle);
  let volume = 0.4;

  function readVolume() {
    try {
      const saved = parseFloat(window.localStorage.getItem(VOLUME_KEY));
      if (!Number.isNaN(saved)) volume = Math.min(1, Math.max(0, saved));
    } catch (_) {
      /* localStorage может быть недоступен */
    }
  }

  function saveVolume(value) {
    try {
      window.localStorage.setItem(VOLUME_KEY, String(value));
    } catch (_) {
      /* тихо игнорируем */
    }
  }

  function setPlayingUI(isPlaying) {
    if (!sound || !toggle) return;

    sound.classList.toggle('is-playing', isPlaying);
    toggle.setAttribute('aria-pressed', String(isPlaying));
    toggle.setAttribute('aria-label', isPlaying ? 'Поставить музыку на паузу' : 'Включить музыку');
    toggle.setAttribute('title', isPlaying ? 'Пауза' : 'Включить музыку');
  }

  function markUnavailable() {
    available = false;
    if (!sound || !toggle) return;

    sound.classList.add('is-unavailable');
    toggle.disabled = true;
    toggle.setAttribute('aria-label', 'Музыка недоступна');
    toggle.setAttribute('title', 'Музыка недоступна');
  }

  function startMusic() {
    if (!audio || !available) return Promise.resolve(false);

    if (!audio.paused) {
      return Promise.resolve(true);
    }

    return audio.play()
      .then(() => true)
      .catch((error) => {
        /* Без жеста пользователя браузер может отклонить запуск — это нормально */
        if (error && error.name === 'NotSupportedError') markUnavailable();
        return false;
      });
  }

  function isVolumeSupported(target) {
    return Math.abs(audio.volume - target) < 0.02;
  }

  function initMusic() {
    if (!audio || !range || !toggle || !sound) {
      markUnavailable();
      return;
    }

    readVolume();

    try {
      audio.volume = volume;
    } catch (_) {
      /* iOS: громкость управляется только устройством */
    }
    range.value = String(volume);

    setPlayingUI(false);

    audio.addEventListener('play', () => setPlayingUI(true));
    audio.addEventListener('pause', () => setPlayingUI(false));
    audio.addEventListener('error', markUnavailable);

    toggle.addEventListener('click', () => {
      if (!available) return;
      if (audio.paused) startMusic();
      else audio.pause();
    });

    range.addEventListener('input', () => {
      const value = Math.min(1, Math.max(0, parseFloat(range.value) || 0));

      try {
        audio.volume = value;
      } catch (_) {
        /* см. ниже */
      }

      volume = value;
      saveVolume(value);

      if (value > 0 && !isVolumeSupported(value)) {
        /* iOS не позволяет менять громкость из JS */
        range.disabled = true;
        range.setAttribute('title', 'Громкость регулируется кнопками устройства');
      }
    });

    if (!audio.paused) setPlayingUI(true);

    /* iOS не даёт менять громкость из JavaScript */
    if (volume > 0 && !isVolumeSupported(volume)) {
      range.disabled = true;
      range.setAttribute('title', 'Громкость регулируется кнопками устройства');
    }
  }

  /* ---------- Кнопка «Открыть поздравление» ---------- */
  const openBtn = $('openBtn');
  const veil = $('veil');

  if (openBtn) {
    openBtn.addEventListener('click', () => {
      startMusic();

      const proceed = () => showSection('birthday');

      if (reduceMotion.matches || !veil) {
        proceed();
        return;
      }

      veil.classList.add('is-on');
      window.setTimeout(() => {
        proceed();
        window.setTimeout(() => veil.classList.remove('is-on'), 160);
      }, 330);
    });
  }

  /* ---------- Кнопка «Далее》 ---------- */
  const nextBtn = $('nextBtn');

  const goToLetter = (event) => {
    if (event) event.preventDefault();
    showSection('letter');
  };

  if (nextBtn) nextBtn.addEventListener('click', goToLetter);

  /* ---------- ТВ-сюрприз: YouTube с песней ---------- */
  const TV = {
    delay: 60 * 1000,
    videoId: 'vNCDAvLxy_Y',
    watchUrl: 'https://www.youtube.com/watch?v=vNCDAvLxy_Y'
  };

  const tv = $('tvMode');
  const tvClose = $('tvClose');
  const tvSkip = $('tvSkip');
  const tvPlay = $('tvPlay');
  const tvYoutubeLink = $('tvYoutubeLink');
  const tvStage = $('tvStage');
  const main = document.querySelector('main');
  const soundBox = $('sound');

  let tvQuery = null;
  try {
    tvQuery = new URLSearchParams(window.location.search).get('tv');
  } catch (_) {
    /* очень старые браузеры — просто игнорируем параметр */
  }

  const tvDisabled = tvQuery === 'off';
  const tvDelay = tvQuery === 'now' ? 700 : TV.delay;

  let tvPlayer = null;
  let tvApiLoading = false;
  let tvFallbackShown = false;
  let tvIsOpen = false;
  let tvLastFocus = null;

  function focusElement(el) {
    if (!el) return;
    try {
      el.focus({ preventScroll: true });
    } catch (_) {
      try { el.focus(); } catch (_) {}
    }
  }

  function setPageInert(isInert) {
    [main, soundBox].forEach((el) => {
      if (!el) return;
      if (isInert) el.setAttribute('inert', '');
      else el.removeAttribute('inert');
    });
  }

  function tvFocusable() {
    if (!tv) return [];
    return Array.from(tv.querySelectorAll('button:not([disabled]), a[href]'))
      .filter((el) => el.offsetParent !== null);
  }

  function tvEmbedUrl() {
    return 'https://www.youtube.com/embed/' + TV.videoId + '?autoplay=1&rel=0&playsinline=1';
  }

  function focusTvControl() {
    if (!tvIsOpen) return;
    if (tv.classList.contains('is-playing')) focusElement(tvClose);
    else focusElement(tvPlay);
  }

  function showTvPlay() {
    if (tv) tv.classList.remove('is-playing');
  }

  function hideTvPlay() {
    if (tv) tv.classList.add('is-playing');
    if (document.activeElement === tvPlay && tvClose) focusElement(tvClose);
  }

  function showTvFallback() {
    if (!tvStage || tvFallbackShown) return;

    tvFallbackShown = true;
    tvStage.innerHTML = '';

    const frame = document.createElement('iframe');
    frame.className = 'tv__frame';
    frame.src = tvEmbedUrl();
    frame.title = 'Песня «С днём рождения» на YouTube';
    frame.allow = 'accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share';
    frame.allowFullscreen = true;
    frame.referrerPolicy = 'strict-origin-when-cross-origin';
    tvStage.appendChild(frame);

    if (tv) tv.classList.add('is-playing');
  }

  function createYouTubePlayer() {
    if (!tvIsOpen || tvPlayer || tvFallbackShown) return;
    if (!window.YT || typeof window.YT.Player !== 'function') return;

    tvPlayer = new window.YT.Player('ytPlayer', {
      videoId: TV.videoId,
      playerVars: {
        autoplay: 1,
        rel: 0,
        playsinline: 1,
        modestbranding: 1,
        controls: 1,
        enablejsapi: 1
      },
      events: {
        onReady: (event) => {
          if (!tvIsOpen) return;
          try { event.target.playVideo(); } catch (_) {}
          window.setTimeout(focusTvControl, 900);
        },
        onStateChange: (event) => {
          if (event.data === 1) hideTvPlay();
          else if (event.data === 2 || event.data === 0) showTvPlay();
        },
        onError: showTvFallback
      }
    });
  }

  function loadYouTubeApi() {
    if (tvPlayer || tvApiLoading || tvFallbackShown) return;

    if (window.YT && typeof window.YT.Player === 'function') {
      createYouTubePlayer();
      return;
    }

    tvApiLoading = true;

    const previousReady = window.onYouTubeIframeAPIReady;
    window.onYouTubeIframeAPIReady = function () {
      if (typeof previousReady === 'function') previousReady();
      createYouTubePlayer();
    };

    const script = document.createElement('script');
    script.src = 'https://www.youtube.com/iframe_api';
    script.async = true;
    script.onerror = showTvFallback;
    document.head.appendChild(script);

    window.setTimeout(() => {
      if (tvIsOpen && !tvPlayer) showTvFallback();
    }, 8000);
  }

  function openTvMode() {
    if (!tv || tvIsOpen) return;

    tvIsOpen = true;
    tvLastFocus = document.activeElement;

    tv.classList.add('is-open');
    tv.setAttribute('aria-hidden', 'false');
    document.body.classList.add('tv-open');
    setPageInert(true);

    if (audio && !audio.paused) audio.pause();
    if (tvYoutubeLink) tvYoutubeLink.href = TV.watchUrl;

    if (tvFallbackShown) {
      const frame = tvStage && tvStage.querySelector('iframe.tv__frame');
      if (frame) {
        frame.src = tvEmbedUrl();
        if (tv) tv.classList.add('is-playing');
      }
    } else if (tvPlayer && typeof tvPlayer.playVideo === 'function') {
      try { tvPlayer.playVideo(); } catch (_) {}
    } else {
      loadYouTubeApi();
    }

    window.setTimeout(focusTvControl, 140);
    window.setTimeout(() => {
      if (!tvIsOpen) return;
      const active = document.activeElement;
      if (!active || active === document.body || active === document.documentElement) {
        focusTvControl();
      }
    }, 1600);
  }

  function closeTvMode() {
    if (!tv || !tvIsOpen) return;

    tvIsOpen = false;
    tv.classList.remove('is-open');
    tv.setAttribute('aria-hidden', 'true');
    document.body.classList.remove('tv-open');
    setPageInert(false);

    if (tvPlayer && typeof tvPlayer.pauseVideo === 'function') {
      try { tvPlayer.pauseVideo(); } catch (_) {}
    }

    if (tvFallbackShown && tvStage) {
      const frame = tvStage.querySelector('iframe.tv__frame');
      if (frame) frame.src = 'about:blank';
    }

    if (!tvPlayer) tvApiLoading = false;

    const target = tvLastFocus && document.contains(tvLastFocus) ? tvLastFocus : openBtn;
    focusElement(target);
  }

  if (tv) {
    if (tvClose) tvClose.addEventListener('click', closeTvMode);
    if (tvSkip) tvSkip.addEventListener('click', closeTvMode);

    tv.addEventListener('click', (event) => {
      if (event.target === tv || (event.target.classList && event.target.classList.contains('tv__backdrop'))) {
        closeTvMode();
      }
    });

    if (tvPlay) {
      tvPlay.addEventListener('click', () => {
        if (tvPlayer && typeof tvPlayer.playVideo === 'function') {
          try { tvPlayer.playVideo(); } catch (_) {}
          showTvPlay();
        } else {
          showTvFallback();
        }
      });
    }

    tv.addEventListener('keydown', (event) => {
      if (!tvIsOpen) return;

      if (event.key === 'Escape') {
        event.preventDefault();
        closeTvMode();
        return;
      }

      if (event.key !== 'Tab') return;

      const items = tvFocusable();
      if (!items.length) return;

      const first = items[0];
      const last = items[items.length - 1];

      if (event.shiftKey && document.activeElement === first) {
        event.preventDefault();
        focusElement(last);
      } else if (!event.shiftKey && document.activeElement === last) {
        event.preventDefault();
        focusElement(first);
      }
    });

    if (!tvDisabled) {
      window.setTimeout(openTvMode, tvDelay);
    }
  }

  initMusic();

  /* ---------- Пауза музыки при уходе со вкладки ---------- */
  document.addEventListener('visibilitychange', () => {
    if (!audio || !available) return;
    if (document.hidden) {
      audio.pause();
    }
    /* При возвращении не автовоспроизводим — пусть пользователь сам нажмёт кнопку */
  });
})();
