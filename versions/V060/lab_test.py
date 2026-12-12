"""Optional UI smoke test using Playwright and a local Chromium."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import shutil
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox'])
    t=b.new_page()
    err=[];t.on('pageerror',lambda e:err.append(e))
    t.goto(Path('V60_Question_Lab.html').resolve().as_uri())
    for w in (390,1100):
        t.set_viewport_size(dict(width=w,height=840))
        for mode in ['exact','prob']:
            t.click('#'+mode)
            for i in range(4):
                t.select_option('#example',str(i))
                for j in range(15 if mode=='exact' else 4):
                    rates=sorted(float(s[:-1]) for s in t.locator('strong').all_text_contents())
                    if mode=='exact':assert rates==([25]*4 if j<4 else [0,0,50,50] if j<6 else [0,0,0,100])
                    else:assert rates==([50,50] if j<3 else [43.75,56.25])
                    assert t.evaluate('document.documentElement.scrollWidth<=innerWidth')
                    if not t.is_disabled('#next'):t.locator('#next').evaluate('b=>b.click()')
                t.click('#back');t.click('#reset');assert t.is_disabled('#back')
    assert not err
    b.close();print('UI check passed')
