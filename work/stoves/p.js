// a job's link fills in the form, and says what to send
const $ = (s, e = document) => e.querySelector(s), $$ = s => [...document.querySelectorAll(s)], f = $('form'), hint = $('small', f), was = hint.textContent
const pick = (job, send) => { f.job.value = job; hint.textContent = send || was }
$$('[data-job]').forEach(a => a.addEventListener('click', () => pick(a.dataset.job, a.dataset.send)))
f.job.addEventListener('change', () => pick(f.job.value, $(`[data-job="${CSS.escape(f.job.value)}"]`)?.dataset.send))
f.addEventListener('submit', e => { e.preventDefault(); $('[role=status]', f).textContent = 'This is an example, so nothing was sent.' })
// the bar marks where you are
const mark = $('.bar i'), links = $$('.bar nav a')
const at = a => { links.forEach(l => l.toggleAttribute('aria-current', l === a)); mark.style.opacity = a ? 1 : 0; if (a) { mark.style.width = a.offsetWidth + 'px'; mark.style.transform = `translateX(${a.offsetLeft}px)` } }
const seen = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) at(links.find(l => l.hash === '#' + e.target.id)) }), {rootMargin: '-45% 0px -50%'})
$$('#top,section').forEach(s => seen.observe(s))
// things laid on the page: each slides in from its own side, once, and settles. Without this script they're simply there
if (!matchMedia('(prefers-reduced-motion:reduce)').matches) {
  const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.remove('off'); io.unobserve(e.target) } }), {rootMargin: '0px 0px -22%'})
  $$('.lay').forEach(l => { if (l.getBoundingClientRect().top > innerHeight) { l.classList.add('off'); io.observe(l) } })
}
