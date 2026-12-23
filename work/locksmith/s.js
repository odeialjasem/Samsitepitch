// the time in Britain decides the price, whatever the visitor's own clock is set to. ?t=19:42 shows another time
function clock() {
  const asked = /[?&]t=(\d\d?):(\d\d)/.exec(location.search);
  const [h, m] = asked ? [+asked[1], +asked[2]] : new Intl.DateTimeFormat('en-GB', { timeZone: 'Europe/London', hour: 'numeric', minute: 'numeric', hourCycle: 'h23' }).format().split(':').map(Number);
  const eve = h < 8 || h >= 18;
  document.documentElement.classList.toggle('eve', eve);
  document.getElementById('now').textContent = `It’s ${h % 12 || 12}:${String(m).padStart(2, 0)}${h < 12 ? 'am' : 'pm'}, ${eve ? 'evening' : 'day'} prices`;
  document.querySelectorAll('[data-day]').forEach(b => {
    const { day, eve: late } = b.dataset;
    b.textContent = '£' + (eve ? late : day);
    if (b.nextElementSibling) b.nextElementSibling.textContent = eve ? `Evening price, until 8am.\nThen it’s £${day}.` : `Day price, until 6pm.\nThen it’s £${late}.`;
  });
}
setInterval(clock, 20000);
document.addEventListener('visibilitychange', () => document.hidden || clock());
