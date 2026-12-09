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
