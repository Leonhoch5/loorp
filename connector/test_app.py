"""python3 test_app.py [picture folder]: the packed extension, the real app in a real browser, the questions of Claude, and a stand-in for Strava"""
import json,os,subprocess,sys,tempfile,threading,time,zipfile,http.server,urllib.parse
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__)); PIC=sys.argv[1] if len(sys.argv)>1 else None; T=tempfile.mkdtemp(); zipfile.ZipFile(HERE+'/loorp.mcpb').extractall(T+'/ext'); PORT=47990; URL=f'http://localhost:{PORT}'; bad=[]
def ok(c,t): print(('ok  ' if c else 'BAD '),t); None if c else bad.append(t)
class Claude:
    def __init__(s): s.p=subprocess.Popen(['node',T+'/ext/server/index.js'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,env={**os.environ,'LOORP_PORT':str(PORT),'LOORP_HOME':T+'/home','LOORP_STRAVA':'http://127.0.0.1:47992'}); s.n=0; time.sleep(.5)
    def ask(s,tool,**a): s.n+=1; s.p.stdin.write(json.dumps({'jsonrpc':'2.0','id':s.n,'method':'tools/call','params':{'name':tool,'arguments':a}})+'\n'); s.p.stdin.flush(); r=json.loads(s.p.stdout.readline())['result']; return r['content'][0]['text'] if r.get('isError') else json.loads(r['content'][0]['text'])
    def close(s): s.p.stdin.close(); s.p.wait()
def until(f,sec=8):
    t=time.time()
    while time.time()-t<sec:
        try:
            if f(): return True
        except Exception: pass
        g.wait_for_timeout(250)
    return False
# a stand-in for Strava on this computer, with its question page
NOW=int(time.time()); DAY0=int(time.mktime(time.localtime(NOW)[:3]+(0,0,0,0,0,-1))); iso=lambda t: time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime(t)); EV='<img src=x onerror="window.HACK=1">'
ACTS=[dict(id=101,name='Morning Run',sport_type='Run',start_date=iso(DAY0+60),elapsed_time=3080,moving_time=3021,distance=10070,average_heartrate=140.4,max_heartrate=160,total_elevation_gain=20,map={'summary_polyline':'xyzpoly'}),dict(id=102,name=EV,sport_type='PhysicalTherapy',start_date=iso(DAY0+4000),elapsed_time=420,moving_time=420,distance=0),dict(id=103,name='Evening Swim',sport_type='Swim',start_date=iso(DAY0-86400+72000),elapsed_time=2760,moving_time=2700,distance=1500)]
class Strava(http.server.BaseHTTPRequestHandler):
    calls=[]; dead=False
    def out(s,code,body,ty='application/json',**h): s.send_response(code); s.send_header('content-type',ty); [s.send_header(k,v) for k,v in h.items()]; s.end_headers(); s.wfile.write(body.encode() if isinstance(body,str) else json.dumps(body).encode())
    def do_GET(s):
        u=urllib.parse.urlparse(s.path); q=dict(urllib.parse.parse_qsl(u.query)); Strava.calls.append(u.path)
        if u.path=='/oauth/authorize': b=q['redirect_uri']+'?state='+q['state']; s.out(200,f'<a id="yes" href="{b}&code=c1&scope=activity:read_all">Authorize</a> <a id="no" href="{b}&error=access_denied">Cancel</a>','text/html')
        elif u.path=='/api/v3/athlete/activities': s.out(200,[a for a in ACTS if q['after']<str(int(time.mktime(time.strptime(a['start_date'],'%Y-%m-%dT%H:%M:%SZ'))-time.timezone))<q['before']])
        else: s.out(404,{})
    def do_POST(s):
        s.rfile.read(int(s.headers['content-length'])); Strava.calls.append(s.path); s.out(200,'' if 'revoke' in s.path else dict(access_token='a',refresh_token='r',expires_at=NOW+21600,athlete={'firstname':'Leon'}))
    def log_message(*a): pass
sv=http.server.ThreadingHTTPServer(('127.0.0.1',47992),Strava); threading.Thread(target=sv.serve_forever,daemon=True).start()
KEEP='''async()=>{const d=await new Promise(o=>{const r=indexedDB.open('loorp');r.onsuccess=()=>o(r.result)});return new Promise(o=>{d.transaction('keep').objectStore('keep').getAll().onsuccess=e=>o(JSON.stringify(e.target.result.filter(x=>x.k.startsWith('strava:'))))})}'''
OLDER='''async()=>{const d=await new Promise(o=>{const r=indexedDB.open('loorp');r.onsuccess=()=>o(r.result)}),t=d.transaction('keep','readwrite'),s=t.objectStore('keep');s.getAll().onsuccess=e=>{for(const x of e.target.result)if(x.b){for(const b of Object.values(x.b))b.at-=8*86400;s.put(x)}};return new Promise(o=>{t.oncomplete=()=>{d.close();o()}})}'''
c=Claude()
with sync_playwright() as p:
    # Chrome for Linux has Bluetooth switched off, so it is switched on here. No band is connected in this test
    b=p.chromium.launch(args=['--enable-features=WebBluetooth']); x=b.new_context(viewport={'width':412,'height':900},device_scale_factor=2,timezone_id='Europe/Berlin',locale='en-GB',user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/143 Safari/537.36'); g=x.new_page(); er=[]; g.on('pageerror',lambda e:er.append(str(e)[:300]))
    where=c.ask('loorp_open')['open']; g.goto(where); g.wait_for_selector('#add'); ok(g.evaluate("isSecureContext&&'bluetooth' in navigator"),'opened from Claude: '+where+', a safe address, and nothing there blocks Bluetooth')
    g.click('#add'); g.fill('[name=name]','Leon'); g.fill('[name=birthYear]','2005'); g.click('dialog button.main'); g.wait_for_selector('.call.yes'); ok('no data from loorp yet' in c.ask('loorp_overview'),'before the yes nothing is handed over'); 
    if PIC: g.screenshot(path=PIC+'/claude_ask.png')
    g.click('.call.yes #callow'); ok(until(lambda: c.ask('loorp_overview')['person']=='Leon'),'one click on Yes, and Claude knows Leon'); ok(not g.query_selector('.call.yes'),'the question does not come again')
    g.click('nav [data-t=people]'); g.click('#demo'); g.wait_for_selector('.scores'); g.click('nav [data-t=people]'); g.click('#callow'); ok(until(lambda: len(c.ask('loorp_overview',person='Demo')['newest_day'])>5),'connect under Me')
    if PIC: g.wait_for_timeout(400); g.locator('#claude').scroll_into_view_if_needed(); g.screenshot(path=PIC+'/claude_me.png')
    g.click('nav [data-t=today]'); g.wait_for_selector('.scores'); o=c.ask('loorp_overview',person='Demo'); d=o['newest_day']; s=[g.inner_text(f'.score[data-go={k}] b') for k in('recovery','effort','sleep')]; ok(s==[str(d['recovery']),str(d['effort']),str(d['sleep_score'])] and g.inner_text('[data-go=fit] .r b')==str(round(o['fitness']['running']['value'])),f'Claude reads what the screen shows: {s}, VO2max {o["fitness"]["running"]["value"]}'); ok(c.ask('loorp_overview')['person']=='Leon','without a name Claude takes the real person, not the made-up one')
    g.click('nav [data-t=journal]'); g.click('[data-rate="5"]'); ok(until(lambda: c.ask('loorp_overview',person='Demo')['newest_day']['productive_1_to_5']==5),'a change arrives by itself, without any click')
    g.evaluate("window.URLS=[];navigation.addEventListener('navigate',e=>URLS.push(e.destination.url))"); g.click('nav [data-t=today]'); g.wait_for_selector('.scores'); g.click('.score[data-go=recovery]'); g.wait_for_selector('.head .askc'); g.click('.head .askc'); until(lambda: g.evaluate('URLS.some(u=>u.startsWith("claude:"))')); u=[q for q in g.evaluate('URLS') if q.startswith('claude:')][0]; q=urllib.parse.parse_qs(urllib.parse.urlparse(u).query)['q'][0]; ok(u.startswith('claude://claude.ai/new?q=') and q.startswith(f'Why was my recovery {s[0]} on') and len(q)<300,'Ask Claude: '+q.replace('\n',' '))
    # another website in the same browser
    class H(http.server.BaseHTTPRequestHandler):
        def do_GET(s): s.send_response(200); s.send_header('content-type','text/html'); s.end_headers(); s.wfile.write(b'<title>other</title>')
        def log_message(*a): pass
    w=http.server.HTTPServer(('127.0.0.1',47991),H); threading.Thread(target=w.serve_forever,daemon=True).start(); e=x.new_page(); e.goto('http://127.0.0.1:47991'); r=e.evaluate("""async(u)=>{const t=async(f)=>{try{const r=await f();return 'read '+r.status+' '+r.type}catch(e){return 'refused'}};return [await t(()=>fetch(u+'/')),await t(()=>fetch(u+'/data',{method:'POST',headers:{'content-type':'application/json','x-loorp':'1'},body:'{}'})),(await t(()=>fetch(u+'/forget',{method:'POST',mode:'no-cors',body:'{"id":"x"}'})))]}""",URL); ok(r[:2]==['refused','refused'] and 'opaque' in r[2] or r==['refused']*3,f'another website: cannot read, cannot write {r}'); ok(c.ask('loorp_overview')['person']=='Leon','and nothing was deleted'); e.close()
    # Claude is closed
    c.close(); g.goto(URL); g.wait_for_selector('.scores',timeout=15000); ok(True,'Claude closed: the app still opens'); g.click('nav [data-t=journal]'); g.click('[data-rate="2"]'); g.wait_for_timeout(2500); c=Claude(); ok(until(lambda: c.ask('loorp_overview',person='Demo')['newest_day']['productive_1_to_5']==2,45),'Claude open again: the missed change arrives by itself')
    # Strava, for the real person
    g.select_option('#who',label='Leon'); g.wait_for_timeout(300); g.click('nav [data-t=people]'); g.click('#stravaon'); g.fill('[name=key]','4242'); g.fill('[name=secret]','s'*40)
    if PIC: g.screenshot(path=PIC+'/strava_key.png')
    g.click('dialog button.main'); g.wait_for_selector('#no'); ok(g.evaluate('document.referrer')=='' and 'ssss' not in g.url,'Strava asks. The secret is not in the address'); g.click('#no'); g.wait_for_selector('#stravaon'); ok('You said no there' in g.inner_text('#say') and '?' not in g.url,'no at Strava: says so, nothing connected')
    g.click('#stravaon'); g.fill('[name=key]','4242'); g.fill('[name=secret]','s'*40); g.click('dialog button.main'); g.click('#yes'); g.wait_for_selector('#strava .act'); v=g.inner_text('#strava'); ok('Strava is connected' in g.inner_text('#say') and 'Morning Run' in v and '10.07 km' in v and 'pulse 140' in v and 'Swim' not in v and g.locator('#strava .act').count()==2,'yes at Strava: the workouts of today are there, only those')
    ok(EV in v and not g.evaluate('window.HACK'),'a workout with a program in its name is only text')
    if PIC: g.locator('#strava').scroll_into_view_if_needed(); g.screenshot(path=PIC+'/strava_day.png')
    g.click('#strava .act:has-text("Morning Run")'); g.wait_for_selector('.facts'); v=g.inner_text('#view'); ok('5:00 min/km' in v and '51 min' in v and '160' in v and g.get_attribute('a[href*=strava]','href')=='https://www.strava.com/activities/101' and not g.query_selector('.askc'),'its page: pace, pulse, link to Strava, no Ask Claude'); g.click('#back'); g.wait_for_selector('#strava'); g.click('#prev'); g.wait_for_selector('#view .act:has-text("Evening Swim")'); g.click('#view .act:has-text("Evening Swim")'); g.wait_for_selector('.facts'); ok('3:00 min' in g.inner_text('#view') and '1,500 m' in g.inner_text('#view'),'the day before: the swim, per 100 m'); g.click('#back'); g.wait_for_selector('#strava'); g.click('#next'); g.wait_for_selector('#strava .act:has-text("Morning Run")')
    g.click('#prev'); g.wait_for_selector('.call [data-swim]'); g.click('.call [data-swim]'); g.fill('[name=a]','20:03'); g.fill('[name=m]','38'); g.select_option('dialog [name=feel]','moderate'); g.click('dialog button.main'); g.wait_for_selector('.act[data-go^=act]:has-text("Swim")'); q=lambda: c.ask('loorp_workouts',person='Leon')['workouts']; ok(until(lambda: len(q())==1) and (q()[0]['type'],q()[0]['start'],q()[0]['minutes'],q()[0]['effort_from'],q()[0]['km'],q()[0]['average_pulse'])==('swim','20:03',38,'how hard it felt',None,None),'a counted swim: Claude gets what the wearer said, nothing from Strava'); g.click('#next'); g.wait_for_selector('#strava .act:has-text("Morning Run")'); k=g.evaluate(KEEP); ok('Morning Run' in k and 'xyzpoly' not in k,'kept in the app without the map'); g.wait_for_timeout(2500); t=json.dumps([c.ask('loorp_overview',person='Leon'),c.ask('loorp_days',person='Leon'),c.ask('loorp_workouts',person='Leon')]); ok('Morning Run' not in t and '10.1' not in t and '10070' not in t and '1500' not in t and 'Evening' not in t,'Claude gets none of it')
    with g.expect_download() as d: g.click('nav [data-t=people]'); g.click('section[data-p]:has(h2:text-is("Leon")) [data-a=json]')
    ok('Morning Run' not in open(d.value.path()).read(),'"Save everything" leaves it out')
    c.close(); g.goto(URL); g.wait_for_selector('#strava .act',timeout=15000); ok('Morning Run' in g.inner_text('#strava'),'Claude closed: the workouts are still shown'); g.evaluate(OLDER); g.goto(URL); g.wait_for_selector('.scores'); g.wait_for_timeout(1200); ok('Morning Run' not in g.inner_text('#view') and 'Morning Run' not in g.evaluate(KEEP),'after 7 days they are deleted, also without Claude'); c=Claude(); g.goto(URL); g.wait_for_selector('#strava .act'); ok(True,'Claude open again: they come back by themselves')
    g.click('nav [data-t=people]'); g.wait_for_selector('#stravaoff')
    if PIC: g.locator('#stravame').scroll_into_view_if_needed(); g.screenshot(path=PIC+'/strava_me.png')
    g.click('#stravaoff'); g.wait_for_selector('#stravaon'); ok('/oauth/revoke' in Strava.calls and g.evaluate(KEEP)=='[]' and not os.path.exists(T+'/home/strava.json') and 'Disconnected' in g.inner_text('#say'),'Disconnect: ended at Strava, workouts and keys deleted'); ok(c.ask('loorp_overview')['person']=='Leon','and Claude keeps its own connection')
    g.click('#stravaon'); g.fill('[name=key]','4242'); g.fill('[name=secret]','s'*40); g.click('dialog button.main'); g.click('#yes'); g.wait_for_selector('#strava .act'); g.select_option('#who',label='Demo'); g.wait_for_timeout(500); g.click('nav [data-t=today]'); g.wait_for_selector('.scores'); ok('10.07 km' not in g.inner_text('#view') and EV not in g.inner_text('#view'),'another person does not see them')
    g.click('nav [data-t=people]'); g.click('#callow'); ok(until(lambda: 'Nobody called' in c.ask('loorp_overview',person='Demo')),'Disconnect: the copy is gone'); g.select_option('#who',label='Leon'); g.wait_for_timeout(400); g.click('section[data-p]:has(h2:text-is("Leon")) [data-a=del]'); g.click('dialog button[value=yes]'); ok(until(lambda: 'no data from loorp yet' in c.ask('loorp_overview')),'deleting a person deletes the copy too'); ok(until(lambda: not os.path.exists(T+'/home/strava.json')) and g.evaluate(KEEP)=='[]','and the keys and workouts of Strava')
    ok(not er,f'no script errors {er}'); b.close()
c.close(); print('app and connector: %d FAILED'%len(bad) if bad else 'app and connector: pass'); sys.exit(bool(bad))
