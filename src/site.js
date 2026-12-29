(function () {
  // Limited-time offers carry data-until="YYYY-MM-DD" and stay hidden after that day (Eastern time)
  var today = new Intl.DateTimeFormat('en-CA', { timeZone: 'America/New_York', year: 'numeric', month: '2-digit', day: '2-digit' }).format(new Date());
  document.querySelectorAll('[data-until]').forEach(function (el) {
    if (today <= el.getAttribute('data-until')) el.hidden = false; else el.remove();
  });

  // Phone menu
  var menuBtn = document.querySelector('.menu-btn');
  var nav = document.getElementById('site-nav');
  if (menuBtn && nav) {
    menuBtn.addEventListener('click', function () {
      var open = nav.classList.toggle('open');
      menuBtn.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
    nav.addEventListener('click', function (e) {
      if (e.target.closest('a')) { nav.classList.remove('open'); menuBtn.setAttribute('aria-expanded', 'false'); }
    });
  }

  // Old one-page links (thecuresalonsuites.com/#section) now live on their own pages
  if (location.pathname === '/' && location.hash) {
    var moved = { '#suite-5': '/lease/#suite-5', '#suites': '/lease/#who', '#included': '/lease/#included',
      '#inside': '/springboro/#inside', '#directory': '/find-a-pro/', '#faq': '/lease/#faq', '#contact': '/lease/#tour' };
    if (moved[location.hash]) location.replace(moved[location.hash]);
  }

  // "Tour Suite 5" buttons tick the Suite 5 box on the tour form
  document.querySelectorAll('[data-suite5]').forEach(function (a) {
    a.addEventListener('click', function () { var box = document.getElementById('f-s5'); if (box) box.checked = true; });
  });
  if (location.hash === '#tour-suite-5') { var b = document.getElementById('f-s5'); if (b) b.checked = true; }

  // Directory filters
  var chips = Array.prototype.slice.call(document.querySelectorAll('.chip'));
  var groups = Array.prototype.slice.call(document.querySelectorAll('.dir-group'));
  var count = document.getElementById('dir-count');
  function apply(filter) {
    var total = 0;
    groups.forEach(function (g) {
      var shown = [];
      g.querySelectorAll('.dir-row').forEach(function (r) {
        var on = filter === 'all' || r.getAttribute('data-tags').split(' ').indexOf(filter) !== -1;
        r.hidden = !on; r.classList.remove('is-last');
        if (on) shown.push(r);
      });
      if (shown.length) shown[shown.length - 1].classList.add('is-last');
      g.hidden = shown.length === 0;
      total += shown.filter(function (r) { return !r.classList.contains('open'); }).length;
    });
    if (count) count.textContent = filter === 'all' ? 'Showing all ' + total + ' pros' : 'Showing ' + total + (total === 1 ? ' pro' : ' pros');
  }
  chips.forEach(function (c) {
    c.addEventListener('click', function () {
      chips.forEach(function (x) { x.setAttribute('aria-pressed', x === c ? 'true' : 'false'); });
      apply(c.getAttribute('data-filter'));
    });
  });

  // Photo viewer: tap a Suite 5 or gallery photo to see it large, then swipe or use the arrows
  var photoSets = Array.prototype.slice.call(document.querySelectorAll('[data-gallery]'));
  if (photoSets.length) {
    var lb, track, countEl, capEl, prevBtn, nextBtn, closeBtn, links = [], current = 0, opener = null;
    var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    var icon = function (d) { return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="' + d + '"/></svg>'; };
    var buildViewer = function () {
      lb = document.createElement('div');
      lb.className = 'lb'; lb.hidden = true;
      lb.setAttribute('role', 'dialog'); lb.setAttribute('aria-modal', 'true'); lb.setAttribute('aria-label', 'Photo viewer');
      lb.innerHTML = '<div class="lb-top"><p class="lb-count" aria-live="polite"></p>' +
        '<button type="button" class="lb-btn lb-close" aria-label="Close photo viewer">' + icon('M6 6l12 12M18 6L6 18') + '</button></div>' +
        '<div class="lb-track" tabindex="-1"></div>' +
        '<div class="lb-bottom"><button type="button" class="lb-btn lb-prev" aria-label="Previous photo">' + icon('M15 5l-7 7 7 7') + '</button>' +
        '<p class="lb-cap"></p><button type="button" class="lb-btn lb-next" aria-label="Next photo">' + icon('M9 5l7 7-7 7') + '</button></div>';
      document.body.appendChild(lb);
      track = lb.querySelector('.lb-track'); countEl = lb.querySelector('.lb-count'); capEl = lb.querySelector('.lb-cap');
      prevBtn = lb.querySelector('.lb-prev'); nextBtn = lb.querySelector('.lb-next'); closeBtn = lb.querySelector('.lb-close');
      closeBtn.addEventListener('click', closeViewer);
      prevBtn.addEventListener('click', function () { goTo(current - 1); });
      nextBtn.addEventListener('click', function () { goTo(current + 1); });
      track.addEventListener('scroll', function () {
        var i = Math.round(track.scrollLeft / Math.max(1, track.clientWidth));
        if (i !== current) { current = i; updateViewer(); }
      }, { passive: true });
      track.addEventListener('click', function (e) { if (e.target === track || e.target.classList.contains('lb-slide')) closeViewer(); });
      lb.addEventListener('keydown', function (e) {
        if (e.key === 'Escape') { closeViewer(); }
        else if (e.key === 'ArrowRight') { e.preventDefault(); goTo(current + 1); }
        else if (e.key === 'ArrowLeft') { e.preventDefault(); goTo(current - 1); }
        else if (e.key === 'Tab') {
          var f = [closeBtn, prevBtn, nextBtn].filter(function (b) { return !b.disabled; });
          var at = f.indexOf(document.activeElement);
          e.preventDefault();
          f[(at + (e.shiftKey ? f.length - 1 : 1)) % f.length].focus();
        }
      });
      window.addEventListener('resize', function () { if (!lb.hidden) track.scrollLeft = current * track.clientWidth; });
    };
    var updateViewer = function () {
      countEl.textContent = (current + 1) + ' / ' + links.length;
      capEl.textContent = links[current].getAttribute('data-caption') || '';
      prevBtn.disabled = current === 0;
      nextBtn.disabled = current === links.length - 1;
      if (document.activeElement && document.activeElement.disabled) closeBtn.focus();
    };
    var goTo = function (i) {
      if (i < 0 || i >= links.length) return;
      track.scrollTo({ left: i * track.clientWidth, behavior: reduce ? 'auto' : 'smooth' });
    };
    var openViewer = function (set, link) {
      if (!lb) buildViewer();
      var seen = {};
      links = Array.prototype.slice.call(document.querySelectorAll('[data-gallery="' + set.getAttribute('data-gallery') + '"] a.zoom'))
        .filter(function (a) { var h = a.getAttribute('href'); if (seen[h]) return false; seen[h] = true; return true; });
      link = links.filter(function (a) { return a.getAttribute('href') === link.getAttribute('href'); })[0] || links[0];
      track.textContent = '';
      links.forEach(function (a) {
        var slide = document.createElement('div'); slide.className = 'lb-slide';
        var img = document.createElement('img');
        img.src = a.getAttribute('href'); img.alt = a.querySelector('img').alt; img.decoding = 'async';
        slide.appendChild(img); track.appendChild(slide);
      });
      opener = link; current = Math.max(0, links.indexOf(link));
      lb.hidden = false;
      document.documentElement.classList.add('lb-open');
      track.scrollLeft = current * track.clientWidth;
      updateViewer();
      closeBtn.focus();
    };
    var closeViewer = function () {
      lb.hidden = true;
      document.documentElement.classList.remove('lb-open');
      if (opener) opener.focus();
    };
    photoSets.forEach(function (set) {
      set.addEventListener('click', function (e) {
        var a = e.target.closest('a.zoom');
        if (!a || e.metaKey || e.ctrlKey || e.shiftKey || e.button > 0) return;
        e.preventDefault();
        openViewer(set, a);
      });
    });
  }

  // Tour request form (Netlify Forms)
  var form = document.getElementById('tour-form');
  if (!form) return;
  var status = document.getElementById('f-status');
  var button = document.getElementById('f-submit');
  form.addEventListener('submit', function (e) {
    e.preventDefault();
    var name = document.getElementById('f-name');
    var email = document.getElementById('f-email');
    if (!name.value.trim() || !email.value.trim() || !email.checkValidity()) {
      status.textContent = 'Add your name and a valid email so we can reach you.';
      status.hidden = false;
      (name.value.trim() ? email : name).focus();
      return;
    }
    var data = new FormData(form);
    if (!data.has('form-name')) data.append('form-name', form.getAttribute('name'));
    button.disabled = true;
    button.textContent = 'Sending…';
    fetch('/', {
      method: 'POST',
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
      body: new URLSearchParams(data).toString()
    }).then(function (res) {
      if (!res.ok) throw new Error('HTTP ' + res.status);
      form.reset();
      status.textContent = 'Thanks! Your tour request is in. Olivia will reach out soon to set up a time.';
    }).catch(function () {
      status.textContent = "Your request didn't go through. Call or text Olivia at (513) 402-2368, or email leasing@thecuresalonsuites.com.";
    }).finally(function () {
      status.hidden = false;
      button.disabled = false;
      button.textContent = 'Request a tour';
    });
  });
})();
