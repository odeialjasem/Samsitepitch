// The page works without this: the fault picked at the top reaches the form in CSS alone
const menu = document.querySelector('.menu');
document.addEventListener('click', e => { if (!menu.contains(e.target) || e.target.closest('nav a')) menu.open = false; });
document.addEventListener('keydown', e => { if (e.key === 'Escape' && menu.open) { menu.open = false; menu.firstElementChild.focus(); } });

document.querySelector('form').addEventListener('submit', e => {
  e.preventDefault();
  document.querySelector('.sent').textContent = 'This is a sample page, so nothing was sent. On a real one, Nell would ring you back.';
});
