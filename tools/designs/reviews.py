"""The reviews section every new site uses: a centred heading, a row of quiet cards that goes round, and a link to the source.

section(cards, source, url, count) where each card is {"text", "name", "meta", "stars"}. `stars` and `meta` are optional.
from_facts(f) builds it from facts["reviews"] {count, short, url, quotes [[text, who, stars?]]}.
Only real reviews, word for word, and the source's real name. Stars show only when that reviewer's own rating is known.
"""
import re
from html import escape as e

GOOGLE = "".join(f'<span style="color:{c}">{l}</span>' for l, c in zip("Google", ("#4285F4", "#EA4335", "#FBBC05", "#4285F4", "#34A853", "#EA4335")))
G_ICON = ('<svg viewBox="0 0 48 48" width="22" height="22" aria-hidden="true"><path fill="#4285F4" d="M45.1 24.5c0-1.6-.1-3.1-.4-4.5H24v8.5h11.8a10.1 10.1 0 0 1-4.4 6.6v5.5h7.1c4.2-3.8 6.6-9.5 6.6-16.1z"/>'
          '<path fill="#34A853" d="M24 46c5.9 0 10.9-2 14.5-5.4l-7.1-5.5c-2 1.3-4.5 2.1-7.4 2.1-5.7 0-10.5-3.9-12.3-9H4.4v5.7A22 22 0 0 0 24 46z"/>'
          '<path fill="#FBBC05" d="M11.7 28.2a13.2 13.2 0 0 1 0-8.4v-5.7H4.4a22 22 0 0 0 0 19.8z"/>'
          '<path fill="#EA4335" d="M24 10.8c3.2 0 6.1 1.1 8.4 3.3l6.3-6.3A22 22 0 0 0 4.4 14.1l7.3 5.7c1.8-5.2 6.6-9 12.3-9z"/></svg>')
STAR = '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M10 1.6l2.6 5.3 5.8.8-4.2 4.1 1 5.8L10 14.9l-5.2 2.7 1-5.8L1.6 7.7l5.8-.8z"/></svg>'
PERSON = '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="9" r="4"/><path d="M4 21a8 8 0 0 1 16 0z"/></svg>'
TINTS = ("#DAD3CB", "#CDD6CF", "#D3D2DC", "#DDD0CC", "#CCD6DB")

CSS = """
.rv{background:#F7F7F7;color:#1F1F1F;padding-block:5rem;overflow:hidden}
.rv *{box-sizing:border-box}.rv-in{width:min(1520px,100% - 2.5rem);margin-inline:auto}
.rv h2{margin:0 auto 3rem;max-width:20em;text-align:center;color:#1F1F1F;font-weight:600;font-size:clamp(2rem,3.7vw,3.25rem);line-height:1.12;letter-spacing:-.03em;text-wrap:balance}
.rv-row{--gap:1rem;--n:1.12;display:flex;gap:var(--gap);margin:0;padding:0;list-style:none;overflow-x:auto;scroll-snap-type:x mandatory;scrollbar-width:none;outline-offset:4px}.rv-row::-webkit-scrollbar{display:none}
.rv-row>li{flex:0 0 calc((100% - (var(--n) - 1)*var(--gap))/var(--n));display:flex;flex-direction:column;justify-content:space-between;gap:1.75rem;margin:0;padding:1.5rem;border-radius:.75rem;background:#EFECE9;scroll-snap-align:start;box-shadow:calc(var(--v,0)*22px) 0 16px -8px rgb(150 138 126/calc(var(--a,0)*.3))}
.rv-row blockquote{margin:0;padding:0;border:0;color:#333;font:inherit;font-size:1.0625rem;line-height:1.5;letter-spacing:0;text-wrap:pretty}
.rv-by{display:grid;grid-template-columns:36px minmax(0,1fr) auto;gap:.75rem;align-items:center;color:#1F1F1F}
.rv-av{width:36px;height:36px;border-radius:50%;display:grid;place-items:center;font-weight:600;font-size:.95rem;color:#3A3733}.rv-av svg{width:24px;height:24px;fill:#6B665F}
.rv-by b{display:block;font-weight:700;font-size:1rem;line-height:1.3;overflow-wrap:anywhere}.rv-by small{display:block;font-size:.875rem;line-height:1.35;color:#5C5852}
.rv-st{display:flex;gap:1px;margin-top:2px}.rv-st svg{width:15px;height:15px;fill:#F59E0B}.rv-st .no{fill:#D6D1CB}
.rv-q{align-self:end;font:700 2.75rem/.6 Georgia,serif;height:1.1rem;color:#BDBDBD}
.rv-go{display:flex;justify-content:center;align-items:center;gap:.25rem;margin-top:1.25rem}.rv-go[hidden]{display:none}
.rv-go button{position:relative;width:2.75rem;height:2.75rem;display:grid;place-items:center;padding:0;border:0;border-radius:50%;background:none;color:#1F1F1F;cursor:pointer;transition:background .15s}.rv-go button:hover{background:#EAE6E2}
.rv-go .st::after{content:"";width:.6rem;height:.6rem;border:solid;border-width:2px 0 0 2px;rotate:-45deg;translate:2px 0}.rv-go .st[data-d="1"]::after{rotate:135deg;translate:-2px 0}
.rv-go .ps svg{position:absolute;inset:6px;rotate:-90deg}.rv-go circle{fill:none;stroke:#DDD8D3;stroke-width:3}.rv-go circle+circle{stroke:#1F1F1F;stroke-dasharray:100;stroke-dashoffset:calc(100 - var(--p,0));stroke-linecap:round}
.rv-go .ps i{width:8px;height:9px;border:solid;border-width:0 2.5px}.rv-go .ps[aria-pressed=true] i{width:0;height:0;border-width:5px 0 5px 8px;border-color:transparent transparent transparent currentColor;margin-left:2px}
.rv-more{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:.4rem;width:max-content;max-width:100%;min-height:2.75rem;margin:1.75rem auto 0;font-size:.9375rem;color:#555;text-decoration:none}a.rv-more:hover{text-decoration:underline;text-underline-offset:4px}
.rv :focus-visible{outline:3px solid #1F1F1F;outline-offset:3px}
@media(min-width:44rem){.rv-row{--n:3}}@media(min-width:75rem){.rv-row{--n:5}}
.rv-row[data-n="2"]{--n:1.12}.rv-row.few{justify-content:center}
@media(min-width:44rem){.rv-row[data-n="2"]{--n:2;max-width:56rem;margin-inline:auto}}@media(min-width:75rem){.rv-row[data-n="3"]{--n:3;max-width:80rem;margin-inline:auto}.rv-row[data-n="4"]{--n:4}}
.rv-row.live{overflow:hidden;cursor:grab;touch-action:pan-y;user-select:none;-webkit-user-select:none;padding-block:4px}.rv-row.live:active{cursor:grabbing}.rv-row.live>li{will-change:transform}
"""

# The row goes round for ever: `pos` is the card at the left edge. Without this script, or with reduced motion, it is an ordinary swipe row.
JS = """
document.querySelectorAll('.rv').forEach(sec=>{const row=sec.querySelector('.rv-row'),L=[...row.children],n=L.length,bar=sec.querySelector('.rv-go'),ps=bar.querySelector('.ps'),calm=matchMedia('(prefers-reduced-motion:reduce)').matches;
let pos=0,to=0,from=0,t0=0,wait=0,off=false,over=false,seen=false,drag=null,prev=0,lp=0,w=1,live=false,raf=0;
const fit=()=>{const c=getComputedStyle(row);w=L[0].offsetWidth+parseFloat(c.columnGap);const shows=Math.round(parseFloat(c.getPropertyValue('--n'))),more=n>shows;live=more&&n>shows+1&&!calm;row.classList.toggle('live',live);row.classList.toggle('few',!more);bar.hidden=!more;ps.hidden=!live;if(!live){L.forEach(l=>{l.style.transform='';l.inert=false})}else{row.scrollLeft=0;draw()}wake()};
const draw=()=>{const v=Math.max(-1,Math.min(1,(pos-lp)*12)),W=row.clientWidth;lp=pos;row.style.setProperty('--v',v.toFixed(2));row.style.setProperty('--a',Math.abs(v).toFixed(2));L.forEach((l,i)=>{const s=((i-pos+1)%n+n)%n-1;l.style.transform=`translateX(${((s-i)*w).toFixed(1)}px)`;l.inert=s*w>W-w*.5||s<-.5})};
const go=d=>{if(!live){row.scrollBy({left:d*w,behavior:calm?'auto':'smooth'});return}from=pos;to=Math.round(to)+d;t0=performance.now();wait=0;wake()};
const tick=now=>{raf=0;const dt=Math.min(60,now-prev);prev=now;if(!live||!seen)return;
 if(!drag){if(pos!==to){const k=Math.min(1,(now-t0)/680);pos=k<1?from+(to-from)*(1-(1-k)**3):to;draw()}else{if(lp!==pos)draw();if(!off&&!over){wait+=dt;if(wait>5200)go(1)}}}
 ps.style.setProperty('--p',pos===to?Math.min(100,wait/52).toFixed(1):0);raf=requestAnimationFrame(tick)};
const wake=()=>{if(live&&seen&&!raf){prev=performance.now();raf=requestAnimationFrame(tick)}};
row.onpointerdown=e=>{if(!live||e.button)return;drag={x:e.clientX,p:pos,t:[]};row.setPointerCapture(e.pointerId)};
row.onpointermove=e=>{if(!drag)return;drag.t.push([e.timeStamp,e.clientX]);if(drag.t.length>5)drag.t.shift();pos=drag.p-(e.clientX-drag.x)/w;draw()};
row.onpointerup=row.onpointercancel=e=>{if(!drag)return;const a=drag.t[0],b=drag.t.at(-1),v=a&&b&&b[0]>a[0]?(b[1]-a[1])/(b[0]-a[0]):0,moved=pos-drag.p;drag=null;from=pos;to=Math.round(pos);if(to===Math.round(pos-moved)&&(Math.abs(v)>.35||Math.abs(moved)>.22))to+=Math.sign(moved);t0=performance.now();wait=0;wake()};
row.onkeydown=e=>{const d={ArrowRight:1,ArrowLeft:-1}[e.key];if(d&&live){e.preventDefault();go(d)}};
row.onpointerenter=e=>{if(e.pointerType==='mouse')over=true};row.onpointerleave=()=>{over=false};row.onfocus=()=>{if(row.matches(':focus-visible'))over=true};row.onblur=()=>{over=false};
bar.querySelectorAll('.st').forEach(b=>b.onclick=()=>go(+b.dataset.d));ps.onclick=()=>{off=!off;ps.setAttribute('aria-pressed',off);ps.setAttribute('aria-label',off?'Play the reviews':'Pause the reviews')};
new IntersectionObserver(([x])=>{seen=x.isIntersecting;wake()}).observe(row);new ResizeObserver(fit).observe(sec);sec.reviews=()=>({pos,to,off,over,live})});
"""


def over(count):
    """260 -> 'Over 250', 32 -> 'Over 30'. Always truly below the count; small counts are given exactly."""
    if not count:
        return ""
    step = 50 if count > 100 else 10
    low = (count - 1) // step * step
    return f"Over {low}" if low >= 20 else str(count)


def heading(count, source):
    who = GOOGLE if source == "Google" else e(source)
    return f"{over(count)} reviews on {who} from our customers" if count and count >= 10 else "What our customers say"


def card(c, i):
    name, stars = c["name"], c.get("stars")
    known = name and "customer" not in name.lower()
    initial = re.sub(r"^(mrs?|ms|miss|dr)\.? ", "", name or "", flags=re.I)[:1].upper()
    face = f'<span class="rv-av" style="background:{TINTS[i % 5]}" aria-hidden="true">{e(initial) if known else PERSON}</span>'
    row = f'<span class="rv-st" role="img" aria-label="{stars} out of 5 stars">{"".join(STAR if k < stars else STAR.replace("<svg", chr(60) + "svg class=" + chr(34) + "no" + chr(34)) for k in range(5))}</span>' if stars else ""
    meta = f'<small>{e(c["meta"])}</small>' if c.get("meta") else ""
    return f'<li><blockquote>{e(c["text"], quote=False)}</blockquote><div class="rv-by">{face}<span><b>{e(name or "Customer")}</b>{row}{meta}</span><span class="rv-q" aria-hidden="true">”</span></div></li>'


def section(cards, source, url=None, count=None, note=None, title=None, scripts=True):
    if not cards:
        return ""
    icon = G_ICON if source == "Google" else ""
    more = (f'<a class="rv-more" href="{e(url)}" rel="nofollow">{icon}Read more on {e(source)}</a>' if url
            else f'<p class="rv-more">{icon}{e(note)}</p>' if note else "")
    ring = '<svg viewBox="0 0 36 36" aria-hidden="true"><circle cx="18" cy="18" r="15.9"/><circle cx="18" cy="18" r="15.9"/></svg><i></i>'
    return f"""<section class="rv" id="reviews" aria-labelledby="rv-h"><style>{CSS}</style><div class="rv-in"><h2 id="rv-h">{title or heading(count, source)}</h2>
<ul class="rv-row" data-n="{len(cards)}" tabindex="0" aria-label="Customer reviews">{"".join(card(c, i) for i, c in enumerate(cards))}</ul>
<div class="rv-go" hidden><button class="st" type="button" data-d="-1" aria-label="Previous review"></button><button class="ps" type="button" aria-pressed="false" aria-label="Pause the reviews">{ring}</button><button class="st" type="button" data-d="1" aria-label="Next review"></button></div>
{more}</div>{f"<script>{JS}</script>" if scripts else ""}</section>"""


def from_facts(f, title=None):
    r = f.get("reviews") or {}
    source, cards = r.get("short") or "Which?", []
    for q in r.get("quotes", []):
        who = q[1].split(". ")[0]
        name, _, meta = who.partition(", ")
        if "website" in q[1] and "website" not in who:
            meta = ", ".join(x for x in (meta, "from their website") if x)
        cards.append({"text": q[0], "name": name, "meta": meta, "stars": q[2] if len(q) > 2 else None})
    return section(cards, source, r.get("url"), r.get("count"), title=title)
