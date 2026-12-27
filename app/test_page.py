"""The whole app in a real browser against a simulated band: python3 app/test_page.py [folder for pictures]. Needs Playwright."""
import sys,os
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__)); PIC=sys.argv[1] if len(sys.argv)>1 else None
BAND='''
const crc=(d)=>{let c=0xffff;for(const b of d){c^=b<<8;for(let i=0;i<8;i++)c=c&0x8000?((c<<1)^0x1021)&0xffff:(c<<1)&0xffff}return c};
const frame=(k,s,p)=>{const f=new Uint8Array(p.length+5);f.set([k,s,p.length]);f.set(p,3);const c=crc(f.subarray(0,-2));f[f.length-2]=c&255;f[f.length-1]=c>>8;return f};
window.SIM={first:0,next:3000,dropAt:null,diag:true,end:Math.floor(Date.now()/60000)*60,opens:0,cmds:[]};
globalThis.LoorpTransport=class{device={id:'sim'};seq=0;
 async open(f,c){SIM.opens++;this.f=f;this.c=c;this.up=true;SIM.t=this}
 close(){this.up=false}
 cut(){this.up=false;this.c()}
 async send(f){const k=f[0],s=f[1],p=f.slice(3,f.length-2);SIM.cmds.push(k);const re=(st,b=[])=>setTimeout(()=>this.up&&this.f(frame(k|128,s,Uint8Array.of(st,...b))),1),u32=(...n)=>[...new Uint8Array(new Uint32Array(n).buffer)];
  if(k===1)return re(0,[7,0,2,2,80,...u32(1000,SIM.next-SIM.first,SIM.end)]);if([2,3,6,15].includes(k))return re(0);if(k===8)return re(0,u32(SIM.first,SIM.next));
  if(k===65){if(!SIM.diag)return re(2);const b=new Uint8Array(29),v=new DataView(b.buffer);b[0]=1;b.set([9,8,7,6,5,4,3,2],1);v.setUint16(14,3890,true);v.setInt16(18,3310,true);v.setInt16(20,3240,true);v.setUint16(22,41,true);b[24]=3;b[25]=63;b[26]=94;return re(0,b)}
  if(k===9){re(0);const v=new DataView(p.buffer),a=v.getUint32(0,true),n=v.getUint32(4,true),end=Math.min(SIM.next,a+n);let i=a;const go=()=>{for(let q=0;q<100&&i<end;q++,i++){if(!this.up)return;if(SIM.dropAt!==null&&i>=SIM.dropAt){SIM.dropAt=null;return this.cut()}const b=new Uint8Array(18),w=new DataView(b.buffer),t=SIM.end-(SIM.next-i)*60,h=new Date(t*1000).getHours(),z=h<7;w.setUint32(0,i,true);w.setUint32(4,t,true);w.setUint16(8,z?540:780,true);w.setUint16(10,z?48:0,true);w.setInt16(12,3400,true);w.setUint16(14,z?0:4,true);b[16]=88;b[17]=2|(z?64:0);this.f(frame(36,this.seq++&255,b))}if(i<end)setTimeout(go,1);else this.f(frame(37,this.seq++&255,Uint8Array.from(u32(end))))};return void setTimeout(go,3)}
  re(2)}};
'''
COUNT='''async()=>{const d=await new Promise(o=>{const r=indexedDB.open('loorp');r.onsuccess=()=>o(r.result)}),a=s=>new Promise(o=>{d.transaction(s).objectStore(s).getAll().onsuccess=e=>o(e.target.result)});const p=await a('people'),m=await a('minutes'),b=await a('bands');return {people:Object.fromEntries(p.map(x=>[x.name,m.filter(q=>q.p===x.id).length])),doubles:m.length-new Set(m.map(q=>[q.p,q.b,q.r,q.i].join())).size,owner:p.find(x=>x.id===b[0]?.owner)?.name,next:b[0]?.next,shared:(()=>{const s=new Map();for(const q of m){if(q.b==='demo')continue;const k=q.b+q.r+'/'+q.i;s.set(k,(s.get(k)||new Set).add(q.p))}return [...s.values()].filter(x=>x.size>1).length})()}}'''
bad=[]
def ok(c,t): print(('ok  ' if c else 'BAD ')+t); bad.append(t) if not c else None
with sync_playwright() as p:
    b=p.chromium.launch(); x=b.new_context(viewport={'width':412,'height':900},device_scale_factor=2,color_scheme='light',timezone_id='Europe/Berlin',locale='en-GB'); x.add_init_script(BAND); g=x.new_page(); er=[]; g.on('pageerror',lambda e:er.append(str(e)))
    say=lambda: g.inner_text('#say')
    def person(n): g.click('nav [data-t=people]'); g.click('#add'); g.fill('[name=name]',n); g.fill('[name=birthYear]','1995'); g.click('dialog button.main'); g.wait_for_function(f"document.querySelector('#who').selectedOptions[0]?.textContent==='{n}'")
    g.goto('file://'+HERE+'/loorp.html'); g.wait_for_selector('#add'); g.click('#add'); g.fill('[name=name]','Anna'); g.click('dialog button.main'); g.wait_for_function("document.querySelector('#who').selectedOptions[0]?.textContent==='Anna'")
    ok('No sleep' in g.inner_text('#view'),'empty day does not invent anything')
    g.click('#connect'); g.wait_for_selector('dialog[open]'); ok('50 h' in g.inner_text('dialog'),'old recordings: asks whose they are'); g.evaluate('SIM.dropAt=1500'); g.click('dialog button[value=mine]'); g.wait_for_function("/minutes saved for Anna/.test(document.querySelector('#say').textContent)",timeout=30000); c=g.evaluate(COUNT); print(c)
    ok(c['people']['Anna']==3000 and c['doubles']==0,'connection lost in the middle: all 3000 minutes, none twice'); ok(g.evaluate('SIM.opens')>=2,'came back by itself')
    n=g.evaluate('SIM.cmds.length'); person('Ben'); g.click('#connect'); g.wait_for_function("document.querySelector('#connect').textContent==='Connect band'"); g.evaluate('SIM.next+=100;SIM.end+=6000'); g.click('#connect'); g.wait_for_selector('dialog[open]'); ok('belongs to Anna' in g.inner_text('dialog'),"Ben connects Anna's band: is told so"); g.click('dialog button[value=cancel]'); g.wait_for_function("/Nothing was saved/.test(document.querySelector('#say').textContent)"); c=g.evaluate(COUNT); ok(c['people']['Ben']==0 and c['people']['Anna']==3000,'cancel changes nothing')
    g.click('nav [data-t=band]'); g.click('#sync'); g.wait_for_selector('dialog[open]'); g.click('dialog button[value=hand]'); g.wait_for_function("/From now on the band records for Ben/.test(document.querySelector('#say').textContent)"); c=g.evaluate(COUNT); print(c); ok(c['people']=={'Anna':3100,'Ben':0} and c['owner']=='Ben','hand over: old minutes to Anna, band to Ben')
    g.evaluate('SIM.next+=50;SIM.end+=3000'); g.click('#sync'); g.wait_for_function("/50 new minutes saved for Ben/.test(document.querySelector('#say').textContent)"); c=g.evaluate(COUNT); ok(c['people']=={'Anna':3100,'Ben':50} and c['shared']==0,'new minutes only to Ben, no minute belongs to two people')
    t=g.inner_text('#view'); ok('Thermistor' in t and '32.4' in t,'state of the band is shown')
    if PIC: g.screenshot(path=PIC+'/app_band.png',full_page=True)
    g.click('#connect'); g.wait_for_function("document.querySelector('#connect').textContent==='Connect band'"); g.evaluate('SIM.diag=false'); g.click('#connect'); g.wait_for_selector('dialog[open]'); ok('New band' in g.inner_text('dialog'),'a LOOPØ or older band without serial number still works'); g.click('dialog button[value=cancel]'); g.wait_for_timeout(200); g.click('#connect')
    g.click('nav [data-t=people]'); g.click('#demo'); g.wait_for_function("document.querySelector('#who').selectedOptions[0]?.textContent==='Demo'"); g.wait_for_selector('.part'); t=g.inner_text('#view'); ok('Below your usual' in t and 'invented' in t,'made-up data: verdict with reasons, marked as made up')
    ok(g.evaluate('document.documentElement.scrollWidth')<=412,'fits a phone')
    k=g.evaluate('SIM.opens'); g.click('#connect'); g.wait_for_timeout(300); ok('do not mix' in say() and g.evaluate('SIM.opens')==k,'a real band is never given to the made-up person')
    if PIC: g.screenshot(path=PIC+'/app.png',full_page=True); g.click('nav [data-t=trends]'); g.wait_for_selector('h2:text("Temperature inside")'); g.screenshot(path=PIC+'/app_trends.png',full_page=True); g.emulate_media(color_scheme='dark'); g.click('nav [data-t=workouts]'); g.wait_for_selector('#health'); g.screenshot(path=PIC+'/app_dark.png'); g.emulate_media(color_scheme='light')
    g.click('nav [data-t=people]')
    with g.expect_download() as d: g.click('section:has(h2:text-is("Anna")) [data-a=json]')
    f=d.value.path(); 
    with g.expect_file_chooser() as fc: g.click('#restore')
    fc.value.set_files({'name':'a.json','mimeType':'application/json','buffer':open(f,'rb').read()}); g.wait_for_function("/3100 minutes loaded/.test(document.querySelector('#say').textContent)"); ok(True,'save everything and load it again: 3100 minutes')
    g.click('section:has(h2:text-is("Anna")) [data-a=del]'); g.click('dialog button[value=yes]'); g.wait_for_function("document.querySelector('#say').textContent==='Deleted.'"); c=g.evaluate(COUNT); print(c); ok('Anna' not in c['people'] and c['people']['Ben']==50 and c['people']['Anna (loaded)']==3100,'delete one person: the others keep theirs')
    ok(not er,'no script errors '+str(er)); b.close()
print('app: %d FAILED'%len(bad) if bad else 'app: pass'); sys.exit(bool(bad))
