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
