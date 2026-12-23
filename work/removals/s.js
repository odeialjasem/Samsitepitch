// What each thing takes: hours to load and unload, cubic metres in the van, and one thing worth knowing
const THINGS = {
  sofa: [.5, 2, 'Measure your new front door before we come.'],
  bed: [.75, 2, 'We take the bed apart and put it back together.'],
  washer: [.5, .5, 'Turn off the washing machine’s taps the night before.'],
  wardrobe: [.75, 2.5, 'Empty the wardrobe first. Flat-packs come apart.'],
  boxes: [.5, 1, 'Tape the bottoms of the boxes twice.']
};
const $ = id => document.getElementById(id), keys = Object.keys(THINGS);
// An hour for the drive, then the loading. £45 an hour for one person, £60 for two, £75 with the big van
const quote = on => {
  const h = 1 + on.reduce((s, k) => s + THINGS[k][0], 0), big = on.reduce((s, k) => s + THINGS[k][1], 0) > 4, two = on.some(k => k !== 'boxes');
  return { h, big, two, price: Math.ceil(h * (big ? 75 : two ? 60 : 45) / 5) * 5 };
};
const hours = h => `${Math.floor(h)}${{ 0: '', .25: '¼', .5: '½', .75: '¾' }[h % 1]}\u00a0hours`;
const show = last => {
  const on = keys.filter(k => $(k).checked), q = quote(on);
  document.querySelector('.answer').classList.toggle('none', !on.length);
  $('price').textContent = '£' + q.price;
  $('van').textContent = on.length ? `${q.big ? 'Big' : 'Small'} van, ${q.two ? 'two people' : 'one person'}, about ${hours(q.h)}.` : 'Tick what you’ve got.';
  const names = on.map(k => $(k).parentNode.textContent.trim().toLowerCase());
  $('load').textContent = names.length > 1 ? names.slice(0, -1).join(', ') + ' and ' + names.at(-1) : names[0] || 'nothing ticked yet';
  $('tip').textContent = on.length ? THINGS[on.includes(last) ? last : on.at(-1)][2] : 'You’ll see the van, the people, the time and the price.';
};
document.querySelector('fieldset').addEventListener('change', e => show(e.target.id));
addEventListener('pageshow', () => show());

$('send').addEventListener('submit', e => {
  e.preventDefault();
  e.target.querySelector('.done').textContent = `That would send Hobday your move from ${e.target.from.value.trim().toUpperCase()}. This is an example, so nothing was sent.`;
});
