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
  }
}
