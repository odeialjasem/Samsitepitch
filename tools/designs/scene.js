{const $=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)],A=$('.ans');
$$('.chips button').forEach(b=>b.onclick=()=>{
  $$('.chips button').forEach(x=>x.setAttribute('aria-pressed',x===b));
  const pic=$(`.shots [data-k="${b.dataset.k}"]`),show=()=>b.getAttribute('aria-pressed')==='true'&&$$('.shots img').forEach(x=>x.classList.toggle('on',x===pic));
  pic.loading='eager';pic.decode().then(show,show);
  A.classList.remove('new');A.firstChild.textContent=b.dataset.h;A.lastChild.textContent=b.dataset.p;requestAnimationFrame(()=>requestAnimationFrame(()=>A.classList.add('new')));
  // On a phone the answer can land behind the bottom bar
  const t=$('.tool');if(t.getBoundingClientRect().bottom>$('.dock').getBoundingClientRect().top)t.scrollIntoView({block:'end'})});
const T=$$('.tick input'),S=$('.said'),G=$('#send'),hint=S&&S.textContent;
T.forEach(t=>t.onchange=()=>{const on=T.filter(x=>x.checked).map(x=>x.value),m='Hi, I’ve got a list: '+(on.length>1?on.slice(0,-1).join(', ')+' and '+on.at(-1):on[0])+'. Can you help?';
  S.textContent=on.length?'“'+m+'”':hint;if(G)G.href=on.length?G.href.split(/[?&]/)[0]+'?&body='+encodeURIComponent(m):G.href.split('?')[0];if(G)G.lastChild.textContent=on.length?`, ${on.length} job${on.length>1?'s':''}`:''});
$$('.more button').forEach(b=>b.onclick=()=>{for(const[c,x]of[['me new',b.textContent],['us g new',b.dataset.a]]){const p=document.createElement('p');p.className=c;p.textContent=x;$('.chat').append(p)}
  b.remove();const n=$('.more button')||$('.chat').lastChild;n.tabIndex=n.matches('p')?-1:0;n.focus({preventScroll:true})})
// The big number at the end takes over from the small one
new IntersectionObserver(([x])=>$('.dock').classList.toggle('off',x.isIntersecting)).observe($('.end .no'));
new IntersectionObserver(([x])=>$('.dock').classList.toggle('under',x.isIntersecting),{rootMargin:'-85% 0px 0px'}).observe($('.end .no'))}
