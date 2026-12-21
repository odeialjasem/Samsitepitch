// Preview badge: toggles the "This is a preview" card.
{
  const b = document.querySelector('.badge'), c = document.getElementById('pv');
  if (b && c) {
    const t = o => { c.hidden = !o; b.setAttribute('aria-expanded', o); };
    b.onclick = () => t(c.hidden);
    c.querySelector('button').onclick = () => t(false);
    addEventListener('keydown', e => e.key === 'Escape' && t(false));
  }
}
