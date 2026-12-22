const L=new Set(),V={tiles:'some slipped slates',stain:'a stain on the ceiling',door:'a door that sticks',wall:'a cracked wall'};let now='stain';
const A={tiles:['Slipped slates',['Roofer'],'Slates first. Then get the ceiling underneath checked.'],stain:['Stain on the ceiling',['Roofer','Plasterer','Painter'],'Fix the leak first. Then the ceiling. Then the paint.'],door:['Sticking door',['Carpenter','Painter'],'Plane it, hang it back, then paint the bare edge.'],wall:['Cracked wall',['Builder','Plasterer','Painter'],'Find out why it cracked before anyone hides it.']};
const q=s=>document.querySelector(s),T=[...document.querySelectorAll('.tag')];
function show(k){T.forEach(t=>t.setAttribute('aria-selected',t.dataset.k===k));const [h,o,p]=A[k];q('.answer h2').textContent=h+' needs';q('.answer ol').innerHTML=o.map((x,i)=>`<li style="--i:${i}"><span>${o.length>1?i+1:''}</span>${x}</li>`).join('');q('.answer p').textContent=p;now=k;mark()}
T.forEach(t=>t.onclick=()=>{show(t.dataset.k);if(innerWidth<960)t.scrollIntoView({behavior:'smooth',inline:'start',block:'nearest'})});
const N=['no','one','two','three','four','five','six','seven','eight','nine'],P=[...document.querySelectorAll('.tick input')],S=q('.said'),M=q('.mine');
function mark(){const on=L.has(V[now]),b=q('.add');b.setAttribute('aria-pressed',on);b.textContent=on?'On your list. Take it off':'Add it to my list'}
function put(v,on){on?L.add(v):L.delete(v);P.forEach(x=>{if(x.value===v)x.checked=on});say();mark();const n=L.size;M.classList.toggle('has',n>0);M.firstChild.textContent=n;M.lastChild.textContent=n?[...L].join(', '):'Your list. Tick a job as you go.';M.classList.add('bump');setTimeout(()=>M.classList.remove('bump'),190)}
q('.add').onclick=()=>put(V[now],!L.has(V[now]));
function say(){const c=[...L];if(!c.length){S.innerHTML='“Hi, I’ve got <s>three jobs: a door that sticks, a cracked tile and a room to paint.</s>”';return''}
const l=c.length>1?c.slice(0,-1).join(', ')+' and '+c.at(-1):c[0],t=`Hi, I’ve got ${N[c.length]} job${c.length>1?'s':''}: ${l}.`;S.textContent='“'+t+'”';return t}
show('stain');P.forEach(x=>x.onchange=()=>put(x.value,x.checked));say();M.lastChild.textContent='Your list. Tick a job as you go.';q('#put').onclick=()=>{q('form textarea').value=say()||''};
const $=q,$$=x=>[...document.querySelectorAll(x)];
$$('.more2 button').forEach(b=>b.onclick=()=>{const t=$('.said2');for(const [c,x] of [['me new',b.textContent],['us g new',b.dataset.a]]){const p=document.createElement('p');p.className=c;p.textContent=x;t.append(p)}b.remove();const n=$('.more2 button');n&&n.focus({preventScroll:true})});
