// 73rem of room or less, counted in rem so very large text counts too
const fit = () => document.documentElement.classList.toggle('tight', innerWidth < 73 * parseFloat(getComputedStyle(document.documentElement).fontSize));
addEventListener('resize', fit); fit();
// A small copy of the table stays with you while you read the days, and marks the one you're on.
const nav = document.querySelector('nav'), days = [...document.querySelectorAll('.day')], area = document.querySelector('#days');
const rows = [...document.querySelectorAll('#nights tbody tr')];
const mini = document.createElement('a');
mini.href = '#nights'; mini.className = 'mini'; mini.tabIndex = -1;
mini.innerHTML = '<b></b><span class="grid" aria-hidden="true"><i class="here"></i>' + rows.map(r =>
  `<span class="row"><em>${r.cells[0].textContent}</em>${[...r.cells].slice(1, 9).map(c => `<i class="${c.className}"></i>`).join('')}</span>`).join('') + '</span>';
nav.append(mini);
const label = mini.querySelector('b'), here = mini.querySelector('.here');
let day = 0, busy;
function look() {
  busy = 0;
  const line = innerHeight * .45, box = area.getBoundingClientRect(), on = box.top < line && box.bottom > line;
  nav.classList.toggle('reading', on); mini.tabIndex = on ? 0 : -1;
  if (!on) return;
  let n = 1;
  // side by side days share a top, so the second takes over halfway down
  days.forEach((d, i) => { const r = d.getBoundingClientRect(), twin = i && Math.abs(days[i - 1].getBoundingClientRect().top - r.top) < 4; if (r.top + (twin ? r.height / 2 : 0) < line) n = i + 1; });
  if (n === day) return;
  day = n; label.textContent = 'Day ' + n; here.style.transform = `translateX(${(n - 1) * 100}%)`;
  mini.setAttribute('aria-label', `You’re reading day ${n}. Back to the table`);
}
addEventListener('scroll', () => busy ||= requestAnimationFrame(look), { passive: true });
addEventListener('resize', look); look();
