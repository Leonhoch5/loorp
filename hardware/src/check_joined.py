"""reads only the exported files. joined board = band as ordered alone + charging head as ordered alone, turned by 180 degrees? usage: check_joined.py saw band.net head.net pads.json [folder with the files of the joined board, else ../order]"""
import sys,os,re,csv,json,subprocess,tempfile,numpy as np,cv2
K,NB,NH,PADS=sys.argv[1:5]; HERE=os.path.dirname(os.path.abspath(__file__)); W=HERE+'/..'; G={'saw':3.0}[K]; XO=100-G-26; N='joined_'+K; J=sys.argv[5] if len(sys.argv)>5 else f'{HERE}/../order'; bad=[]
SRC=open(W+'/src/check_gerbers.py').read().replace('((x-100)*S+M)',f'((x-{XO})*S+M)'); assert f'x-{XO}' in SRC
def reader(folder,name):
    sys.argv=['x',folder,name,'n','p',str(68+G),'23.5']; ns={}; exec(SRC.split("if __name__")[0],ns); return ns
j,b,h=reader(J,N),reader(W+'/two_boards/band','wired_band'),reader(W+'/two_boards/head','charging_head')
p0=h['px']; h['px']=lambda x,y: p0(200-G-x,-223.5-y)          # 180 degrees and the shift; every pad shape is symmetric, so turning the centre is enough
print(f'{N}: against the single boards, 0.01 mm per pixel')
band=np.zeros(j['shape'],bool); band[:,int((100-XO)*100)+20-5:]=True
for l in('F_Cu','B_Cu','In1_Cu','In2_Cu','F_Mask','B_Mask','F_Paste','F_Silkscreen','B_Silkscreen'):
    a=j['draw'](j['files'][l])>0; o=b['draw'](b['files'][l])>0; o|=h['draw'](h['files'][l])>0 if l in h['files'] else False; d=cv2.erode((a!=o).astype(np.uint8),np.ones((3,3),np.uint8))>0; nb=int((d&band).sum()); nh=int((d&~band).sum()); t=''
    if l[:2]=='In' and nh:                                     # the head has two layers alone. On the inner layers only the rings of its holes may appear
        m=np.zeros(j['shape'],np.uint8); [j['line'](m,(200-G-x,-223.5-y),(200-G-x2,-223.5-y2),D+.75,255) for D,x,y,x2,y2 in h['drills'](h['files']['PTH'])]; r=int((d&~band&(m==0)).sum()); t=f', all of it rings round its own holes' if r==0 else f', {r} px NOT explained'; bad+=[l] if r else []
    elif nh and (l.endswith('Silkscreen') and K=='saw' or l.endswith('Mask') and K=='snap'):
        x0,x1=int((100-G-.25-XO)*100)+20,int((100+.25-XO)*100)+20; r=int((d[:,:x0]).sum()+d[:,x1:].sum()); t=', all of it in the neck (saw lines or break-off holes)' if r==0 else ' NOT explained'; bad+=[l] if r else []; nb=int((d[:,x1:]).sum())
    elif nh: bad.append(l)
    if nb: bad.append(l+' band')
    print(f'   {l:13s} band part differs: {nb} px, head part: {nh} px{t}')
R=lambda f,s: sorted((round(D,3),)+tuple(round(v,3) for v in s(*q)) for D,*q in f)
same=lambda *q:q; turn=lambda x,y,x2,y2:(200-G-x,-223.5-y,200-G-x2,-223.5-y2); norm=lambda L: sorted((D,)+tuple(sorted([(a,c),(e,f)])) for D,a,c,e,f in L)
for t in('PTH','NPTH'):
    A=norm(R(j['drills'](j['files'][t]),same)); B=norm(R(b['drills'](b['files'][t]),same)+R(h['drills'](h['files'][t]),turn)); x=[q for q in A if q not in B]; m=[q for q in B if q not in A]; ok=not m and (not x or t=='NPTH' and K=='snap' and len(x)==20 and all(q[0]==.6 for q in x)); bad+=[] if ok else [t]
    print(f'   {t} holes: {len(A)}, missing {len(m)}, additional {len(x)}'+(' (the 20 break-off holes)' if x and ok else ''))
C=lambda f:{r['Designator']:r for r in csv.DictReader(open(f))}; mm=lambda s:float(s[:-2])
cj,cb,ch=C(f'{J}/loorp_{N}_CPL.csv'),C(W+'/two_boards/band/loorp_wired_band_CPL.csv'),C(W+'/two_boards/head/loorp_charging_head_CPL.csv'); up=lambda r: re.sub(r'\d+$',lambda m:str(int(m[0])+100),r)
e=[r for r in cb if cj.get(r)!=cb[r]]
for r,q in ch.items():
    c=cj.get(up(r)); e+=[] if c and abs(mm(c['Mid X'])-(200-G-mm(q['Mid X'])))<.0015 and abs(mm(c['Mid Y'])-(-223.5-mm(q['Mid Y'])))<.0015 and (float(c['Rotation'])-float(q['Rotation'])-180)%360==0 and c['Layer']=='Top' else [up(r)]
B=lambda f:{x:r['JLCPCB Part #'] for r in csv.DictReader(open(f)) for x in r['Designator'].split(',')}
bj,bb,bh=B(f'{J}/loorp_{N}_BOM.csv'),B(W+'/two_boards/band/loorp_wired_band_BOM.csv'),B(W+'/two_boards/head/loorp_charging_head_BOM.csv'); q={**bb,**{up(r):v for r,v in bh.items()}}
print(f'   CPL: {len(cb)} band parts letter by letter the same, {len(ch)} head parts turned by 180 degrees; wrong: {e or "none"}; total {len(cj)}'); print(f'   BOM: every part has the same JLCPCB number as before: {bj==q}; parts in BOM and CPL the same: {set(bj)==set(cj)}'); bad+=(['CPL'] if e or len(cj)!=len(cb)+len(ch) else [])+([] if bj==q and set(bj)==set(cj) else ['BOM'])
# connections once more on the whole joined board: net lists of both schematics together
T=tempfile.mkdtemp(); o=['(export (nets']
for f,pre,g in((NB,'',lambda r:r),(NH,'H_',up)):
    s=open(f).read()
    for m in re.split(r'\n\t*\s*\(net\s',s[s.index('(nets'):])[1:]: o.append('\t\t(net (name "%s%s")'%(pre,re.search(r'\(name "([^"]*)"\)',m)[1])+' '.join(f'(node (ref "{g(a)}") (pin "{c}"))' for a,c in re.findall(r'\(ref "([^"]+)"\)\s*\(pin "([^"]+)"\)',m))+')')
open(T+'/n.net','w').write('\n'.join(o)); open(T+'/c.py','w').write(SRC); r=subprocess.run([sys.executable,T+'/c.py',J,N,T+'/n.net',PADS,str(68+G),'23.5'],capture_output=True,text=True); print(r.stdout.rstrip()+r.stderr[-600:]); bad+=['connections'] if r.returncode else []
r=subprocess.run([sys.executable,W+'/src/check_placement.py',J,N,PADS],capture_output=True,text=True); print('  ',r.stdout.rstrip()+r.stderr[-400:]); bad+=['placement'] if r.returncode else []
print('RESULT',N,'ALL THE SAME' if not bad else f'PROBLEMS {bad}'); sys.exit(bool(bad))
