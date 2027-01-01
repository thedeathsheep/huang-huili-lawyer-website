(() => {
  'use strict';

  const TAU = Math.PI * 2;
  const INK = '19, 36, 70';
  const PALE = '238, 242, 248';
  const calm = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const narrow = window.matchMedia('(max-width: 760px)');

  const header = document.querySelector('.site-header');
  const toggle = document.querySelector('.menu-toggle');
  const nav = document.querySelector('#primaryNav');
  const hero = document.querySelector('.hero');
  const contact = document.querySelector('#contact');
  const mobileCall = document.querySelector('.mobile-call');

  // 手机目录
  function setMenu(open) {
    header.classList.toggle('is-open', open);
    toggle.setAttribute('aria-expanded', String(open));
    toggle.textContent = open ? '关闭' : '目录';
    document.body.style.overflow = open ? 'hidden' : '';
  }

  toggle.addEventListener('click', () => setMenu(!header.classList.contains('is-open')));
  nav.addEventListener('click', (event) => {
    if (event.target.closest('a')) setMenu(false);
  });
  document.addEventListener('keydown', (event) => {
    if (event.key === 'Escape' && header.classList.contains('is-open')) {
      setMenu(false);
      toggle.focus();
    }
  });

  // 机刻花纹：沿椭圆起伏的正弦线，逐条错开相位
  function fit(canvas) {
    const ratio = Math.min(window.devicePixelRatio || 1, 2.5);
    const width = canvas.clientWidth;
    const height = canvas.clientHeight;
    canvas.width = Math.round(width * ratio);
    canvas.height = Math.round(height * ratio);
    const ctx = canvas.getContext('2d');
    ctx.setTransform(ratio, 0, 0, ratio, 0, 0);
    return { ctx, width, height };
  }

  function wave(ctx, o, rx, ry, amp, lobes, phase, swell) {
    const steps = 720;
    ctx.beginPath();
    for (let i = 0; i <= steps; i += 1) {
      const t = (i / steps) * TAU;
      const k = amp * Math.sin(lobes * t + phase) * (1 + swell * Math.cos(4 * t));
      const x = o.x + Math.cos(t) * (rx + k);
      const y = o.y + Math.sin(t) * (ry + k);
      if (i) ctx.lineTo(x, y);
      else ctx.moveTo(x, y);
    }
    ctx.stroke();
  }

  function field(ctx, o, color, strength, count) {
    for (let k = 0; k < count; k += 1) {
      ctx.strokeStyle = `rgba(${color}, ${strength * Math.pow(1 - k / (count + 2), 1.1)})`;
      const reach = (104 + k * 7.5) * o.s;
      wave(ctx, o, o.rx + reach, o.ry + reach, (20 + k * 0.5) * o.s, 12, k * 0.145, 0.5);
    }
  }

  function frame(ctx, o, spread) {
    const count = narrow.matches ? 16 : 30;
    ctx.strokeStyle = `rgba(${INK}, 0.62)`;
    for (let k = 0; k < count; k += 1) {
      wave(ctx, o, o.rx + 40 * o.s, o.ry + 40 * o.s, 24 * o.s, 24, (k / count) * TAU * spread, 0);
    }
    ctx.strokeStyle = `rgb(${INK})`;
    ctx.lineWidth = narrow.matches ? 1.2 : 2;
    wave(ctx, o, o.rx + 4 * o.s, o.ry + 4 * o.s, 0, 0, 0, 0);
    ctx.lineWidth = 0.6;
    wave(ctx, o, o.rx + 11 * o.s, o.ry + 11 * o.s, 0, 0, 0, 0);
  }

  let heroRun = 0;

  function drawHero(animate) {
    const canvas = hero.querySelector('.guilloche');
    const { ctx, width, height } = fit(canvas);
    const box = hero.getBoundingClientRect();
    const oval = hero.querySelector('.oval').getBoundingClientRect();
    const o = {
      x: oval.left - box.left + oval.width / 2,
      y: oval.top - box.top + oval.height / 2,
      rx: oval.width / 2,
      ry: oval.height / 2,
      s: narrow.matches ? Math.max(oval.width / 500, 0.56) : oval.width / 500,
    };

    const back = document.createElement('canvas');
    back.width = canvas.width;
    back.height = canvas.height;
    const backCtx = back.getContext('2d');
    backCtx.scale(canvas.width / width, canvas.height / height);
    backCtx.lineWidth = 0.6;
    field(backCtx, o, INK, narrow.matches ? 0.26 : 0.34, narrow.matches ? 20 : 44);

    const run = (heroRun += 1);
    const paint = (spread) => {
      ctx.clearRect(0, 0, width, height);
      ctx.drawImage(back, 0, 0, width, height);
      ctx.lineWidth = narrow.matches ? 0.5 : 0.55;
      frame(ctx, o, spread);
    };

    if (!animate || calm) {
      paint(1);
      return;
    }
    const start = performance.now();
    const step = (now) => {
      if (run !== heroRun) return;
      const p = Math.min((now - start) / 1500, 1);
      paint(1 - Math.pow(1 - p, 3));
      if (p < 1) window.requestAnimationFrame(step);
    };
    window.requestAnimationFrame(step);
  }

  function drawBand() {
    const { ctx, width, height } = fit(document.querySelector('.band'));
    const lobes = Math.round(width / 48);
    ctx.strokeStyle = `rgba(${INK}, 0.7)`;
    ctx.lineWidth = 0.6;
    for (let k = 0; k < 14; k += 1) {
      ctx.beginPath();
      for (let x = 0; x <= width; x += 1.5) {
        const t = (x / width) * TAU;
        const y = height / 2 + height * 0.44 * Math.sin(t * lobes + (k / 14) * TAU) * Math.cos((t * lobes) / 3 + k * 0.05);
        if (x) ctx.lineTo(x, y);
        else ctx.moveTo(x, y);
      }
      ctx.stroke();
    }
  }

  function drawContact() {
    const { ctx, width, height } = fit(document.querySelector('.contact-lines'));
    const s = narrow.matches ? 0.7 : 1.1;
    ctx.lineWidth = 0.6;
    field(ctx, { x: width * 0.94, y: height * 0.3, rx: 40 * s, ry: 110 * s, s }, PALE, 0.34, narrow.matches ? 30 : 48);
  }

  function drawAll(animate) {
    drawHero(animate);
    drawBand();
    drawContact();
  }

  drawAll(true);

  // 手机地址栏收放只改变高度，不重画
  let lastWidth = window.innerWidth;
  let timer = 0;
  window.addEventListener('resize', () => {
    if (narrow.matches && window.innerWidth === lastWidth) return;
    lastWidth = window.innerWidth;
    window.clearTimeout(timer);
    timer = window.setTimeout(() => drawAll(false), 120);
  });
  if (document.fonts && document.fonts.ready) {
    document.fonts.ready.then(() => drawAll(!calm));
  }

  // 页头与当前章节
  const links = Array.from(nav.querySelectorAll('a[href^="#"]'));
  const targets = links.map((link) => document.querySelector(link.getAttribute('href')));
  let queued = false;

  function update() {
    queued = false;
    header.classList.toggle('is-past', hero.getBoundingClientRect().bottom < 64);
    mobileCall.classList.toggle('is-away', contact.getBoundingClientRect().top < window.innerHeight * 0.72);
    let current = -1;
    targets.forEach((target, index) => {
      if (target.getBoundingClientRect().top < window.innerHeight * 0.4) current = index;
    });
    links.forEach((link, index) => {
      if (index === current) link.setAttribute('aria-current', 'true');
      else link.removeAttribute('aria-current');
    });
  }

  window.addEventListener('scroll', () => {
    if (queued) return;
    queued = true;
    window.requestAnimationFrame(update);
  }, { passive: true });
  update();

  document.querySelectorAll('[data-current-year]').forEach((element) => {
    element.textContent = String(new Date().getFullYear());
  });
})();
