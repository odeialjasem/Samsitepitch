const JOBS = [['Locked out', 70, 95, 'In, and the door’s saved', 'About 20 minutes. If the lock won’t pick, he drills it, and a new one’s £50.'],
  ['Key snapped', 65, 90, 'The broken half comes out', 'Leave it in the lock. Digging at it with a pin pushes it further in.'],
  ['Lost the keys', 120, 150, 'A new lock, so the old keys won’t work', 'That’s with the lock, the fitting and three new keys.'],
  ['Lock’s stiff', 60, 85, 'Often the door, not the lock', 'If it turns easily with the door open, the door’s dropped. Tam lines it up again.'],
  ['Just moved in', 160, 190, 'Front and back, both new', 'You never know who’s still got a key. Both doors can open with the same one.']];
const $ = id => document.getElementById(id), box = document.querySelector('.chips'); let now = 0, eve = false;
const show = i => { now = i; const [, d, e, h, w] = JOBS[i]; [...box.children].forEach((b, k) => b.setAttribute('aria-pressed', k === i));
  $('p').textContent = '£' + (eve ? e : d); $('h').textContent = h; $('w').textContent = w; $('when').textContent = eve ? `Evening price. From 8am it’s £${d}.` : `Day price. After 6pm it’s £${e}.`; };
JOBS.forEach(([n], i) => { const b = document.createElement('button'); b.type = 'button'; b.textContent = n; b.onclick = () => show(i); box.append(b); });
// The time in Britain decides the price. ?t=19 shows another hour
const clock = () => { const t = /[?&]t=(\d\d?)/.exec(location.search), h = t ? +t[1] : +new Intl.DateTimeFormat('en-GB', { timeZone: 'Europe/London', hour: 'numeric', hourCycle: 'h23' }).format(); eve = h < 8 || h >= 18; document.documentElement.classList.toggle('eve', eve); show(now); };
clock(); setInterval(clock, 30000);
$('send').addEventListener('submit', e => { e.preventDefault(); e.target.querySelector('.done').textContent = 'Tam would ring you back. This is an example, so nothing was sent.'; });
// On a phone the number follows you, but only once the one in the panel has gone and before the form
{ const bar = document.querySelector('.bar'), seen = new Set, io = new IntersectionObserver(es => { es.forEach(x => seen[x.isIntersecting ? 'add' : 'delete'](x.target)); bar.classList.toggle('up', !seen.size); }); document.querySelectorAll('.no,#send,footer').forEach(x => io.observe(x)); }
