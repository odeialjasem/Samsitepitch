(function(){var b=document.getElementById('sp-badge');if(!b)return;var p=document.getElementById('sp-pill'),c=document.getElementById('sp-close');
function lift(){var bar=document.querySelector('#callbar,.fixed.inset-x-0.bottom-0'),h=0;if(bar&&getComputedStyle(bar).display!=='none')h=bar.offsetHeight;b.style.setProperty('--sp-b',(h?h+10:16)+'px');}
function set(o){b.classList.toggle('open',o);p.setAttribute('aria-expanded',o);}
p.addEventListener('click',function(){set(!b.classList.contains('open'));});
c.addEventListener('click',function(){set(false);p.focus();});
document.addEventListener('keydown',function(e){if(e.key==='Escape'&&b.classList.contains('open')){set(false);p.focus();}});
document.addEventListener('click',function(e){if(!b.contains(e.target))set(false);});
lift();window.addEventListener('resize',lift);})();
