const $ = s => document.querySelector(s);

// menu
const open = $('.open'), sheet = $('.sheet');
let shutting;
function menu(on) {
  clearTimeout(shutting);
  open.setAttribute('aria-expanded', on);
  open.textContent = on ? 'Close' : 'Menu';
  document.body.style.overflow = on ? 'hidden' : '';
  if (on) { sheet.style.top = $('.top').offsetHeight + 'px'; sheet.classList.add('shut'); sheet.hidden = false; sheet.offsetWidth; sheet.classList.remove('shut'); }
  else { sheet.classList.add('shut'); shutting = setTimeout(() => sheet.hidden = true, 200); }
}
open.onclick = () => menu(open.getAttribute('aria-expanded') !== 'true');
sheet.onclick = e => e.target.closest('a') && menu(false);
addEventListener('keydown', e => { if (e.key === 'Escape' && !sheet.hidden) { menu(false); open.focus(); } });
// the menu words need 80rem of room: counted in rem, so very large text gets the Menu button too
function fit() {
  const tight = innerWidth < 80 * parseFloat(getComputedStyle(document.documentElement).fontSize);
  if (document.documentElement.classList.toggle('tight', tight) === false && !sheet.hidden) menu(false);
}
addEventListener('resize', fit); fit();

// the bill: £65 or £95 for the first hour, then £12 a quarter
const owed = (quarters, first) => first + Math.max(0, quarters - 4) * 12;
console.assert(owed(4, 65) === 65 && owed(6, 65) === 89 && owed(6, 95) === 119, 'bill sums are wrong');
const bill = $('.bill'), len = $('#len');
function sums() {
  const q = +len.value, first = +bill.elements.when.value, total = '£' + owed(q, first);
  const h = Math.floor(q / 4), words = h + ['', '¼', '½', '¾'][q % 4] + (q === 4 ? ' hour' : ' hours');
  $('#lenout').textContent = words;
  len.setAttribute('aria-valuetext', words);
  $('#total').textContent = total;
  document.querySelectorAll('[data-total]').forEach(o => o.textContent = total);
  document.querySelectorAll('[data-first]').forEach(o => o.textContent = '£' + first);
}
bill.oninput = sums; bill.onsubmit = e => e.preventDefault(); sums();

// the text that writes itself
const compose = $('.compose');
function write() {
  const name = $('#who').value.trim();
  const msg = `Hello Nell, ${name ? `it’s ${name}` : 'I’m'} in ${$('#place').value}. I’ve got ${compose.elements.job.value}. Here’s a photo.`;
  $('#msg').textContent = msg;
  $('#send').href = 'sms:07700900418?&body=' + encodeURIComponent(msg);
}
compose.oninput = write; compose.onsubmit = e => e.preventDefault(); write();

// the header and Nell's line take the colour of the ground behind them: [section, how far down its colour starts and stops turning, from, to]
const bar = $('.top'), call = $('.call'), wall = [243, 246, 245], brick = [241, 211, 193], door = [203, 226, 218];
const grounds = [['.said', .12, 1, wall, brick], ['.where', 0, 1, brick, brick], ['.ask', 0, .46, brick, door], ['.text', .18, 1, door, wall]].map(([s, ...g]) => [$(s), ...g]);
function groundAt(y) {
  for (const [el, a, b, from, to] of grounds) {
    const r = el.getBoundingClientRect();
    if (r.top > y || r.bottom <= y) continue;
    const t = Math.min(1, Math.max(0, ((y - r.top) / r.height - a) / (b - a)));
    return `rgb(${from.map((v, i) => Math.round(v + (to[i] - v) * t))})`;
  }
  return `rgb(${wall})`;
}
function ground() {
  const top = groundAt(bar.offsetHeight), foot = groundAt(innerHeight - 30);
  bar.style.setProperty('--g', top); call.style.setProperty('--g', foot);
}
addEventListener('scroll', ground, { passive: true }); addEventListener('resize', ground); ground();
