const $=(s,e=document)=>e.querySelector(s),$$=(s,e=document)=>[...e.querySelectorAll(s)];
// the camera: bring the chosen spot to a clear part of the screen and go closer, without ever showing the photo's edge
const stage=$('.stage'),cam=$('.cam'),pins=$$('.pin'),near=$$('.near');let at=null;
function look(i){at=i;near.forEach((n,k)=>n.classList.toggle('on',k===i));if(i===null){delete stage.dataset.at;cam.style.transform='';return}stage.dataset.at=i;const p=pins[i],w=cam.offsetWidth,h=cam.offsetHeight,phone=innerWidth<=760,H=phone?innerHeight*.62:stage.offsetHeight,z=phone?2.5:2.3,L=cam.offsetLeft,T=cam.offsetTop,
 x=innerWidth*(phone?.5:.36)-L-p.dataset.x/100*w*z,y=H*(phone?.42:.46)-T-p.dataset.y/100*h*z;cam.style.transform=`translate(${Math.min(-L,Math.max(innerWidth-L-w*z,x))}px,${Math.min(-T,Math.max(H-T-h*z,y))}px) scale(${z})`}
pins.forEach((p,i)=>p.onclick=()=>{look(i);$('.far').focus({preventScroll:true})});const goes=$$('.closer button');goes.forEach((b,i)=>b.onclick=()=>{look(i);$('.far').focus({preventScroll:true})});$('.far').onclick=()=>{const p=innerWidth<=1000?goes[at]:pins[at];look(null);p.focus({preventScroll:true})};addEventListener('keydown',e=>{if(e.key==='Escape')look(null)});addEventListener('resize',()=>at!==null&&look(at));
// the three days: whichever day is in the middle of the screen has its photo up
const S=$$('.shots img'),io=new IntersectionObserver(E=>E.forEach(e=>{if(e.isIntersecting){const n=$$('.week li').indexOf(e.target);S.forEach((s,k)=>s.classList.toggle('on',k<=n))}}),{rootMargin:'-50% 0px -50% 0px'});$$('.week li').forEach(l=>io.observe(l));
$$('[data-job]').forEach(a=>a.onclick=()=>{const b=$(`[value="${a.dataset.job}"]`);if(b)b.checked=true});
new IntersectionObserver(([e])=>$('.call').classList.toggle('off',e.isIntersecting)).observe($('form'));
$('form').onsubmit=e=>{e.preventDefault();const f=e.target,b=['name','tel'].find(k=>!f.elements[k].value.trim());$('.told').textContent=b?(b==='name'?'What’s your name?':'What’s your number? I’ll ring you back.'):'This is an example, so nothing was sent.';if(b)f.elements[b].focus()};
