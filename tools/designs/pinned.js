{const $=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)],A=$('.ans'),calm=matchMedia('(prefers-reduced-motion:reduce)');
// The highlight stretches: its front edge sets off first, the back edge catches up, and two faint copies trail behind
function glide(box,to){const g=box.querySelector('.glide'),busy=g.getAnimations().length,now=getComputedStyle(g),[nx,ny]=now.translate.split(' ').map(parseFloat),was=g.at&&(busy?{L:nx||0,T:ny||0,W:parseFloat(now.width)}:g.at),L=to.offsetLeft,W=to.offsetWidth,T=to.offsetTop,H=to.offsetHeight,all=[g,...box.querySelectorAll('.ghost')];g.at={L,W,T};all.forEach(x=>x.getAnimations().forEach(a=>a.cancel()));
  const end={translate:`${L}px ${T}px`,width:W+'px',height:H+'px'};all.forEach(x=>Object.assign(x.style,end));g.style.opacity=1;
  if(!was||calm.matches||was.L===L&&was.T===T&&was.W===W)return;
  // Tapped again before it arrived: go straight there from wherever it is, with no stretch or trail
  if(busy){g.animate([{translate:`${was.L}px ${was.T}px`,width:was.W+'px'},{translate:end.translate,width:end.width}],{duration:260,easing:'cubic-bezier(.22,1,.36,1)'});return}const l=Math.min(was.L,L),r=Math.max(was.L+was.W,L+W),row=was.T===T,mid=row?{translate:`${l+(L>was.L?(L-was.L)*.35:0)}px ${T}px`,width:(r-l)*.8+'px'}:{translate:`${(was.L+L)/2}px ${(was.T+T)/2}px`,width:W+'px'};
  all.forEach((x,i)=>x.animate([{translate:`${was.L}px ${was.T}px`,width:was.W+'px',opacity:i?.5/i:1,easing:'cubic-bezier(.45,0,.7,1)'},{...mid,offset:.45,opacity:i?.5/i:1,easing:'cubic-bezier(.2,.7,.2,1)'},{translate:end.translate,width:end.width,opacity:i?0:1}],{duration:400+i*90}))}
const P=$$('.pin,.chips button'),chips=$('.chips'),pics=$$('.inset img');
if(chips){chips.classList.add('js');glide(chips,chips.querySelector('button'))}
P.forEach(b=>b.onclick=()=>{P.forEach(x=>x.setAttribute('aria-pressed',x===b));if(chips)glide(chips,b);
  const pic=pics.find(x=>x.dataset.k===b.dataset.k);if(pic){const show=()=>b.getAttribute('aria-pressed')==='true'&&pics.forEach(x=>x.classList.toggle('on',x===pic));pic.loading='eager';pic.decode().then(show,show)}
  A.classList.remove('new');A.firstChild.textContent=b.dataset.h;A.lastChild.textContent=b.dataset.p;requestAnimationFrame(()=>requestAnimationFrame(()=>A.classList.add('new')));
  // Keep the answer in sight, clear of the bars at the top and bottom
  const r=A.getBoundingClientRect(),d=$('.dock').getBoundingClientRect().top;const z=(A.nextElementSibling||A).getBoundingClientRect().bottom;if(z>d)scrollBy({top:Math.min(z-d+16,r.top-90),behavior:'smooth'});else if(r.top<72)scrollBy({top:r.top-90,behavior:'smooth'})});
const T=$$('.tick input'),S=$('.said'),G=$('#send'),hint=S&&S.textContent;
T.forEach(t=>t.onchange=()=>{const on=T.filter(x=>x.checked).map(x=>x.value),m='Hi, I’ve got a list: '+(on.length>1?on.slice(0,-1).join(', ')+' and '+on.at(-1):on[0])+'. Can you help?';
  S.textContent=on.length?'“'+m+'”':hint;if(G)G.href=on.length?G.href.split(/[?&]/)[0]+'?&body='+encodeURIComponent(m):G.href.split('?')[0];if(G)G.lastChild.textContent=on.length?`, ${on.length} job${on.length>1?'s':''}`:''});
// The top bar follows you down the page
const N=$('.tabs'),L=[...N.querySelectorAll('a')],S2=L.map(x=>$(x.getAttribute('href')));let on,held;
const mark=x=>{if(x===on)return;on=x;L.forEach(y=>y.toggleAttribute('aria-current',y===x));if(x)glide(N,x);else{N.querySelector('.glide').style.opacity=0;N.querySelector('.glide').at=null}};
// A tap wins: sections passed on the way don't take the highlight. It follows the page again once that has stopped
const free=ms=>{clearTimeout(held);held=setTimeout(()=>{held=0;mark(L[S2.findIndex(s=>s.seen)])},ms)};// The browser loses the last of several quick link jumps, so scroll there ourselves, and move the keyboard's place too
L.forEach((x,i)=>{S2[i].tabIndex=-1;S2[i].style.outline='none';x.addEventListener('click',e=>{if(e.ctrlKey||e.metaKey)return;e.preventDefault();mark(x);free(500);S2[i].focus({preventScroll:true});S2[i].scrollIntoView()})});addEventListener('scroll',()=>held&&free(180),{passive:true});
const io=new IntersectionObserver(es=>{es.forEach(x=>x.target.seen=x.isIntersecting);if(!held)mark(L[S2.findIndex(s=>s.seen)])},{rootMargin:'-45% 0px -50% 0px'});S2.forEach(s=>io.observe(s));
addEventListener('resize',()=>{for(const b of[N,chips]){const c=b&&b.querySelector('[aria-current],[aria-pressed=true]');if(c){b.querySelector('.glide').at=null;glide(b,c)}}});
document.fonts.ready.then(()=>dispatchEvent(new Event('resize')));
// The big number at the end takes over from the small one
{const seen=new Set,o=new IntersectionObserver(es=>{es.forEach(x=>seen[x.isIntersecting?'add':'delete'](x.target));$('.dock').classList.toggle('off',seen.size>0)});document.querySelectorAll('.end .no,.end .quote').forEach(x=>o.observe(x))}  // never sit on top of the form
new IntersectionObserver(([x])=>$('.dock').classList.toggle('under',x.isIntersecting),{rootMargin:'-85% 0px 0px'}).observe($('.end .no'))
addEventListener('scroll',()=>document.documentElement.classList.toggle('scrolled',scrollY>8),{passive:true})}
