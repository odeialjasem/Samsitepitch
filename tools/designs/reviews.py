"""The reviews section every new site uses: a centred heading, a row of quiet cards that goes round, and a link to the source.

section(cards, source, url, count) where each card is {"text", "name", "meta", "stars", "photo"}. Only text and name are needed.
`photo` is for made-up example firms, or a picture that reviewer agreed to. Real people without one get their initial, never a stock face.
from_facts(f) builds it from facts["reviews"] {count, short, url, quotes [[text, who, stars?]]}. With 2 or more comments it's a button that opens the cards full screen.
Only real reviews, word for word, and the source's real name. Stars show only when that reviewer's own rating is known.
"""
import re
from html import escape as e

from designs.parts import photo

GOOGLE = '<span class="rv-gg">' + "".join(f'<span style="color:{c}">{l}</span>' for l, c in zip("Google", ("#4285F4", "#EA4335", "#FBBC05", "#4285F4", "#34A853", "#EA4335"))) + "</span>"
G_ICON = ('<svg viewBox="0 0 48 48" width="22" height="22" aria-hidden="true"><path fill="#4285F4" d="M45.1 24.5c0-1.6-.1-3.1-.4-4.5H24v8.5h11.8a10.1 10.1 0 0 1-4.4 6.6v5.5h7.1c4.2-3.8 6.6-9.5 6.6-16.1z"/>'
          '<path fill="#34A853" d="M24 46c5.9 0 10.9-2 14.5-5.4l-7.1-5.5c-2 1.3-4.5 2.1-7.4 2.1-5.7 0-10.5-3.9-12.3-9H4.4v5.7A22 22 0 0 0 24 46z"/>'
          '<path fill="#FBBC05" d="M11.7 28.2a13.2 13.2 0 0 1 0-8.4v-5.7H4.4a22 22 0 0 0 0 19.8z"/>'
          '<path fill="#EA4335" d="M24 10.8c3.2 0 6.1 1.1 8.4 3.3l6.3-6.3A22 22 0 0 0 4.4 14.1l7.3 5.7c1.8-5.2 6.6-9 12.3-9z"/></svg>')
STAR = '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M10 1.6l2.6 5.3 5.8.8-4.2 4.1 1 5.8L10 14.9l-5.2 2.7 1-5.8L1.6 7.7l5.8-.8z"/></svg>'
PERSON = '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="9" r="4"/><path d="M4 21a8 8 0 0 1 16 0z"/></svg>'
TINTS = ("#F3E3CF", "#EADFD0", "#F1DDD0", "#E6E1CF", "#F0E6DA")

CSS = """
.rv{background:var(--rv-bg,#FAF8F5);color:var(--rv-on,#1C1917);padding-block:5rem;overflow:hidden}
.rv *{box-sizing:border-box}
.rv .rv-in h2{margin:0 auto 2rem;padding-inline:1.25rem;max-width:22em;text-align:center;color:inherit;font-weight:var(--rv-w,500);font-size:clamp(2rem,3.7vw,3.25rem);font-optical-sizing:auto;line-height:1.15;letter-spacing:var(--track,-.025em);text-wrap:balance}.rv .rv-in h2 b{font-weight:700}.rv .rv-in h2:has(+.rv-avg){margin-bottom:1rem}
.rv-avg{display:flex;flex-wrap:wrap;justify-content:center;align-items:center;gap:.3rem .5rem;margin:0 auto 1.5rem;padding-inline:1.25rem;text-align:center;max-width:none;font-size:1.0625rem;color:inherit}.rv-avg b{font-weight:700}
.rv-all{position:relative;display:inline-flex}.rv-all span{display:flex;gap:2px}.rv-all svg{flex:none;width:18px;height:18px;fill:var(--rv-soft,#E7E0D8)}.rv-all .rv-on{position:absolute;inset:0 auto 0 0;overflow:hidden}.rv-all .rv-on svg{fill:#F59E0B}
.rv-row{--gap:1.25rem;--n:1.25;--fade:8%;display:grid;grid-auto-flow:column;grid-auto-columns:calc((100% - (var(--n) - 1)*var(--gap))/var(--n));gap:var(--gap);max-width:120rem;margin:0 auto;padding:2rem 0 3.5rem;list-style:none;overflow-x:auto;scroll-snap-type:x mandatory;scrollbar-width:none;outline-offset:-4px;-webkit-mask-image:linear-gradient(to right,transparent,#000 var(--fade),#000 calc(100% - var(--fade)),transparent);mask-image:linear-gradient(to right,transparent,#000 var(--fade),#000 calc(100% - var(--fade)),transparent)}.rv-row::-webkit-scrollbar{display:none}
.rv-row>li{position:relative;display:grid;margin:0;scroll-snap-align:center}
.rv-card{position:relative;display:flex;flex-direction:column;justify-content:space-between;gap:1.5rem;min-width:0;padding:1.5rem;border:1px solid var(--rv-line,#EDE8E1);border-radius:var(--rv-r,16px);background:#FFF;box-shadow:0 10px 30px -5px rgb(28 25 23/.05);rotate:-1.5deg;transition:rotate .25s cubic-bezier(.22,1,.36,1),translate .25s cubic-bezier(.22,1,.36,1),scale .25s cubic-bezier(.22,1,.36,1)}.rv-row>li:nth-child(even)>.rv-card{rotate:1.5deg}
.rv-row blockquote{margin:0;padding:0;border:0;color:#292524;font:inherit;font-size:1.0625rem;line-height:1.5;letter-spacing:0;text-wrap:pretty;overflow-wrap:anywhere}
.rv-by{display:grid;grid-template-columns:36px minmax(0,1fr) auto;gap:.75rem;align-items:center;color:#1C1917}
.rv-av{width:36px;height:36px;border-radius:50%;display:grid;place-items:center;overflow:hidden;font-weight:600;font-size:.95rem;color:#57432F;box-shadow:0 0 0 1px #FFF,0 0 0 2px #E7DFD5}.rv-av img{width:36px;height:36px;object-fit:cover}.rv-av svg{width:24px;height:24px;fill:#8A7763}
.rv-by b{display:block;font-weight:700;font-size:1rem;line-height:1.3;overflow-wrap:anywhere}.rv-tag{display:block;margin:0 0 .5rem;font-size:.875rem;line-height:1.35;color:#6B645C}
.rv-st{display:flex;gap:1px;margin-top:2px}.rv-st svg{width:15px;height:15px;fill:#F59E0B}.rv-st .no{fill:#E7E0D8}
.rv-q{align-self:end;font:700 2.5rem/.6 Georgia,serif;height:1rem;color:var(--rv-mark,#57534E)}
.rv-go{position:relative;display:flex;align-items:center;gap:.25rem;width:max-content;margin:0 auto}.rv-go[hidden],.rv-go [hidden]{display:none!important}
.rv-go button{width:2.75rem;height:2.75rem;display:grid;place-items:center;padding:0;border:0;border-radius:50%;background:none;color:inherit;cursor:pointer;transition:background .15s cubic-bezier(.22,1,.36,1),scale .15s cubic-bezier(.22,1,.36,1)}.rv-go button:hover{background:var(--rv-soft,#F0EBE4)}.rv-go button:active{scale:.94}
.rv-go .st::after{content:"";width:.6rem;height:.6rem;border:solid;border-width:2px 0 0 2px;rotate:-45deg;translate:2px 0;transition:translate .2s cubic-bezier(.22,1,.36,1)}.rv-go .st[data-d="1"]::after{rotate:135deg;translate:-2px 0}.rv-go .st:active::after{translate:-3px 0}.rv-go .st[data-d="1"]:active::after{translate:3px 0}
.rv-bar{width:7.5rem;height:2.75rem;display:grid;align-items:center;cursor:pointer}.rv-bar span{height:4px;border-radius:4px;background:var(--rv-soft,#E7E0D8);overflow:hidden}.rv-bar i{display:block;height:100%;width:calc(100%/var(--c));border-radius:4px;background:currentColor;transform:translateX(calc(var(--at,0)*100%));transition:transform .35s cubic-bezier(.22,1,.36,1)}
.rv-go .ps{position:absolute;left:100%}.rv-go .ps i{width:9px;height:10px;border:solid;border-width:0 3px}.rv-go .ps[aria-pressed=true] i{width:0;height:0;border-width:5px 0 5px 9px;border-color:transparent transparent transparent currentColor;margin-left:2px}
.rv-more{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:.5rem;width:max-content;max-width:100%;min-height:2.75rem;margin:1.5rem auto 0;padding-inline:1rem;font-size:.9375rem;color:var(--rv-on,#57534E);text-align:center;text-decoration:none;transition:scale .15s cubic-bezier(.22,1,.36,1)}a.rv-more:hover>span{text-decoration:underline;text-decoration-thickness:1px;text-underline-offset:4px}a.rv-more:active{scale:.97}
.rv :focus-visible{outline:3px solid currentColor;outline-offset:3px}.rv .rv-row:focus-visible{outline-offset:-4px;border-radius:16px}
@media(min-width:44rem){.rv-row{--n:2.7}.rv-row[data-n="2"]{--n:2;--fade:0%;max-width:56rem;padding-inline:1.25rem}}
@media(min-width:75rem){.rv-row{--n:4.7}.rv-row[data-n="3"]{--n:3;--fade:0%;max-width:78rem;padding-inline:1.25rem}.rv-row[data-n="4"]{--n:4;--fade:0%;max-width:94rem;padding-inline:1.25rem}}
.rv-row[data-n="1"]{--n:1;--fade:0%;max-width:32rem;padding-inline:1.25rem}
.rv-row.on{overflow:visible;overflow-x:clip;cursor:grab;touch-action:pan-y;user-select:none;-webkit-user-select:none}.rv-row.on:active{cursor:grabbing}.rv-row.on>li{will-change:transform}
.rv-row.on{position:relative;-webkit-mask-image:none;mask-image:none}.rv-row.on::before,.rv-row.on::after{content:"";position:absolute;z-index:2;inset-block:0;left:0;width:var(--fade);background:linear-gradient(90deg,var(--rv-bg,#FAF8F5),transparent);pointer-events:none}.rv-row.on::after{left:auto;right:0;transform:scaleX(-1)}
.rv-tr{position:absolute;inset-block:7%;width:4.5rem;left:calc(100% - 6px);border-radius:0 40% 40% 0/0 50% 50% 0;background:linear-gradient(90deg,var(--rv-trail,#DED3C6),transparent);opacity:0;pointer-events:none;will-change:opacity}.rv-row.on[data-to="-1"] .rv-tr{left:auto;right:calc(100% - 6px);transform:scaleX(-1)}
.rv-row.on>li:active>.rv-card{scale:.985}
@media(hover:hover){.rv .rv-row>li:hover>.rv-card{rotate:0deg;translate:0 -4px;scale:1.01}.rv .rv-row.on>li:active>.rv-card{scale:.985}}
@media(prefers-reduced-motion:reduce){.rv-card,.rv-go button,.rv-go .st::after,.rv-bar i,a.rv-more{transition:none}}
"""

# The cards ride over a gentle hill, each with its own hand-placed tilt. Each has its own spring (`p` place, `u` speed) and sets off a moment after the one before; `to` is the card at the top.
# Only transform and opacity change while it moves, and nothing runs while it is still: blurred copies and a mask here halved the frame rate (22 Dec 2026).
# Arrows and taps settle without a wobble; only a flick carries a slight bounce. A new press always picks up from where the cards are.
# Without this script it is an ordinary swipe row. With reduced motion the curve stays and the arrows fade.
JS = """
document.querySelectorAll('.rv').forEach(sec=>{const row=sec.querySelector('.rv-row'),L=[...row.children],n=L.length,bar=sec.querySelector('.rv-go'),ps=bar.querySelector('.ps'),line=bar.querySelector('.rv-bar'),calm=matchMedia('(prefers-reduced-motion:reduce)').matches;if(n<2)return;
const p=L.map(()=>0),g=L.map(()=>0),u=L.map(()=>0),v=L.map(()=>0),lag=L.map(()=>0),S=L.map(()=>0),half=n/2;
const T=L.map(l=>{const t=document.createElement('span');t.className='rv-tr';l.prepend(t);return t}),was=L.map(()=>({}));
let to=0,z=1,busy=false,timer=0,off=false,over=false,seen=false,drag=null,prev=0,w=1,shows=1,sh=0,th=0,R=1,auto=false,raf=0;
const at=i=>((i-p[i]+sh+half)%n+n)%n-half;
const draw=()=>{L.forEach((l,i)=>{const s=S[i]=at(i),a=s*th,x=R*Math.sin(a),y=R*(1-Math.cos(a)),k=Math.abs(v[i]),edge=Math.min(1,(half-Math.abs(s))*4);
 l.style.transform=`translate(${(x+row.mid-i*w).toFixed(2)}px,${y.toFixed(2)}px) scale(${(1+k*.045).toFixed(4)},${(1-k*.018).toFixed(4)})`;
 const o=edge.toFixed(2),t=(k*.5).toFixed(2),h=Math.abs(s)>shows/2+.1||edge<.5,b=was[i];if(b.o!==o)l.style.opacity=b.o=o;if(b.t!==t)T[i].style.opacity=b.t=t;if(b.h!==h)l.inert=b.h=h})};
const fit=()=>{if(!row.clientWidth)return;row.classList.add('on');const c=getComputedStyle(row),cw=L[0].offsetWidth;w=cw+parseFloat(c.columnGap);shows=Math.min(n,Math.round(parseFloat(c.getPropertyValue('--n'))));auto=n>shows&&!calm;sh=n===shows&&n%2===0?.5:0;
 th=(shows>3?3.2:shows>1?4:5)*Math.PI/180;R=w/th;row.mid=(row.clientWidth-parseFloat(c.paddingLeft)*2-cw)/2;row.style.paddingBottom=Math.ceil(R*(1-Math.cos(th*(shows-1)/2))+52)+'px';bar.hidden=false;ps.hidden=!auto;draw();wake()};
const aim=(t,wave)=>{const d=Math.sign(t-to)||1;to=t;row.dataset.to=d;line.style.setProperty('--at',(to%n+n)%n);if(calm){p.fill(to);draw();row.animate([{opacity:.2},{opacity:1}],{duration:180,easing:'ease-out'});return}
 L.forEach((l,i)=>{lag[i]=wave?Math.max(0,Math.min(shows,d*S[i]+(shows-1)/2))*38:0});z=wave?1:.8;busy=true;wake()};
const go=d=>aim(to+d,true);
const tick=now=>{raf=0;const dt=Math.max(4,Math.min(60,now-prev));prev=now;if(!seen)return;
 if(drag||busy){let still=!drag;L.forEach((l,i)=>{const was=p[i];if(drag)p[i]=drag.p[i]-drag.d/w;else{if((lag[i]-=dt)<=0)g[i]=to;for(let h=dt/1000;h>0;h-=.004){const e=Math.min(h,.004);u[i]+=(-225*(p[i]-g[i])-30*z*u[i])*e;p[i]+=u[i]*e}if(g[i]!==to||Math.abs(p[i]-to)>.0008||Math.abs(u[i])>.01)still=false;else{p[i]=to;u[i]=0}}
  const sp=Math.max(-1,Math.min(1,(p[i]-was)/dt*230));v[i]+=(sp-v[i])*.45;if(drag)u[i]=(p[i]-was)/dt*1000;if(Math.abs(v[i])>.01)still=false;else v[i]=0});if(drag&&Math.abs(v[0])>.03)row.dataset.to=v[0]>0?1:-1;busy=!still;draw()}
 if(busy||drag)raf=requestAnimationFrame(tick);else rest()};
const rest=()=>{clearTimeout(timer);if(auto&&seen)timer=setTimeout(()=>off||over||busy||drag?rest():go(1),5200)};
const wake=()=>{clearTimeout(timer);if(seen&&!raf){prev=performance.now();raf=requestAnimationFrame(tick)}};
row.onpointerdown=e=>{if(e.button)return;drag={x:e.clientX,d:0,p:[...p],t:[]};row.setPointerCapture(e.pointerId);wake()};
row.onpointermove=e=>{if(!drag)return;drag.t.push([e.timeStamp,e.clientX]);if(drag.t.length>5)drag.t.shift();drag.d=e.clientX-drag.x};
row.onpointerup=row.onpointercancel=e=>{if(!drag)return;const g=drag;drag=null;const m=-g.d/w;L.forEach((l,i)=>p[i]=g.p[i]+m);
 if(Math.abs(g.d)<6){const i=L.indexOf(document.elementFromPoint(e.clientX,e.clientY)?.closest('.rv-row>li')),s=i<0?0:S[i],k=Math.round(Math.abs(s)+.05)*Math.sign(s);if(e.type==='pointerup'&&k){go(k);return}aim(to);return}
 const a=g.t[0],b=g.t.at(-1),sp=a&&b&&b[0]>a[0]?(b[1]-a[1])/(b[0]-a[0]):0;let t=Math.round(to+m);if(t===to&&(Math.abs(sp)>.35||Math.abs(m)>.22))t+=Math.sign(m);aim(t)};
row.onkeydown=e=>{const d={ArrowRight:1,ArrowLeft:-1}[e.key];if(d){e.preventDefault();go(d)}};
row.onpointerenter=e=>{if(e.pointerType==='mouse')over=true};row.onpointerleave=()=>{over=false};row.onfocus=()=>{if(row.matches(':focus-visible'))over=true};row.onblur=()=>{over=false};
line.onclick=e=>{const b=line.getBoundingClientRect(),k=Math.min(n-1,Math.floor((e.clientX-b.left)/b.width*n))-(to%n+n)%n;if(k)go(k>half?k-n:k<-half?k+n:k)};
bar.querySelectorAll('.st').forEach(b=>b.onclick=()=>go(+b.dataset.d));ps.onclick=()=>{off=!off;ps.setAttribute('aria-pressed',off);ps.setAttribute('aria-label',off?'Play the reviews':'Pause the reviews')};
new IntersectionObserver(([x])=>{seen=x.isIntersecting;seen?wake():clearTimeout(timer)}).observe(row);new ResizeObserver(fit).observe(sec);sec.reviews=()=>({pos:p[0],to,off,over,auto,busy,shows,s:S.map(x=>+x.toFixed(2))})});
"""

# The button and the full-screen page it opens (O, 22 Dec 2026). The page takes each site's own colours, font and corners; the cards and their movement stay the same.
# The button is a pane of smoky glass on a photo, like Norman's and Darren's pages (O likes those; never a flat block of colour). Its backing grows in one plain tone (a full-screen gradient or photo halves the frame rate while it moves), the photo fades in after, so only transform and opacity move. Back, Escape and Close all shut it. Without JavaScript the link still opens it.
OPEN_CSS = """
.rv-ask,.rv-page{--rv-bg:var(--dark,#2B2D30);--rv-on:#fff;--rv-soft:rgb(255 255 255/.24);--rv-line:transparent;--rv-r:14px;--rv-w:var(--dw,700);--rv-mark:var(--brand,#57534E);--rv-trail:rgb(255 255 255/.45);
--rv-a:color-mix(in srgb,var(--rv-bg) 72%,#A8A39C);--rv-b:color-mix(in srgb,var(--rv-bg) 90%,#A8A39C);--rv-glass:linear-gradient(168deg,color-mix(in srgb,var(--rv-a) 86%,transparent),color-mix(in srgb,var(--rv-b) 91%,transparent) 45%,color-mix(in srgb,var(--rv-bg) 95%,transparent))}
main>.rv-ask{position:relative;display:grid;align-items:end;min-height:min(44rem,92svh);padding:16rem 1.25rem 1.5rem;overflow:hidden}
.rv-ask>img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.rv-open{position:relative;display:grid;gap:1.4rem;width:100%;max-width:1280px;margin-inline:auto;padding:1.5rem 1.4rem;border-radius:var(--rv-r);background:var(--rv-glass);color:#fff;text-decoration:none;cursor:pointer;-webkit-tap-highlight-color:transparent;transition:transform .2s cubic-bezier(.22,1,.36,1)}
.rv-open::before{content:"";position:absolute;inset:0;border-radius:inherit;border:1px solid rgb(255 252 248/.9);-webkit-mask:linear-gradient(#000,transparent 34%);mask:linear-gradient(#000,transparent 34%);pointer-events:none}
.rv-open:active{transform:scale(.985)}.rv-open:focus-visible{outline:3px solid #fff;outline-offset:4px}
.rv-say{display:block;max-width:28em;font-weight:400;font-size:clamp(1.35rem,2vw,1.75rem);line-height:1.35;letter-spacing:-.015em;text-wrap:pretty;overflow-wrap:anywhere}
.rv-from{display:block;margin-top:.7rem;font-size:1rem;opacity:.86}
.rv-side{display:grid;gap:1rem;justify-items:start}
.rv-side .rv-avg{display:grid;grid-template-columns:auto auto 1fr;gap:.1rem .7rem;margin:0;padding:0;text-align:left;font-size:1rem}.rv-side .rv-avg>span:first-child{display:contents}.rv-side .rv-avg b{font-size:2.6rem;font-weight:300;line-height:1.05;letter-spacing:-.04em;font-variant-numeric:tabular-nums}.rv-side .rv-of{grid-column:1/-1}
.rv-cta{display:inline-flex;align-items:center;gap:.7rem;min-height:3rem;padding:0 1.25rem;border-radius:8px;background:#fff;color:#1D1E20;font-weight:700}
.rv-cta i{width:.85rem;height:.85rem;background:linear-gradient(currentColor,currentColor) 50%/100% 2px no-repeat,linear-gradient(currentColor,currentColor) 50%/2px 100% no-repeat;transition:transform .3s cubic-bezier(.22,1,.36,1)}
@media(hover:hover){.rv-open:hover .rv-cta i{transform:rotate(90deg)}}
@media(min-width:60rem){main>.rv-ask{padding:12rem max(1.25rem,(100vw - 1280px)/2) 4rem}.rv-open{width:min(27rem,100%);margin:0;padding:1.9rem 2rem 2rem;gap:1.75rem}}
.rv-page{position:fixed;inset:0;z-index:99;width:100%;height:100%;max-width:none;max-height:none;margin:0;padding:0;border:0;background:none;color:#fff;overflow:hidden auto;overscroll-behavior:contain}.rv-page::backdrop{background:none}.rv-page:target{display:block}
.rv-sheet{position:fixed;inset:0;background:var(--rv-b);transform-origin:0 0}
.rv-fade{position:relative;display:grid;min-height:100%}.rv-back{position:absolute;inset:0;pointer-events:none;will-change:opacity;contain:strict}.rv-back::after{content:"";position:absolute;inset:0;background:linear-gradient(168deg,color-mix(in srgb,var(--rv-a) 66%,transparent),color-mix(in srgb,var(--rv-b) 72%,transparent) 45%,color-mix(in srgb,var(--rv-bg) 80%,transparent))}.rv-back img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.rv-page .rv{position:relative;display:grid;align-content:safe center;min-height:100%;padding-block:4.75rem 2rem;background:none}.rv-page .rv-in{min-width:0}
.rv-page .rv-row.on::before,.rv-page .rv-row.on::after{display:none}
.rv-page .rv-card{color:#1C1917;box-shadow:0 18px 40px -12px rgb(0 0 0/.45)}.rv-page .rv-q{opacity:.75}.rv-page h2 .rv-gg{padding:0 .16em;border-radius:.18em;background:#fff}
.rv-shut{position:absolute;z-index:3;top:1rem;right:max(1rem,(100vw - 1280px)/2);display:inline-flex;align-items:center;gap:.6rem;min-height:2.9rem;padding:0 1.1rem;border-radius:10px;color:#fff;font-weight:700;text-decoration:none;background:linear-gradient(168deg,rgb(255 255 255/.24),rgb(255 255 255/.1));box-shadow:inset 0 1px 0 rgb(255 255 255/.6),inset 0 0 0 1px rgb(255 255 255/.2)}
.rv-shut::before{content:"";width:.85rem;height:.85rem;background:linear-gradient(currentColor,currentColor) 50%/100% 2px no-repeat,linear-gradient(currentColor,currentColor) 50%/2px 100% no-repeat;rotate:45deg}.rv-shut:active{scale:.97}.rv-shut:focus-visible{outline:3px solid #fff;outline-offset:3px}
.rv-ring{display:flex;align-items:center;justify-content:center;width:max-content;max-width:calc(100% - 2.5rem);min-height:3.1rem;margin:1.25rem auto 0;padding:0 1.5rem;border-radius:8px;background:#fff;color:#1C1917;font-weight:700;text-align:center;text-decoration:none}.rv-ring:active{scale:.98}
html:has(.rv-page[open]){overflow:hidden}
@media(max-height:46rem){.rv-page .rv{padding-block:4.25rem 1.25rem}.rv-page .rv-in h2{font-size:clamp(1.6rem,2.8vw,2.4rem)}.rv-page .rv-row{padding-top:1rem}.rv-page .rv-more{margin-top:.5rem}.rv-page .rv-ring{margin-top:.5rem}}
@media(prefers-reduced-motion:reduce){.rv-open,.rv-cta i{transition:none}}
"""

OPEN_JS = """
document.querySelectorAll('.rv-page').forEach(page=>{const open=document.querySelector('.rv-open'),sheet=page.querySelector('.rv-sheet'),body=page.querySelector('.rv'),back=page.querySelector('.rv-back'),shut=page.querySelector('.rv-shut'),calm=matchMedia('(prefers-reduced-motion:reduce)').matches,ease='cubic-bezier(.22,1,.36,1)';let on=false,runs=[];
open.setAttribute('role','button');open.setAttribute('aria-haspopup','dialog');shut.setAttribute('role','button');
const from=()=>{const b=open.getBoundingClientRect();return`translate(${b.left}px,${b.top}px) scale(${b.width/innerWidth},${b.height/innerHeight})`};
const stop=()=>{if(back)back.style.visibility='';const now=[getComputedStyle(sheet).transform,getComputedStyle(body).opacity];runs.forEach(r=>r.cancel());runs=[];return now};
const show=()=>{if(on)return;on=true;const now=page.open?stop():null;if(!page.open){page.showModal();page.scrollTop=0;history.pushState({rv:1},'')}
 if(calm){runs=[page.animate([{opacity:0},{opacity:1}],160)];return}
 runs=[sheet.animate([{transform:now?now[0]:from()},{transform:'none'}],{duration:420,easing:ease}),body.animate([{opacity:now?now[1]:0},{opacity:1}],{duration:260,delay:now?0:130,fill:'backwards',easing:'ease-out'}),shut.animate([{opacity:0},{opacity:1}],{duration:200,delay:200,fill:'backwards'})];if(back)runs.push(back.animate([{opacity:0},{opacity:1}],{duration:320,delay:now?0:340,fill:'backwards',easing:'ease-out'}));
 if(!now)body.querySelectorAll('.rv-card').forEach((c,i)=>runs.push(c.animate([{translate:'0 48px'},{translate:'0 0'}],{duration:460,delay:130+Math.min(i,5)*45,fill:'backwards',easing:ease})))};
const hide=()=>{if(!on)return;on=false;const now=stop(),done=()=>{if(on)return;runs.forEach(r=>r.cancel());runs=[];page.close();open.focus({preventScroll:true})};
 if(calm){done();return}
 const s=sheet.animate([{transform:now[0]},{transform:from()}],{duration:240,easing:'cubic-bezier(.5,0,.2,1)',fill:'forwards'});runs=[s,body.animate([{opacity:now[1]},{opacity:0}],{duration:90,fill:'forwards'}),shut.animate([{opacity:1},{opacity:0}],{duration:90,fill:'forwards'})];if(back)back.style.visibility='hidden';s.onfinish=()=>{done();if(back)back.style.visibility=''}};
const leave=()=>{if(history.state?.rv)history.back();else hide()};
open.onclick=e=>{e.preventDefault();show()};open.onkeydown=e=>{if(e.key===' '){e.preventDefault();show()}};shut.onclick=e=>{e.preventDefault();leave()};shut.onkeydown=e=>{if(e.key===' '){e.preventDefault();leave()}};
page.addEventListener('cancel',e=>{e.preventDefault();leave()});addEventListener('popstate',e=>{if(on&&!e.state?.rv)hide();else if(!on&&e.state?.rv)history.back()});
if(location.hash==='#reviews-all')history.replaceState(null,'','#reviews');page.expand=()=>on});
"""


def over(count):
    """260 -> 'Over 250+', 32 -> 'Over 30+'. Always truly below the count; small counts are given exactly."""
    if not count:
        return ""
    step = 50 if count > 100 else 10
    low = (count - 1) // step * step
    return f"Over {low}+" if low >= 20 else str(count)


def heading(count, source):
    who, n = GOOGLE if source == "Google" else e(source), over(count or 0).split(" ")[-1]
    return f"{over(count).replace(str(n), f'<b>{n}</b>')} reviews on {who} from our customers" if count and count >= 10 else "What our customers say"


def card(c, i):
    name, stars = c["name"], c.get("stars")
    known = name and "customer" not in name.lower()
    initial = re.sub(r"^(mrs?|ms|miss|dr)\.? ", "", name or "", flags=re.I)[:1].upper()
    face = f'<span class="rv-av"><img src="{e(c["photo"])}" width="36" height="36" alt="" loading="lazy" decoding="async"></span>' if c.get("photo") else f'<span class="rv-av" style="background:{TINTS[i % 5]}" aria-hidden="true">{e(initial) if known else PERSON}</span>'
    row = f'<span class="rv-st" role="img" aria-label="{stars} out of 5 stars">{"".join(STAR if k < stars else STAR.replace("<svg", chr(60) + "svg class=" + chr(34) + "no" + chr(34)) for k in range(5))}</span>' if stars else ""
    meta = c.get("meta") or ""
    tag = f'<span class="rv-tag">{e(meta[0].upper() + meta[1:])}</span>' if meta else ""
    return f'<li><div class="rv-card"><div>{tag}<blockquote>{e(c["text"], quote=False)}</blockquote></div><div class="rv-by">{face}<span><b>{e(name or "Customer")}</b>{row}</span><span class="rv-q" aria-hidden="true">”</span></div></div></li>'


def average(score):
    """The source's own overall rating, drawn to the exact fraction of a star."""
    if not score:
        return ""
    return (f'<p class="rv-avg"><span><b>{e(str(score))}</b> out of 5</span><span class="rv-all" aria-hidden="true"><span>{STAR * 5}</span>'
            f'<span class="rv-on" style="width:{float(score) * 20:.1f}%">{STAR * 5}</span></span></p>')


def section(cards, source, url=None, count=None, note=None, title=None, scripts=True, score=None, ident="reviews", end=""):
    if not cards:
        return ""
    icon = G_ICON if source == "Google" else ""
    more = (f'<a class="rv-more" href="{e(url)}" rel="nofollow">{icon}<span>Read more on {GOOGLE if source == "Google" else e(source)}</span></a>' if url
            else f'<p class="rv-more">{icon}{e(note)}</p>' if note else "")
    return f"""<section class="rv" id="{ident}" aria-labelledby="rv-h"><style>{CSS}</style><div class="rv-in"><h2 id="rv-h">{title or heading(count, source)}</h2>{average(score).replace(' out of 5</span>', f' out of 5, from {count} review{chr(115) * (count != 1)} on {e(source)}</span>') if count and count < 10 else average(score)}
<ul class="rv-row" data-n="{len(cards)}" tabindex="0" aria-label="Customer reviews">{"".join(card(c, i) for i, c in enumerate(cards))}</ul>
<div class="rv-go" hidden><button class="st" type="button" data-d="-1" aria-label="Previous review"></button><div class="rv-bar" style="--c:{len(cards)}" aria-hidden="true"><span><i></i></span></div><button class="st" type="button" data-d="1" aria-label="Next review"></button><button class="ps" type="button" aria-pressed="false" aria-label="Pause the reviews"><i></i></button></div>
{end}{more}</div>{f"<script>{JS}</script>" if scripts else ""}</section>"""


def teaser(cards):
    """The longest comment that still fits the button whole, so nobody's words are cut off."""
    fits = [c for c in cards if len(c["text"]) <= 150]
    return max(fits, key=lambda c: len(c["text"])) if fits else min(cards, key=lambda c: len(c["text"]))


def expander(cards, source, f, **kw):
    """One wide button with a real comment on it. It grows into the full-screen page of cards."""
    t, r = teaser(cards), f.get("reviews") or {}
    said = ", ".join(x for x in (t["name"] or "Customer", "from their website" if "website" in (t.get("meta") or "") else "") if x)
    count = f'<span class="rv-of">{r["count"]} reviews on {e(source)}</span>' if r.get("score") and r.get("count") else ""
    score = average(r.get("score")).replace("<p ", "<span ").replace("</p>", count + "</span>")
    call = f'<a class="rv-ring" href="tel:{e(f["phone"])}">Call {e(f["phone_display"])}</a>' if f.get("phone") else ""
    page = section(cards, source, r.get("url"), r.get("count"), score=r.get("score"), ident="rv-cards", end=call, **kw)
    ph = f.get("photos") or {}
    key = next((k for k in ("reviews", "street", "hero") if k in ph), None)
    pic = photo(f, key, "100vw") if key else ""
    back = f'<div class="rv-back" aria-hidden="true">{re.sub(chr(32) + "alt=" + chr(34) + "[^" + chr(34) + "]*" + chr(34), " alt=" + chr(34) * 2, pic)}</div>' if pic else ""
    return f"""<section class="rv-ask" id="reviews" aria-label="Reviews"><style>{OPEN_CSS}</style>{pic}
<a class="rv-open" href="#reviews-all"><span><span class="rv-say">“{e(t["text"], quote=False)}”</span><span class="rv-from">{e(said)}</span></span>
<span class="rv-side">{score}<span class="rv-cta">Read what customers say<i aria-hidden="true"></i></span></span></a>
<dialog class="rv-page" id="reviews-all" aria-labelledby="rv-h"><div class="rv-sheet"></div><a class="rv-shut" href="#reviews">Close</a><div class="rv-fade">{back}{page}</div></dialog><script>{OPEN_JS}</script></section>"""


def from_facts(f, title=None, expand=True):
    r = f.get("reviews") or {}
    source, cards = r.get("short") or (r.get("source") or "Which?").replace("Which? Trusted Traders", "Which?"), []
    for q in r.get("quotes", []):
        who = q[1].split(". ")[0]
        name, _, meta = who.partition(", ")
        if "website" in q[1] and "website" not in who:
            meta = ", ".join(x for x in (meta, "from their website") if x)
        meta = re.sub(r"^who (?=had )", "", meta)
        if source in meta:
            meta = ""
        cards.append({"text": q[0], "name": name, "meta": meta, "stars": q[2] if len(q) > 2 else None})
    if title is None and cards and all("From their website" in q[1] for q in r["quotes"]):  # never put the firm's own comments under a Google heading
        title = "What our customers say"
    if expand and len(cards) > 1:
        return expander(cards, source, f, title=title)
    return section(cards, source, r.get("url"), r.get("count"), title=title, score=r.get("score"))
