/* napb: replaces Elementor's nav-menu, popup and load-more scripts */
(function () {
  // mobile/tablet menu toggle + stretched dropdown
  document.querySelectorAll('.elementor-widget-nav-menu .elementor-menu-toggle').forEach(function (t) {
    var w = t.closest('.elementor-widget-nav-menu'), dd = t.nextElementSibling;
    function stretch() {
      if (!w.classList.contains('elementor-nav-menu--stretch') || !dd) return;
      var r = w.getBoundingClientRect();
      dd.style.width = document.documentElement.clientWidth + 'px';
      dd.style.left = (-r.left) + 'px';
      dd.style.top = w.offsetHeight + 'px';
    }
    function toggle() {
      var on = !t.classList.contains('elementor-active');
      t.classList.toggle('elementor-active', on);
      t.setAttribute('aria-expanded', on ? 'true' : 'false');
      if (dd) dd.setAttribute('aria-hidden', on ? 'false' : 'true');
      if (dd) dd.querySelectorAll('a').forEach(function (a) { on ? a.removeAttribute('tabindex') : a.setAttribute('tabindex', '-1'); });
      stretch();
    }
    t.addEventListener('click', toggle);
    t.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); toggle(); } });
    window.addEventListener('resize', stretch);
  });

  // Lead Form popup: opens from "Get In touch" links, 60% scroll down, 30 s inactivity or exit intent (once per page view)
  var pop = document.getElementById('napb-lead');
  if (pop) {
    var shownAuto = false;
    function open() { pop.hidden = false; pop.classList.add('is-open'); document.body.classList.add('napb-popup-open'); }
    function close() { pop.classList.remove('is-open'); pop.hidden = true; document.body.classList.remove('napb-popup-open'); }
    function auto() { if (shownAuto) return; shownAuto = true; open(); }
    document.addEventListener('click', function (e) {
      var a = e.target.closest && e.target.closest('a[href="#napb-lead"], a[href*="elementor-action%3Aaction%3Dpopup"]');
      if (a) { e.preventDefault(); shownAuto = true; open(); }
    });
    pop.querySelector('.napb-popup__close').addEventListener('click', close);
    pop.addEventListener('click', function (e) { if (e.target === pop) close(); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && pop.classList.contains('is-open')) close(); });
    var lastY = window.scrollY;
    window.addEventListener('scroll', function () {
      var y = window.scrollY, h = document.documentElement.scrollHeight - window.innerHeight;
      if (y > lastY && h > 0 && y / h * 100 >= 60) auto();
      lastY = y;
    }, { passive: true });
    var idle; function resetIdle() { clearTimeout(idle); idle = setTimeout(auto, 30000); }
    ['mousemove', 'keydown', 'scroll', 'touchstart', 'click'].forEach(function (ev) { document.addEventListener(ev, resetIdle, { passive: true }); });
    resetIdle();
    document.addEventListener('mouseleave', function (e) { if (e.clientY <= 0) auto(); });
  }

  // Guide archive: infinite scroll
  var anchor = document.querySelector('.e-load-more-anchor');
  if (anchor && 'IntersectionObserver' in window) {
    var widget = anchor.closest('.elementor-widget'), grid = widget.querySelector('.elementor-posts-container'), busy = false;
    var io = new IntersectionObserver(function (en) {
      if (!en[0].isIntersecting || busy) return;
      var page = +anchor.dataset.page, max = +anchor.dataset.maxPage, url = anchor.dataset.nextPage;
      if (page >= max || !url) { io.disconnect(); return; }
      busy = true; widget.classList.add('e-load-more-pagination-loading');
      fetch(url, { credentials: 'same-origin' }).then(function (r) { return r.text(); }).then(function (html) {
        var doc = new DOMParser().parseFromString(html, 'text/html');
        doc.querySelectorAll('.elementor-location-archive .elementor-posts-container > article').forEach(function (a) { grid.appendChild(document.importNode(a, true)); });
        var nxt = doc.querySelector('.e-load-more-anchor');
        anchor.dataset.page = page + 1;
        if (nxt) { anchor.dataset.nextPage = nxt.dataset.nextPage; } else { anchor.dataset.nextPage = ''; io.disconnect(); widget.classList.add('e-load-more-pagination-end'); }
      }).finally(function () { busy = false; widget.classList.remove('e-load-more-pagination-loading'); });
    }, { rootMargin: '200px' });
    io.observe(anchor);
  }
})();

/* custom cursor (was in Elementor custom code) */
(function () {
  var follower = document.querySelector('.cursor-follower');
  if (!follower || window.napbCursor) return;
  window.napbCursor = true;
  var mouseX = 0, mouseY = 0, posX = 0, posY = 0;
  document.addEventListener('mousemove', function (e) { mouseX = e.clientX; mouseY = e.clientY; });
  (function animate() {
    posX += (mouseX - posX) * 0.12; posY += (mouseY - posY) * 0.12;
    follower.style.left = posX + 'px'; follower.style.top = posY + 'px';
    requestAnimationFrame(animate);
  })();
  document.querySelectorAll('a, button').forEach(function (el) {
    el.addEventListener('mouseenter', function () { follower.style.width = '50px'; follower.style.height = '50px'; });
    el.addEventListener('mouseleave', function () { follower.style.width = '20px'; follower.style.height = '20px'; });
  });
})();

/* sub-menus (replaces SmartMenus): hover/focus on desktop, tap to expand in the mobile dropdown */
(function () {
  function show(li, on) {
    var ul = li.querySelector(':scope > ul'); if (!ul) return;
    ul.style.display = on ? 'block' : '';
    var a = li.querySelector(':scope > a'); if (a) { a.classList.toggle('highlighted', on); a.setAttribute('aria-expanded', on ? 'true' : 'false'); }
  }
  document.querySelectorAll('.elementor-nav-menu--main .menu-item-has-children').forEach(function (li) {
    var t;
    li.addEventListener('mouseenter', function () { clearTimeout(t); show(li, true); });
    li.addEventListener('mouseleave', function () { t = setTimeout(function () { show(li, false); }, 250); });
    li.addEventListener('focusin', function () { show(li, true); });
    li.addEventListener('focusout', function (e) { if (!li.contains(e.relatedTarget)) show(li, false); });
  });
  document.querySelectorAll('nav.elementor-nav-menu--dropdown .menu-item-has-children > a').forEach(function (a) {
    a.addEventListener('click', function (e) {
      var li = a.parentElement, ul = li.querySelector(':scope > ul');
      if (ul && ul.style.display !== 'block') { e.preventDefault(); show(li, true); }
    });
  });
})();
