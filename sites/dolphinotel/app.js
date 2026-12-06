(function () {
  var h = document.getElementById('hdr');
  var fl = document.querySelector('.float');
  function onScroll() {
    h.classList.toggle('solid', window.scrollY > 40);
    if (fl) fl.classList.toggle('show', window.scrollY > window.innerHeight * 0.75);
  }
  onScroll(); window.addEventListener('scroll', onScroll, { passive: true });
  var y = document.getElementById('y'); if (y) y.textContent = new Date().getFullYear();
  var f = document.getElementById('book'); if (!f) return;
  var d = new Date(), iso = function (x) { return x.toISOString().slice(0, 10); };
  var i = f.elements['in'], o = f.elements['out'];
  i.min = iso(d); i.value = iso(d); d.setDate(d.getDate() + 1); o.min = iso(d); o.value = iso(d);
  i.addEventListener('change', function () {
    var n = new Date(i.value); n.setDate(n.getDate() + 1); o.min = iso(n); if (o.value <= i.value) o.value = iso(n);
  });
  var fmt = function (v) { var p = v.split('-'); return p[2] + '.' + p[1] + '.' + p[0]; };
  f.addEventListener('submit', function (e) {
    e.preventDefault();
    var msg = f.dataset.msg.replace('{g}', f.elements['g'].value).replace('{i}', fmt(i.value)).replace('{o}', fmt(o.value));
    window.open('https://wa.me/905326210156?text=' + encodeURIComponent(msg), '_blank', 'noopener');
  });
})();
