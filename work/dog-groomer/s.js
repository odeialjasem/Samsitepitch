// The coat picked at the top is carried down to the form, and the form shows what it would send
const f = document.forms[1], pick = document.forms[0];
pick.addEventListener('change', () => f.coat2.value = pick.querySelector(':checked').id);
f.coat2.value = pick.querySelector(':checked').id;
f.addEventListener('submit', e => { e.preventDefault(); f.querySelector('.done').textContent = `That would tell Jo about ${f.dog.value}. This is an example, so nothing was sent.`; });
