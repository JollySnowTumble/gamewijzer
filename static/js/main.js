/* GameWijzer — menu op telefoon + zoeken in de browser */
(function () {
  'use strict';
  var burger = document.querySelector('.burger'), menu = document.getElementById('menu');
  if (burger) burger.addEventListener('click', function () {
    burger.setAttribute('aria-expanded', menu.classList.toggle('open'));
  });

  var res = document.getElementById('zres');
  if (!res) return;
  var status = document.getElementById('zstatus');
  var q = (new URLSearchParams(location.search).get('q') || '').trim();
  var input = document.getElementById('q2');
  if (input) input.value = q;
  if (!q) { status.textContent = 'Typ een zoekterm, bijvoorbeeld de naam van een spel.'; return; }
  var norm = function (s) { return s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, ''); };
  var esc = function (s) { return s.replace(/[&<>"]/g, function (c) { return {'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]; }); };
  fetch('/zoekindex.json').then(function (r) { return r.json(); }).then(function (idx) {
    var words = norm(q).split(/\s+/).filter(Boolean);
    var hits = idx.map(function (a) {
      var t = norm(a.t + ' ' + a.k), body = norm(a.d + ' ' + a.x + ' ' + a.c), score = 0;
      words.forEach(function (w) { if (t.indexOf(w) > -1) score += 3; else if (body.indexOf(w) > -1) score += 1; else score -= 100; });
      return {a: a, s: score};
    }).filter(function (h) { return h.s > 0; }).sort(function (x, y) { return y.s - x.s; });
    status.textContent = hits.length ? hits.length + ' resultaat' + (hits.length > 1 ? 'en' : '') + ' voor "' + q + '"' : 'Geen resultaten voor "' + q + '". Probeer een andere zoekterm.';
    res.innerHTML = hits.map(function (h) {
      return '<a class="card" href="' + h.a.u + '"><div class="cbody"><span class="chip">' + esc(h.a.c) + '</span><h3>' + esc(h.a.t) + '</h3><p>' + esc(h.a.d) + '</p></div></a>';
    }).join('');
  }).catch(function () { status.textContent = 'Zoeken lukt nu niet. Probeer het later opnieuw.'; });
})();
