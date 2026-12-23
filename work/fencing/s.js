const $=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)];
// a panel is 1.83 m (6 ft), there's always one more post than panels, and about five panels go up in a day once the old fence is out
const L=$('#len');let kind='';
function plan(){const m=+L.value,p=Math.ceil(m/1.83),o=p+1,d=1+Math.floor(p/5);L.style.setProperty('--v',m);$('#m').textContent=m+' m';$('#p').textContent=p;$('#o').textContent=o;$('#d').textContent=d;$('#dt').textContent=d===1?'day, roughly':'days, roughly';
const none=kind==='Post and rail'||kind==='Picket'||kind==='Gates',gate=kind==='Gates',n=`${p} panels, ${o} posts`;$('#cm').textContent=gate?'A gate':`${m} m ${kind?kind.toLowerCase():'fence'}`;$('#cp').textContent=gate?'made to fit your gap':none?'we’ll work out the posts':n;$('#sum').textContent=gate?'A gate':`${m} metres${kind?' of '+kind.toLowerCase():''}`;$('#sum2').textContent=gate?'made to fit your gap':none?'we’ll work out the posts with you':`about ${p} panels and ${o} posts`}
L.oninput=plan;plan();
$$('[data-kind]').forEach(b=>b.onclick=()=>{kind=kind===b.dataset.kind?'':b.dataset.kind;$$('[data-kind]').forEach(x=>{const y=x.dataset.kind===kind;x.setAttribute('aria-pressed',y);x.textContent=y?'That’s my one':'I like this one'});plan()});
// the bar comes up once the plan has gone off the top, and steps aside for the form
const c=$('.carry'),v={};const io=new IntersectionObserver(E=>{E.forEach(e=>v[e.target.className||'f']=e.isIntersecting);c.classList.toggle('up',!v.plan&&!v.f)});io.observe($('.plan'));io.observe($('form'));
$('form').onsubmit=e=>{e.preventDefault();const f=e.target,b=['name','tel'].find(k=>!f.elements[k].value.trim());$('.told').textContent=b?(b==='name'?'What’s your name?':'What’s your number? I’ll ring you back.'):'This is an example, so nothing was sent.';if(b)f.elements[b].focus()};
