// Visit and tap counts, no cookies. Off if the browser asks not to be tracked or the visitor said no on the privacy page.
{
  const me = document.currentScript;
  let off = navigator.globalPrivacyControl || navigator.doNotTrack === '1';
  try { off ||= localStorage.skipgc === 't'; } catch { off = true; }
  if (!off) {
    document.querySelectorAll('a[href^="tel:"],a[href^="sms:"]').forEach(a => {
      const k = a.protocol === 'tel:' ? 'call' : 'text';
      a.dataset.goatcounterClick = k + location.pathname;
      a.dataset.goatcounterTitle = k + ' button tapped';
    });
    const s = document.createElement('script');
    s.src = me.src.replace('views.js', 'count.js');
    s.dataset.goatcounter = `https://${me.dataset.code}.goatcounter.com/count`;
    document.body.append(s);
  }
}
