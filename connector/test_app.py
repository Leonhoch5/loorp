"""python3 test_app.py [picture folder]: the packed extension, the real app in a real browser, and the questions of Claude"""
import json,os,subprocess,sys,tempfile,threading,time,zipfile,http.server,urllib.parse
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__)); PIC=sys.argv[1] if len(sys.argv)>1 else None; T=tempfile.mkdtemp(); zipfile.ZipFile(HERE+'/loorp.mcpb').extractall(T+'/ext'); PORT=47990; URL=f'http://localhost:{PORT}'; bad=[]
def ok(c,t): print(('ok  ' if c else 'BAD '),t); None if c else bad.append(t)
class Claude:
    def __init__(s): s.p=subprocess.Popen(['node',T+'/ext/server/index.js'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,env={**os.environ,'LOORP_PORT':str(PORT),'LOORP_HOME':T+'/home'}); s.n=0; time.sleep(.5)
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
    g.click('nav [data-t=people]'); g.click('#callow'); ok(until(lambda: 'Nobody called' in c.ask('loorp_overview',person='Demo')),'Disconnect: the copy is gone'); g.select_option('#who',label='Leon'); g.wait_for_timeout(400); g.click('section[data-p]:has(h2:text-is("Leon")) [data-a=del]'); g.click('dialog button[value=yes]'); ok(until(lambda: 'no data from loorp yet' in c.ask('loorp_overview')),'deleting a person deletes the copy too')
    ok(not er,f'no script errors {er}'); b.close()
c.close(); print('app and connector: %d FAILED'%len(bad) if bad else 'app and connector: pass'); sys.exit(bool(bad))
