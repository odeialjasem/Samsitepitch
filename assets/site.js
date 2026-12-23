// Quote form: open the visitor's email app with the message written. Menu: close after a choice.
document.querySelectorAll('form.quote').forEach(form => form.addEventListener('submit', ev => {
  ev.preventDefault();
  const d = new FormData(form);
  const body = [...d].filter(([, v]) => v).map(([k, v]) => `${k}: ${v}`).join('\r\n');
  location.href = `mailto:${form.dataset.to}?subject=${encodeURIComponent([d.get('Job'), d.get('Postcode') || d.get('Name')].filter(Boolean).join(', '))}&body=${encodeURIComponent(body)}`;
}));
document.querySelectorAll('.menu a').forEach(a => a.addEventListener('click', () => a.closest('details').open = false));
// Door and wall colours nobody has picked yet wait until the page has finished
addEventListener('load', () => document.documentElement.classList.add('ready'));
