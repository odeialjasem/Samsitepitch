const boot = () => {
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)], root = document.documentElement
const GLAZE = {tide: ['Tide', 'Sea green. It goes brown where it thins at the rim.'], oat: ['Oat', 'Warm off-white, with iron specks coming through from the clay.'], ember: ['Ember', 'Rust red, nearly black where it runs thick.'], ink: ['Ink', 'Deep blue, greyer at the edges.']}
const POT = {mug: ['Mug', 28], tumbler: ['Tumbler', 24], bowl: ['Breakfast bowl', 30], plate: ['Dinner plate', 36], serving: ['Serving bowl', 68], jug: ['Jug', 62], bottle: ['Bottle vase', 54], jar: ['Lidded jar', 48]}
// Saved on this device only. If the browser refuses, the page still works until it's closed
const mem = {}, load = k => { try { return localStorage.getItem(k) } catch { return mem[k] ?? null } }, save = (k, v) => { mem[k] = v; try { localStorage.setItem(k, v) } catch {} }
const bag = () => { try { const b = JSON.parse(load('skerrow-bag')); return Array.isArray(b) ? b : [] } catch { return [] } }
const money = n => '£' + n, calm = matchMedia('(prefers-reduced-motion:reduce)').matches

/* ---- the glaze repaints the whole site ---- */
const paint = g => {
  root.dataset.glaze = g
  $$('.sw').forEach(b => b.setAttribute('aria-pressed', b.dataset.g === g))
  $$('img[data-pot]').forEach(i => { i.src = `p/${i.dataset.pot}-${g}.webp`; i.alt = i.alt.replace(/ in \w+(,|$)[^.]*?(?=,? with|$)/, ` in ${GLAZE[g][0]}`) })
  const t = $('[data-gtext]'); if (t) t.textContent = GLAZE[g][1]
}
const now = () => root.dataset.glaze
// the ring slides to the glaze you picked, from wherever it is at that moment
const ring = (g = now()) => $$('.gl').forEach(f => {
  const s = $(`.sw[data-g=${g}] span`, f); if (!s) return
  let o = $('.ring', f); const isNew = !o; if (isNew) { o = document.createElement('i'); o.className = 'ring'; f.append(o) }
  const mid = e => { const r = e.getBoundingClientRect(); return [r.left + r.width/2, r.top + r.height/2] }, was = mid(o)
  o.getAnimations().forEach(a => a.cancel()); o.style.transform = 'none'; const base = mid(o), end = mid(s), x = end[0] - base[0], y = end[1] - base[1], fx = was[0] - base[0]
  const to = `translate(${x}px,${y}px)`; o.style.transform = to
  if (!isNew && !calm && Math.abs(fx - x) > 2) o.animate([{transform: `translate(${fx}px,${y}px)`}, {transform: `translate(${(fx + x)/2}px,${y}px) scale(1.4,.88)`, offset: .4}, {transform: to}], {duration: 380, easing: 'cubic-bezier(.3,.7,.3,1)'})
})
if (!GLAZE[now()]) root.dataset.glaze = 'tide'
if (now() !== 'tide') paint(now())
ring(); document.fonts?.ready.then(() => ring(want))
const get = g => $$('img[data-pot]').filter(i => { const r = i.getBoundingClientRect(); return r.top < innerHeight && r.bottom > 0 }).map(i => { const n = new Image; n.src = `p/${i.dataset.pot}-${g}.webp`; return n.decode().catch(() => {}) })
if ($('.gl')) (self.requestIdleCallback || setTimeout)(() => Object.keys(GLAZE).forEach(get))  // so a tap never waits
let want = now()  // only the latest tap counts
$$('.sw').forEach(b => b.addEventListener('click', async () => {
  const g = b.dataset.g; if (g === want) return
  want = g; save('skerrow-glaze', g); $$('.sw').forEach(x => x.setAttribute('aria-pressed', x.dataset.g === g)); ring(g)  // the ring answers at once
  await Promise.race([Promise.all(get(g)), new Promise(r => setTimeout(r, 250))]); if (want !== g || g === now()) return
  // the old pot fades on top, so there's never an empty moment. One copy at most, and never a copy of a copy
  $$('.ghost').forEach(c => c.remove())
  const olds = calm ? [] : $$('img.pot:not(.ghost)').map(i => { const c = i.cloneNode(); c.removeAttribute('data-pot'); c.alt = ''; c.classList.add('ghost'); c.style.position = 'absolute'; if (getComputedStyle(i).position !== 'absolute') Object.assign(c.style, {left: i.offsetLeft + 'px', top: i.offsetTop + 'px', width: i.offsetWidth + 'px'}); i.after(c); return c })
  paint(g); olds.forEach(c => { c.animate([{opacity: 1}, {opacity: 0}], {duration: 260, fill: 'forwards'}); setTimeout(() => c.remove(), 270) })
}))

/* ---- basket ---- */
const count = () => { const n = bag().reduce((a, x) => a + x.q, 0); $$('[data-count]').forEach(b => { b.textContent = n; b.hidden = !n; b.parentNode.setAttribute('aria-label', `Basket, ${n} item${n === 1 ? '' : 's'}`) }) }
let off; const say = (t, link) => { const el = $('.toast'); el.replaceChildren(t); if (link) { const a = document.createElement('a'); a.href = 'basket.html'; a.textContent = 'See basket'; el.append(a) } el.classList.add('on'); clearTimeout(off); off = setTimeout(() => el.classList.remove('on'), 5000) }
const add = (item, q = 1) => { const b = bag(), x = b.find(y => y.id === item.id); if (x) { if (item.one) return say('That one’s already in your basket.', true); if (x.q >= (x.max || 24)) return say(`That’s all ${x.q} of them.`, true); x.q = Math.min(x.max || 24, x.q + q) } else b.push({...item, q}); save('skerrow-bag', JSON.stringify(b)); count(); say(`${item.d || item.n} added.`, true) }
$$('.buy .qty').forEach(w => w.addEventListener('click', e => { const d = +e.target.dataset?.q, o = $('output', w); if (d) o.textContent = Math.max(1, Math.min(24, +o.textContent + d)) }))
$$('[data-add]').forEach(b => b.addEventListener('click', () => { const k = b.dataset.add, g = now(); add({id: k + '-' + g, n: `${POT[k][0]}, ${GLAZE[g][0]}`, p: POT[k][1], i: `p/${k}-${g}.webp`, to: k}, +$('.buy output').textContent) }))
$$('[data-second]').forEach(b => { const d = b.dataset, done = () => { b.textContent = 'In your basket'; b.disabled = true }; if (bag().some(x => x.id === d.second)) done(); b.addEventListener('click', () => { add({id: d.second, n: d.n, p: +d.p, i: `p/${d.second}.webp`, to: 'seconds', one: true}); done() }) })
$$('[data-set]').forEach(b => b.addEventListener('click', () => add({id: 'set-mugs', n: 'Four mugs, one in each glaze', p: 112, i: 'p/set.webp', to: 'mug'})))
const el = (t, p = {}, ...c) => { const n = document.createElement(t); for (const [k, v] of Object.entries(p)) k in n && k !== 'list' ? n[k] = v : n.setAttribute(k, v); n.append(...c); return n }
const home = $('[data-basket]')?.innerHTML
function drawBag(focus) {
  const box = $('[data-basket]'); if (!box) return
  const b = bag(); if (!b.length) { box.innerHTML = home; if (now() !== 'tide') paint(now()); if (focus) $('.btn', box).focus(); return }
  const set = (i, q) => { const x = bag(); q ? x[i].q = q : x.splice(i, 1); save('skerrow-bag', JSON.stringify(x)); count(); drawBag(`${i},${q}`) }
  const goods = b.reduce((a, x) => a + x.p * x.q, 0), pots = b.some(x => !x.cls), post = !pots || goods >= 60 ? 0 : 5, short = 60 - goods
  const lines = el('ul', {className: 'lines'}, ...b.map((x, i) => el('li', {},
    el('img', {src: x.i, alt: '', width: 136, height: 136}), el('div', {}, el('a', {href: x.to + '.html', textContent: x.n}), ...(x.d ? [el('p', {className: 'small', textContent: x.d})] : []), el('button', {className: 'rm', type: 'button', textContent: 'Remove', ariaLabel: `Remove ${x.n}`, onclick: () => set(i, 0)})),
    x.one ? el('span', {className: 'small', textContent: 'Only one'}) : el('div', {className: 'qty'}, el('button', {type: 'button', ariaLabel: `One fewer ${x.n}`, textContent: '−', onclick: () => set(i, x.q - 1)}), el('output', {textContent: x.q}), el('button', {type: 'button', ariaLabel: `One more ${x.n}`, textContent: '+', onclick: () => set(i, Math.min(x.max || 24, x.q + 1)), disabled: x.q >= (x.max || 24)})),
    el('span', {className: 'pr', textContent: money(x.p * x.q)}))))
  const row = (a, c, k = '') => el('tr', {className: k}, el('th', {scope: 'row', textContent: a}), el('td', {textContent: c}))
  const gift = el('input', {type: 'checkbox', id: 'gift', checked: load('skerrow-gift') === '1'}), note = el('label', {hidden: !gift.checked}, 'Your note. We leave the price out of the box.', el('textarea', {id: 'gift-note', maxLength: 300, value: load('skerrow-note') || '', oninput: e => save('skerrow-note', e.target.value)}))
  gift.onchange = () => { note.hidden = !gift.checked; save('skerrow-gift', gift.checked ? '1' : '0') }
  const out = el('p', {className: 'note', hidden: true, role: 'status'})
  const sum = el('div', {className: 'sum'}, el('table', {}, row('Goods', money(goods)), row('Delivery', post ? money(post) : pots ? 'Free' : 'None needed'), row('Total', money(goods + post), 'tot')), ...(post ? [el('p', {className: 'small', textContent: `Spend ${money(short)} more and delivery is free.`})] : []),
    el('label', {style: 'display:flex;gap:.7rem;align-items:center;min-height:2.75rem'}, gift, 'It’s a present'), note, ...(pots ? [el('p', {className: 'small', textContent: 'Posted within two working days, tracked.'})] : []), el('button', {className: 'btn', type: 'button', textContent: 'Pay ' + money(goods + post), onclick: () => { out.hidden = false; out.textContent = 'On a real shop, card payment would open here. Skerrow is made up, so nothing has been charged.' }}), out, el('p', {className: 'small', textContent: 'If anything arrives broken, we send another.'}))
  const n = b.reduce((a, x) => a + x.q, 0)
  box.replaceChildren(el('div', {className: 'wrap'}, el('div', {className: 'head'}, el('h1', {textContent: 'Basket', tabIndex: -1})), el('div', {className: 'basket'}, lines, sum)))
  if (focus) { const [i, q] = focus.split(','); (+q ? $$('.lines li', box)[i]?.querySelectorAll('.qty button')[1] : $('h1', box))?.focus() }
}
count(); drawBag()

/* ---- shop: what it's for ---- */
$$('.kinds button').forEach(b => b.addEventListener('click', () => { const go = () => { $$('.kinds button').forEach(x => x.setAttribute('aria-pressed', x === b)); $$('.tile').forEach(t => t.hidden = !!b.dataset.k && t.dataset.kind !== b.dataset.k); $('.tiles').classList.toggle('few', !!b.dataset.k) }; document.startViewTransition && !calm ? document.startViewTransition(go) : go() }))

/* ---- shut over Christmas ---- */
const shut = d => (d.getMonth() === 11 && d.getDate() > 23) || (d.getMonth() === 0 && d.getDate() < 3)

/* ---- class dates: the next Saturdays and Tuesdays, worked out today ---- */
const days = $('[data-days]'); if (days) {
  const d = new Date, list = []; d.setHours(12, 0, 0, 0)
  while (list.length < 6) { d.setDate(d.getDate() + 1); if (d.getDay() === 6 && !shut(d)) list.push([new Date(d), '10 am to 12 noon', 55], [new Date(d), '2 pm to 4 pm', 55]) }
  const left = [2, 4, 6, 1, 5, 6]
  days.replaceChildren(...list.slice(0, 6).map(([x, t, p], i) => { const day = x.toLocaleDateString('en-GB', {weekday: 'long', month: 'long'}).split(' '), full = x.toLocaleDateString('en-GB', {weekday: 'long', day: 'numeric', month: 'long'})
    return el('li', {}, el('span', {className: 'n', textContent: x.getDate()}), el('span', {textContent: x.toLocaleDateString('en-GB', {month: 'long'})}), el('span', {className: 'w', textContent: 'Saturday, ' + t}), el('span', {className: 'left', textContent: `${left[i]} place${left[i] > 1 ? 's' : ''} left`}), el('button', {className: 'btn', type: 'button', textContent: 'Book', ariaLabel: `Book ${full}, ${t}, £${p}`, onclick: () => add({id: `class-${x.getMonth()}-${x.getDate()}-${t[0]}`, n: 'First go on the wheel', d: `${full}, ${t}`, p, i: 'p/flare-o.webp', to: 'classes', cls: 1, max: left[i]})})) }))
}

/* ---- pot page: the bar takes over when the button leaves ---- */
const mini = $('.mini'); if (mini) new IntersectionObserver(([e]) => { const on = !e.isIntersecting && (e.boundingClientRect.top < 0 || innerWidth < 761); mini.classList.toggle('on', on); mini.inert = !on }).observe($('.buy .btn'))  // on phones it waits at the bottom from the start

/* ---- how it's made: the day changes as you scroll ---- */
const clock = $('.clock'); if (clock) { const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { $('.d', clock).textContent = e.target.dataset.d; $('.s', clock).textContent = e.target.dataset.s } }), {rootMargin: '-50% 0px -50% 0px'}); $$('.step').forEach(s => io.observe(s)) }

/* ---- open now? in UK time ---- */
{
  const at = Object.fromEntries(new Intl.DateTimeFormat('en-GB', {timeZone: 'Europe/London', weekday: 'long', hour: 'numeric', hourCycle: 'h23'}).formatToParts(new Date).map(x => [x.type, x.value])), hour = +at.hour
  const T = {Tuesday: [10, 17], Wednesday: [10, 17], Thursday: [10, 17], Friday: [10, 17], Saturday: [9, 16]}[at.weekday], holiday = shut(new Date), open = !holiday && T && hour >= T[0] && hour < T[1]
  const back = new Date; while (shut(back) || back.getDay() < 2) back.setDate(back.getDate() + 1)  // closed Sundays and Mondays too
  const line = holiday ? `Shut for Christmas. Back on ${back.toLocaleDateString('en-GB', {weekday: 'long', day: 'numeric', month: 'long'}).replace(',', '')}.` : open ? `Open now, until ${T[1] - 12}.` : T && hour < T[0] ? `Open today from ${T[0]}.` : 'Closed at the moment.'
  $$('[data-today],[data-open]').forEach(e => e.textContent = line)
  if (!holiday) $$('[data-hours] tr').find(r => $('th', r).textContent === at.weekday)?.setAttribute('aria-current', 'date')
}
const form = $('form.msg'); if (form) {  // a half-written message survives a reload
  const get = () => { try { return JSON.parse(sessionStorage.getItem('skerrow-draft')) || {} } catch { return {} } }, put = d => { try { sessionStorage.setItem('skerrow-draft', JSON.stringify(d)) } catch {} }
  Object.entries(get()).forEach(([k, v]) => { if (form.elements[k]) form.elements[k].value = v }); form.addEventListener('input', () => put(Object.fromEntries(new FormData(form)))); form.addEventListener('submit', () => put({}))
}
$('form.msg')?.addEventListener('submit', e => { e.preventDefault(); const n = $('.note', e.target); n.hidden = false; n.textContent = 'Thanks. On a real site this would go to the pottery. Skerrow is made up, so nothing has been sent.'; e.target.reset() })
if (location.hash) { const t = document.getElementById(location.hash.slice(1)); if (t) { const x = $('details', t); if (x) x.open = true } }
boot.again = () => { const g = load('skerrow-glaze'); if (g && g !== now()) { want = g; paint(g); ring(g) } count(); drawBag() }
}
boot()

/* ---- once only ---- */
document.addEventListener('touchstart', () => {}, {passive: true})  // lets iPhones show the press
addEventListener('pageshow', e => e.persisted && boot.again())
{ let y = scrollY; const f = () => { const d = scrollY - y; document.body.classList.toggle('away', scrollY > 24); if (Math.abs(d) > 10 || scrollY < 60) { document.body.classList.toggle('down', d > 0 && scrollY > 60); y = scrollY } }; addEventListener('scroll', f, {passive: true}); f() }

/* ---- the next page is fetched and its picture made ready before the old one goes, so the screen is never empty ----
   Any trouble at all, and the link simply opens the ordinary way. */
{
  const kept = {}, calm = matchMedia('(prefers-reduced-motion:reduce)').matches, here = u => u.pathname.split('/').pop() || 'index.html'
  let page = here(location), turn = 0; const spots = {}
  const fetchPage = n => kept[n] ||= fetch(n).then(r => { if (!r.ok) throw r.status; return r.text() }).then(t => { const d = new DOMParser().parseFromString(t, 'text/html'); if (!d.querySelector('main')) throw 'no page'; return d }).catch(e => { delete kept[n]; throw e })
  const go = async (n, hash, {back = false, img = null, glaze = document.documentElement.dataset.glaze} = {}) => {
    const mine = ++turn, d = (await fetchPage(n)).cloneNode(true), next = d.querySelector('main'), g = glaze
    next.querySelectorAll('img[data-pot]').forEach(i => i.src = `p/${i.dataset.pot}-${g}.webp`)
    const first = [...next.querySelectorAll('img')].slice(0, 2).map(i => { const x = new Image, s = i.closest('picture')?.querySelector('source'); x.src = s && matchMedia(s.media).matches ? s.getAttribute('srcset') : i.getAttribute('src'); return x.decode().catch(() => {}) })
    await Promise.race([Promise.all(first), new Promise(r => setTimeout(r, 1200))]); if (mine !== turn) return
    const from = img?.isConnected && img.getBoundingClientRect(); spots[page] = scrollY
    document.querySelector('#nav').hidePopover?.()
    document.title = d.title; document.body.dataset.page = d.body.dataset.page; document.body.classList.remove('down')
    for (const s of ['.pill nav', '#nav']) document.querySelectorAll(s + ' a').forEach((a, i) => { const b = d.querySelectorAll(s + ' a')[i]; b?.hasAttribute('aria-current') ? a.setAttribute('aria-current', 'page') : a.removeAttribute('aria-current') })
    document.documentElement.dataset.glaze = g; document.querySelector('main').replaceWith(document.adoptNode(next)); page = n
    const smooth = document.documentElement.style; smooth.scrollBehavior = 'auto'
    boot(); const at = hash && document.getElementById(hash); at ? at.scrollIntoView() : scrollTo(0, back ? spots[n] || 0 : 0); smooth.scrollBehavior = ''
    if (!calm) next.classList.add('in')
    const pot = next.querySelector('.pot'); if (from && pot && !calm) { const to = pot.getBoundingClientRect(); if (to.width) pot.animate([{transformOrigin: '0 0', translate: `${from.left - to.left}px ${from.top - to.top}px`, scale: from.width/to.width}, {transformOrigin: '0 0', translate: '0 0', scale: 1}], {duration: 480, easing: 'cubic-bezier(.22,1,.36,1)'}) }
    next.tabIndex = -1; next.style.outline = 'none'; next.focus({preventScroll: true})
  }
  const own = a => a && !a.target && !a.hasAttribute('download') && a.origin === location.origin && a.pathname.replace(/[^/]*$/, '') === location.pathname.replace(/[^/]*$/, '') && /(^|\/)[\w-]*(\.html)?$/.test(a.pathname) && a.protocol.startsWith('http')
  addEventListener('click', e => {
    const a = e.target.closest?.('a[href]'); if (e.defaultPrevented || e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || !own(a)) return
    const u = new URL(a.href), n = here(u), hash = u.hash.slice(1); if (n === page) { if (hash) return document.querySelector('#nav').hidePopover?.(); e.preventDefault(); document.querySelector('#nav').hidePopover?.(); return scrollTo({top: 0, behavior: calm ? 'auto' : 'smooth'}) }
    e.preventDefault(); if (a.dataset.g) { try { localStorage.setItem('skerrow-glaze', a.dataset.g) } catch {} }
    go(n, hash, {img: a.dataset.to && a.querySelector('img'), glaze: a.dataset.g}).then(() => { try { history.pushState({n}, '', u.href) } catch { try { history.pushState({n}, '') } catch {} } }, () => location.href = u.href)
  })
  try { history.replaceState({n: page}, ''); history.scrollRestoration = 'manual' } catch {}
  addEventListener('popstate', e => { const n = e.state?.n || here(location); if (n !== page) go(n, location.hash.slice(1), {back: true}).catch(() => location.reload()) })
  for (const t of ['pointerover', 'touchstart']) addEventListener(t, e => { const a = e.target.closest?.('a[href]'); if (own(a) && here(new URL(a.href)) !== page) fetchPage(here(new URL(a.href))).catch(() => {}) }, {passive: true})
}
