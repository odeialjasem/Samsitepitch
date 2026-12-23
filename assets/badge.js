// A photo that fails on a weak signal is asked for again, after 1, 3 and 8 seconds and when the signal returns
(() => {
  const again = i => {
    const n = i.tries = (i.tries || 0) + 1, u = (i.from = i.from || i.currentSrc || i.src);
    if (n < 5 && u) setTimeout(() => { i.removeAttribute('srcset'); i.src = u + '?again=' + n; }, [0, 1000, 3000, 8000, 0][n]);
  };
  const lost = i => i.complete && !i.naturalWidth && i.currentSrc;
  addEventListener('error', e => e.target.tagName === 'IMG' && e.target.tries !== 3 && again(e.target), true);
  const look = () => document.querySelectorAll('img').forEach(i => lost(i) && again(i));
  look(); addEventListener('online', look);
})();
// No blue box when something is tapped. Every page already shows its own press.
document.documentElement.style.setProperty('-webkit-tap-highlight-color', 'transparent');
// Preview badge and the footer's "Cookies and visits" button both open the card. The choice is kept in this browser only.
{
  const b = document.querySelector('.badge'), c = document.getElementById('pv');
  if (b && c) {
    const n = c.querySelector('.nocount'), s = c.querySelector('[role=status]');
    let from = b;
    const off = () => { try { return localStorage.skipgc === 't'; } catch { return true; } };
    const show = () => n.textContent = off() ? 'Count me again' : "Don't count me";
    const t = (o, by) => {
      c.hidden = !o; b.setAttribute('aria-expanded', o);
      if (o) { from = by; show(); s.textContent = ''; if (by !== b) n.focus({ preventScroll: true }); }
      else from.focus({ preventScroll: true });
    };
    b.onclick = () => t(c.hidden, b);
    c.querySelector('.shut').onclick = () => t(false);
    document.querySelectorAll('.open-visits').forEach(v => v.onclick = () => t(true, v));
    n.onclick = () => {
      try { off() ? localStorage.removeItem('skipgc') : localStorage.skipgc = 't'; } catch {}
      show(); s.textContent = off() ? "Done. This browser won't be counted from now on." : 'Done. Visits are counted again.';
    };
    addEventListener('keydown', e => e.key === 'Escape' && !c.hidden && t(false));
    // When the page opens, sit on the side that hides least. A phone number or call button counts far more than other words.
    const hit = (x, y, w, h, r) => Math.max(0, Math.min(x + w, r.right) - Math.max(x, r.left)) * Math.max(0, Math.min(y + h, r.bottom) - Math.max(y, r.top));
    const place = () => {
      b.style.left = b.style.right = b.style.bottom = '';
      if (scrollY > 40 || getComputedStyle(b).position !== 'fixed') return;
      const { left, top, width: w, height: h } = b.getBoundingClientRect(), rects = [], width = document.documentElement.clientWidth;
      for (const el of document.querySelectorAll('main :is(a,button,label,h1,h2,h3,p,li)')) {
        const link = el.matches('a,button,label'), range = document.createRange();
        range.selectNodeContents(el);
        const weight = el.matches('a[href^="tel:"]') ? 1000 : link ? 10 : el.matches('h1,h2,h3') ? 5 : 1;
        for (const r of link ? [el.getBoundingClientRect()] : range.getClientRects()) if (r.bottom > 0 && r.top < innerHeight) rects.push([r, weight]);
      }
      const cost = (x, y) => rects.reduce((sum, [r, weight]) => sum + hit(x, y, w, h, r) * weight, 0);
      const spots = [0, 60, 120, 180].flatMap(up => [[left, up], [width - left - w, up]]);
      const best = spots.reduce((a, s) => cost(s[0], top - s[1]) + s[1] < cost(a[0], top - a[1]) + a[1] ? s : a);
      if (best[0] !== left) { b.style.left = 'auto'; b.style.right = left + 'px'; }
      if (best[1]) b.style.bottom = innerHeight - top - h + best[1] + 'px';
    };
    place();
    addEventListener('load', place);
    addEventListener('resize', place);
    document.fonts?.ready.then(place);
  }
}
