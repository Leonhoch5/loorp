"""fabrication files for JLCPCB plus a price list from the real JLCPCB catalogue. usage: fab.py band|pack"""
import subprocess,os,sys,csv,re,json,sqlite3,zipfile,glob,importlib,collections
n=sys.argv[1]; K=os.environ['K']; D=f'../{n}'; F=f'{D}/production'; os.makedirs(F,exist_ok=True); b=f'{D}/loorp_{n}'
g='/tmp/loorp/gerb_'+n; subprocess.run(['rm','-rf',g]); os.makedirs(g)
layers='F.Cu,In1.Cu,In2.Cu,B.Cu,F.Mask,B.Mask,F.Paste,F.Silkscreen,B.Silkscreen,Edge.Cuts' if n=='band' else 'F.Cu,B.Cu,F.Mask,B.Mask,F.Paste,F.Silkscreen,B.Silkscreen,Edge.Cuts'
run=lambda *a: subprocess.run([K,*a],check=True,capture_output=True)
run('pcb','export','gerbers',b+'.kicad_pcb','-o',g+'/','-l',layers,'--subtract-soldermask','--no-x2')
run('pcb','export','drill',b+'.kicad_pcb','-o',g+'/','--excellon-separate-th','--generate-map','--map-format','gerberx2')
with zipfile.ZipFile(f'{F}/loorp_{n}_gerbers.zip','w',zipfile.ZIP_DEFLATED) as z:
    for f in sorted(glob.glob(g+'/*')):
        if 'drl_map' not in f and not f.endswith('.gbrjob'): z.write(f,os.path.basename(f))
run('pcb','export','pos',b+'.kicad_pcb','-o','/tmp/loorp/pos.csv','--format','csv','--units','mm','--side','front')
ROT=[(re.compile(p),a) for p,a in ((r'^SOT-23',-90),(r'^SOIC-',-90),(r'^TSSOP-',-90),(r'^(NXP_)?QFN-',-90))]   # JLCPCB's own zero angle differs for these. Always compare with the preview
m=importlib.import_module(n); parts={p['ref']:p for p in m.P if p.get('bom',True) and not p.get('dnp')}
rows=[]
for r in csv.DictReader(open('/tmp/loorp/pos.csv')):
    if r['Ref'] not in parts: continue
    a=float(r['Rot']); 
    for rx,o in ROT:
        if rx.search(r['Package']): a+=o; break
    rows.append([r['Ref'],f"{float(r['PosX']):.3f}mm",f"{float(r['PosY']):.3f}mm",'Top',f'{a%360:g}'])
assert len(rows)==len(parts),(len(rows),len(parts))
hand={r for r,p in parts.items() if p.get('hand')}   # soldered by hand to save money: two sets of files
def cpl(f,rs): csv.writer(open(f,'w',newline='')).writerows([['Designator','Mid X','Mid Y','Layer','Rotation']]+sorted(rs))
cpl(f'{F}/loorp_{n}_CPL.csv',[r for r in rows if r[0] not in hand])
grp=collections.OrderedDict()
for p in parts.values(): grp.setdefault((p['lcsc'],p['val'].split(' ')[0] if p['lcsc'] in('C2297','C2286') else p['val'],p['fp'].split(':')[1],p.get('mpn','')),[]).append(p['ref'])
merged=collections.OrderedDict()
for (l,v,fp,mp),refs in grp.items():
    k=l; merged.setdefault(k,[v,fp,mp,[]])[3]+=refs
def bom(f,sk=()): csv.writer(open(f,'w',newline='')).writerows([['Comment','Designator','Footprint','JLCPCB Part #','MPN']]+[[v,','.join(refs),fp,l,mp] for l,(v,fp,mp,refs) in merged.items() if refs[0] not in sk])
bom(f'{F}/loorp_{n}_BOM.csv',hand)
if hand: os.makedirs(F+'/with_memory_chip',exist_ok=True); cpl(f'{F}/with_memory_chip/loorp_{n}_CPL.csv',rows); bom(f'{F}/with_memory_chip/loorp_{n}_BOM.csv')
db=sqlite3.connect('/tmp/loorp/db/p.db'); out=[]; tot=0; ext=0; joints=0
for l,(v,fp,mp,refs) in merged.items():
    r=db.execute('select mfr,joints,pj,stock,basic,maker from p where lcsc=?',(l,)).fetchone(); q=2*len(refs)
    pr=[x for x in json.loads(r[2]) if x['qFrom']<=q and (x['qTo'] is None or q<=x['qTo'])][0]['price'] if r else 0
    out.append(dict(lcsc=l,mpn=r[0],value=v,refs=refs,qty=len(refs),price=pr,line=round(pr*q,4),stock=r[3],kind=r[4],maker=r[5],by_hand=refs[0] in hand))
    if refs[0] in hand: continue
    tot+=pr*q; ext+=r[4]=='Extended'; joints+=r[1]*q if r[1] else 0
json.dump(dict(parts=out,parts_total=round(tot,2),extended=ext,joints=joints),open(f'{F}/cost.json','w'),indent=1,ensure_ascii=False)
fees=dict(PCB=2.0,setup=8.18,stencil=1.53,extended=round(3.07*ext,2),placement=round(.0016*joints,2),parts=round(tot,2)); print(n,fees,'=',round(sum(fees.values()),2),'lines',len(out))
for o in sorted(out,key=lambda o:-o['line'])[:12]: print('  ',o['lcsc'],o['mpn'],o['kind'],o['qty'],o['price'],o['line'],o['stock'])
