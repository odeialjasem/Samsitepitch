// the held screen: photos dissolve by scroll position, so it stops and reverses with the finger. Only opacity changes
const S = $$('.sc').map(el => ({el, host: el.parentElement, late: el.matches('.late'), veil: el.matches('.veil'), on: null})), calm = matchMedia('(prefers-reduced-motion:reduce)').matches
const words = calm ? [] : $$('h1,.t,.j h3,.j p,.j a,#jobs>h2,#how>h2,#how li,#reviews>h2,.note,figure').map(el => ({el, o: -1}))
const ease = t => (t = Math.min(1, Math.max(0, t)), t*t*(3-2*t))
const tall = matchMedia('(max-width:760px),(orientation:portrait)')
const iris = document.createElement('i'); iris.className = 'iris lit'; iris.addEventListener('animationend', () => iris.classList.remove('lit')); $('.shade').before(iris); let dark = 0
let H, busy = 0
const measure = () => { H = innerHeight; const y = scrollY; S.forEach((s, i) => { s.max = s.late ? tall.matches ? .84 : 0 : s.veil ? tall.matches ? .8 : .3 : 1; s.y = i ? s.host.getBoundingClientRect().top + y + parseFloat(getComputedStyle(s.host).paddingTop) + (s.late ? H*.3 : i && S[i - 1].veil ? H*.22 : 0) : -1e5 }); draw() }
const draw = () => { busy = 0; const y = scrollY, R = words.map(w => w.el.getBoundingClientRect()), O = S.map(s => ease((y + H*.98 - s.y)/(H*.3))); let cover = 0, d = 0
  if (!calm) S.forEach((s, i) => { if (i && !s.veil && O[i] > 0 && O[i] < 1) d = Math.max(d, Math.sin(O[i]*Math.PI)) }) // darkest halfway through a change of room
  if (d !== dark) { dark = d; iris.classList.remove('lit'); iris.style.opacity = ease(d*1.6)*.88; iris.style.transform = `scale(${(8 - 5.4*ease(d)).toFixed(3)})` }
  for (let i = S.length; i--;) { const s = S[i], near = s.y < y + H*2.4, v = cover ? 0 : O[i]*s.max, show = near && !cover; if (s.on !== show) { s.el.style.display = show ? 'block' : 'none'; s.on = show } if (s.v !== v) s.el.style.opacity = s.v = v; if (v === 1) cover = 1 }
  const out = tall.matches ? .4 : .1; words.forEach((w, i) => { const r = R[i], o = +(ease((H - r.top)/(H*.2)) * ease((r.top + r.height*(tall.matches && r.height > H*.12 ? .1 : .6) - H*out)/(H*.1))).toFixed(3); if (o !== w.o) w.el.style.opacity = w.o = o }) }
addEventListener('scroll', () => busy ||= requestAnimationFrame(draw), {passive: true}); new ResizeObserver(measure).observe(document.body); addEventListener('resize', measure); measure()
