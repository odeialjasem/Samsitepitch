const $ = s => document.querySelector(s), calm = matchMedia('(prefers-reduced-motion:reduce)');
// Show which way: each press starts again from the beginning, so quick presses can't pile up
const way = $('.way'), cock = $('.stopcock');
way.onclick = () => {
  cock.classList.remove('turning'); cock.offsetWidth; cock.classList.add('turning');
};
way.hidden = calm.matches;
// The tap only drips while you can see it
new IntersectionObserver(([e]) => $('.drop').classList.toggle('dripping', e.isIntersecting)).observe($('.spout'));
// The menu closes when you've chosen, tapped away or pressed Escape
const parts = $('.parts'), shut = () => parts.open = false;
parts.addEventListener('click', e => e.target.closest('a') && shut());
addEventListener('pointerdown', e => parts.contains(e.target) || shut());
addEventListener('keydown', e => { if (e.key === 'Escape' && parts.open) { shut(); parts.firstElementChild.focus(); } });
$('form').onsubmit = e => { e.preventDefault(); $('.sent').textContent = 'This is a sample, so nothing was sent. On a real site Nell would ring you back.'; };
