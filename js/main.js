/* Small enhancements only: project filter, mobile menu, back-to-top button, copy email and phone.
   The page works fully without this file. */
(function () {
  'use strict';

  var reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ---------- Project filter ---------- */
  var filters = document.getElementById('filters');
  var cards = Array.prototype.slice.call(document.querySelectorAll('#cards .card'));
  var status = document.getElementById('filter-status');

  if (filters && cards.length) {
    filters.hidden = false;
    var buttons = Array.prototype.slice.call(filters.querySelectorAll('button'));

    function applyFilter(value) {
      buttons.forEach(function (b) {
        b.setAttribute('aria-pressed', b.getAttribute('data-filter') === value ? 'true' : 'false');
      });
      var matches = cards.filter(function (c) {
        return value === 'all' || c.getAttribute('data-tags').split(' ').indexOf(value) > -1;
      });

      function swap() {
        cards.forEach(function (c) { c.hidden = matches.indexOf(c) === -1; });
        /* Reading offsetHeight makes the browser lay out the newly shown cards at opacity 0
           first, so removing the class fades them in (no animation-frame timing needed). */
        void document.getElementById('cards').offsetHeight;
        cards.forEach(function (c) { c.classList.remove('is-fading'); });
      }

      if (reduceMotion) {
        swap();
      } else {
        cards.forEach(function (c) { if (!c.hidden) c.classList.add('is-fading'); });
        matches.forEach(function (c) { c.classList.add('is-fading'); });
        setTimeout(swap, 150);
      }
      status.textContent = 'Showing ' + matches.length + (matches.length === 1 ? ' project' : ' projects');
    }

    buttons.forEach(function (b) {
      b.addEventListener('click', function () { applyFilter(b.getAttribute('data-filter')); });
    });
  }

  /* ---------- Mobile menu ---------- */
  var menuBtn = document.querySelector('.menu-btn');
  var nav = document.getElementById('site-nav');

  if (menuBtn && nav) {
    function setOpen(open) {
      menuBtn.setAttribute('aria-expanded', open ? 'true' : 'false');
      menuBtn.textContent = open ? 'Close' : 'Menu';
      nav.classList.toggle('is-open', open);
    }
    menuBtn.addEventListener('click', function () {
      setOpen(menuBtn.getAttribute('aria-expanded') !== 'true');
    });
    nav.addEventListener('click', function (e) {
      if (e.target.closest('a')) setOpen(false);
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && menuBtn.getAttribute('aria-expanded') === 'true') {
        setOpen(false);
        menuBtn.focus();
      }
    });
  }

  /* ---------- Back-to-top button ---------- */
  var toTop = document.querySelector('.to-top');

  if (toTop) {
    var ticking = false;
    function onScroll() {
      toTop.classList.toggle('is-visible', window.scrollY > 400);
      ticking = false;
    }
    window.addEventListener('scroll', function () {
      if (!ticking) { ticking = true; requestAnimationFrame(onScroll); }
    }, { passive: true });
    onScroll();

    toTop.addEventListener('click', function (e) {
      e.preventDefault();
      window.scrollTo({ top: 0, behavior: reduceMotion ? 'auto' : 'smooth' });
      if (history.replaceState) history.replaceState(null, '', location.pathname + location.search);
      /* Move keyboard focus back to the start of the page without a second jump */
      var brand = document.querySelector('.brand');
      if (brand) brand.focus({ preventScroll: true });
    });
  }

  /* ---------- Copy email and phone ---------- */
  function copyText(text) {
    if (navigator.clipboard && window.isSecureContext) {
      return navigator.clipboard.writeText(text).catch(function () { return fallbackCopy(text); });
    }
    return fallbackCopy(text);
  }
  function fallbackCopy(text) {
    return new Promise(function (resolve, reject) {
      var ta = document.createElement('textarea');
      ta.value = text;
      ta.setAttribute('readonly', '');
      ta.style.position = 'fixed';
      ta.style.top = '0';
      ta.style.opacity = '0';
      document.body.appendChild(ta);
      ta.select();
      var ok = false;
      try { ok = document.execCommand('copy'); } catch (err) { ok = false; }
      document.body.removeChild(ta);
      if (ok) { resolve(); } else { reject(); }
    });
  }

  Array.prototype.forEach.call(document.querySelectorAll('.copy-btn'), function (btn) {
    var timer;
    btn.hidden = false;
    btn.addEventListener('click', function () {
      copyText(btn.getAttribute('data-copy')).then(function () {
        btn.textContent = 'Copied';
        clearTimeout(timer);
        timer = setTimeout(function () { btn.textContent = 'Copy'; }, 1500);
      }, function () {});
    });
  });
})();
