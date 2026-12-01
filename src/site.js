(function () {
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
      status.textContent = "Your request didn't go through. Call or text Olivia at (513) 850-4994, or email leasing@thecuresalonsuites.com.";
    }).finally(function () {
      status.hidden = false;
      button.disabled = false;
      button.textContent = 'Request a tour';
    });
  });
})();
