const $=(s,e=document)=>e.querySelector(s),$$=(s,e=document)=>[...e.querySelectorAll(s)];
// slide between the drawing and the stairs
const w=$('.wipe'),r=$('.wipe input'),set=()=>{w.classList.add('held');w.style.setProperty('--p',r.value);w.dataset.end=r.value<=+r.min+12?'l':r.value>80?'r':''};r.oninput=set;if(innerWidth>760)r.min=26;  // on a laptop the words sit to the left, so stop before them

$$('.choose button').forEach((b,i)=>b.onclick=()=>{$$('.choose button').forEach(x=>x.setAttribute('aria-pressed',x===b));$$('.made article').forEach((a,k)=>a.classList.toggle('on',k===i))});
const m=$('.menu');addEventListener('click',e=>{if(!e.target.closest('.menu>summary'))m.open=false});addEventListener('keydown',e=>{if(e.key==='Escape')m.open=false});
$$('[data-job]').forEach(a=>a.onclick=()=>{$('select').value=a.dataset.job});
new IntersectionObserver(([e])=>$('.call').classList.toggle('off',e.isIntersecting)).observe($('form'));
$('form').onsubmit=e=>{e.preventDefault();const f=e.target,b=['name','tel'].find(k=>!f.elements[k].value.trim());$('.told').textContent=b?(b==='name'?'What’s your name?':'What’s your number? We’ll ring you back.'):'This is an example, so nothing was sent.';if(b)f.elements[b].focus()};
