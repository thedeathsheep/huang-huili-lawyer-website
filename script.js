(() => {
  'use strict';

  // 目录（窄屏）
  const toggle = document.querySelector('.menu-toggle');
  const nav = document.querySelector('#primaryNav');

  function setMenu(open) {
    nav.classList.toggle('is-open', open);
    toggle.setAttribute('aria-expanded', String(open));
    toggle.textContent = open ? '收起' : '目录';
  }

  toggle.addEventListener('click', () => {
    setMenu(toggle.getAttribute('aria-expanded') !== 'true');
  });

  nav.addEventListener('click', (event) => {
    if (event.target.closest('a')) setMenu(false);
  });

  document.addEventListener('keydown', (event) => {
    if (event.key !== 'Escape' || toggle.getAttribute('aria-expanded') !== 'true') return;
    setMenu(false);
    toggle.focus();
  });

  // 证据目录：选一件要证明的事，划出对应的材料
  const evidence = document.querySelector('[data-evidence]');
  const factButtons = Array.from(evidence.querySelectorAll('[data-fact]'));
  const rows = Array.from(evidence.querySelectorAll('[data-proves]'));
  const count = evidence.querySelector('[data-evidence-count]');

  function showFact(fact) {
    let matched = 0;
    rows.forEach((row) => {
      const lit = row.dataset.proves.split(' ').includes(fact);
      if (lit) matched += 1;
      row.classList.toggle('is-lit', lit);
      row.classList.toggle('is-dim', !lit);
    });
    factButtons.forEach((button) => {
      button.setAttribute('aria-pressed', String(button.dataset.fact === fact));
    });
    count.textContent = `${rows.length} 份材料里，有 ${matched} 份能说明这一点。`;
  }

  factButtons.forEach((button) => {
    button.addEventListener('click', () => {
      showFact(button.dataset.fact);
      // 窄屏时表格在选项下方，确保划线的过程看得见
      const table = evidence.querySelector('table').getBoundingClientRect();
      if (table.bottom > window.innerHeight && table.top > button.getBoundingClientRect().bottom) {
        button.parentElement.scrollIntoView();
      }
    });
  });

  if ('IntersectionObserver' in window) {
    const firstLook = new IntersectionObserver((entries) => {
      if (!entries.some((entry) => entry.isIntersecting)) return;
      firstLook.disconnect();
      if (!count.textContent) showFact('relation');
    }, { threshold: 0.35 });
    firstLook.observe(evidence.querySelector('table'));
  } else {
    showFact('relation');
  }

  // 当前章节与手机底部电话栏
  const links = Array.from(nav.querySelectorAll('a[href^="#"]'));
  const sections = links.map((link) => document.querySelector(link.getAttribute('href')));
  const hero = document.querySelector('.hero');
  const contact = document.querySelector('#contact');
  const mobileCall = document.querySelector('.mobile-call');
  let frame = null;

  function update() {
    frame = null;
    const line = window.innerHeight * 0.4;
    let current = -1;
    sections.forEach((section, index) => {
      if (section.getBoundingClientRect().top <= line) current = index;
    });
    links.forEach((link, index) => {
      if (index === current) link.setAttribute('aria-current', 'true');
      else link.removeAttribute('aria-current');
    });

    const pastHero = hero.getBoundingClientRect().bottom < 80;
    const atContact = contact.getBoundingClientRect().top < window.innerHeight * 0.7;
    mobileCall.classList.toggle('is-visible', pastHero && !atContact);
  }

  function requestUpdate() {
    if (frame === null) frame = window.requestAnimationFrame(update);
  }

  window.addEventListener('scroll', requestUpdate, { passive: true });
  window.addEventListener('resize', requestUpdate, { passive: true });
  update();

  document.querySelectorAll('[data-current-year]').forEach((element) => {
    element.textContent = String(new Date().getFullYear());
  });
})();
