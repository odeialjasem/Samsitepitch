"""How fast live pages open on a throttled phone (4G; add --weak for poor signal). Aim: first paint under 0.5 s, main picture under 1.5 s.

  python3 tools/speed.py https://samsitepitch.co.uk demo/<slug>/ [...]
"""
import os
import sys,statistics as st
from playwright.sync_api import sync_playwright
weak = "--weak" in sys.argv
if weak:
    sys.argv.remove("--weak")
base = sys.argv[1]
NET = dict(offline=False, latency=150 if weak else 70, downloadThroughput=(1.6e6 if weak else 9e6) / 8, uploadThroughput=2e6 / 8)
JS='''()=>new Promise(r=>{let l=0;new PerformanceObserver(e=>e.getEntries().forEach(x=>l=x.startTime)).observe({type:'largest-contentful-paint',buffered:true});let c=0;new PerformanceObserver(e=>e.getEntries().forEach(x=>{if(!x.hadRecentInput)c+=x.value})).observe({type:'layout-shift',buffered:true});
setTimeout(()=>{const n=performance.getEntriesByType('navigation')[0],p=performance.getEntriesByName('first-contentful-paint')[0];r([p?p.startTime:0,l,c*1000,n.responseStart,performance.getEntriesByType('resource').length])},300)})'''
with sync_playwright() as p:
    b=p.chromium.launch(headless=not os.environ.get("DISPLAY")); allv=[]
    for s in sys.argv[2:]:
        rs=[]
        for _ in range(3):
            c=b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,is_mobile=True,has_touch=True); g=c.new_page(); d=c.new_cdp_session(g); d.send('Network.enable'); d.send('Network.emulateNetworkConditions',NET); d.send('Emulation.setCPUThrottlingRate',{'rate':3})
            g.goto(f'{base}/{s}' if s else base,wait_until='load'); rs.append(g.evaluate(JS)); c.close()
        m=[st.median(x[i] for x in rs) for i in range(5)]; allv.append(m)
        print(f'{s[:34]:35} first paint {m[0]:5.0f}  main picture {m[1]:5.0f}  shift {m[2]/1000:.3f}  server {m[3]:4.0f}ms  files {m[4]:.0f}')
    print('median first paint',round(st.median(x[0] for x in allv)),' main picture',round(st.median(x[1] for x in allv)))
