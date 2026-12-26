"""Offline production entry browser checks. Run: CHROMIUM=/tmp/chromium python test-week.py path/to/repo"""
import os,sys,json
from pathlib import Path
from playwright.sync_api import sync_playwright
site=Path(sys.argv[1]).resolve()
results=[]
def check(case,observed,want):
    results.append(dict(case=case,ok=observed==want,observed=observed,expected=want))
def route(r):
    from urllib.parse import urlparse
    u=urlparse(r.request.url)
    files={'/':'index.html','/styles.css':'styles.css','/script.js':'script.js','/favicon.svg':'favicon.svg'}
    if u.netloc=='fixture.invalid' and u.path in files: r.fulfill(path=site/files[u.path])
    else:r.abort()
def pair(page):
    return [page.locator('.week-number').inner_text(),page.locator('.week-year').inner_text()]
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox','--disable-dev-shm-usage'])
    for tz,width in [('Europe/Copenhagen',393),('America/Los_Angeles',1280),('Pacific/Kiritimati',320)]:
        context=browser.new_context(timezone_id=tz,viewport={'width':width,'height':852},service_workers='block')
        context.route('**/*',route)
        page=context.new_page()
        # For local-set fixture dates, construct Date on browser in its actual timezone.
        def local_utc(y,m,d,h=12,minute=0,sec=0):
            return page.evaluate('a=>new Date(...a).toISOString()', [y,m-1,d,h,minute,sec])
        def prepare(instant):
            page.clock.set_fixed_time(instant)
            page.goto('https://fixture.invalid/',wait_until='load')
        for d,expected in [((2020,12,31),['53','2020']),((2021,1,1),['53','2020']),((2021,1,4),['1','2021']),((2024,12,30),['1','2025']),((2026,1,1),['1','2026']),((2027,1,1),['53','2026']),((2027,1,4),['1','2027']),((2027,7,9),['27','2027'])]:
            prepare(local_utc(*d))
            check(f'{tz}/{d} ISO week+year', pair(page),expected)
        # One instant with differing real local calendar dates across the world.
        prepare('2027-01-03T11:00:00Z')
        check(f'{tz}/same instant different local day',pair(page), ['1','2027'] if tz=='Pacific/Kiritimati' else ['53','2026'])
        # Restore from sleep/background, dispatching the real browser lifecycle event.
        for event,dispatch in [('focus',"window.dispatchEvent(new Event('focus'))"),('pageshow',"window.dispatchEvent(new PageTransitionEvent('pageshow',{persisted:true}))"),('visibilitychange',"document.dispatchEvent(new Event('visibilitychange'))")]:
            prepare(local_utc(2027,1,3,23,59))
            page.clock.set_fixed_time(local_utc(2027,1,4,0,1))
            page.evaluate(dispatch)
            check(f'{tz}/{event} updates without reload',pair(page),['1','2027'])
        # Simulated real timer progression through a week boundary. Browser clock runs JS timers.
        timerpage=context.new_page()
        start=local_utc(2027,1,3,23,59,50)
        timerpage.clock.install(time=start)
        timerpage.goto('https://fixture.invalid/',wait_until='load')
        timerpage.clock.fast_forward(61000)
        check(f'{tz}/foreground interval rollover',pair(timerpage),['1','2027'])
        check(f'{tz}/status exposed',timerpage.get_by_role('status').count(),1)
        check(f'{tz}/week exposed to accessibility tree','ISO WEEK' in timerpage.locator('.widget-preview').aria_snapshot(),True)
        check(f'{tz}/no horizontal overflow',timerpage.evaluate('document.documentElement.scrollWidth <= innerWidth'),True)
        timerpage.get_by_role('link',name='Download',exact=True).click()
        check(f'{tz}/install links still present',timerpage.get_by_role('link',name='Build from GitHub').count(),2)
        context.close()
        n=browser.new_context(timezone_id=tz,viewport={'width':width,'height':852},java_script_enabled=False)
        n.route('**/*',route)
        p=n.new_page();p.goto('https://fixture.invalid/',wait_until='load')
        check(f'{tz}/unavailable fallback not invented',pair(p),['—','Unavailable'])
        n.close()
    browser.close()
print(json.dumps(dict(passed=sum(c['ok'] for c in results),total=len(results),cases=results),indent=2))
if os.environ.get('EXPECT_GREEN') and not all(c['ok'] for c in results): sys.exit(1)
