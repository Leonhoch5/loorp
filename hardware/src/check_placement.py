"""Second check of the placement list: puts JLCPCB's own part shape at the place and angle written in the CPL file and looks whether every pin lands on the right pad.
Reads only the exported CPL and BOM, the pad places of the board (dump_pads.py) and jlc_footprints.json. usage: check_placement.py folder name pads.json"""
import csv,json,math,sys
D,N,PADS=sys.argv[1:4]; LIB=json.load(open(__file__.rsplit('/',1)[0]+'/jlc_footprints.json' if '/' in __file__ else 'jlc_footprints.json')); IDS={v['id']:v for v in LIB.values()}
num={r:x['JLCPCB Part #'] for x in csv.DictReader(open(f'{D}/loorp_{N}_BOM.csv')) for r in x['Designator'].split(',')}; B={}
for ref,n,side,x,y,th in json.load(open(PADS)): B.setdefault(ref,[]).append((n,x,y))
ok=0; bad=[]; none=[]; worst=(0,'')
for r in csv.DictReader(open(f'{D}/loorp_{N}_CPL.csv')):
    ref=r['Designator']; L=LIB.get(num[ref]); X,Y=float(r['Mid X'][:-2]),-float(r['Mid Y'][:-2]); a=math.radians(-float(r['Rotation']))
    if not L: none.append(ref); continue
    for n,x,y in L['pads']:
        n=L['map'].get(n,n); px,py=X+x*math.cos(a)-y*math.sin(a),Y+x*math.sin(a)+y*math.cos(a); d=sorted((math.hypot(px-b[1],py-b[2]),b[0]) for b in B[ref])
        if not any(b[0]==n for b in B[ref]): continue      # heat pads that the board counts differently
        w=min(v for v,m in d if m==n)
        if d[0][1]!=n or w>.4: bad.append(f'{ref}: library pin {n} lands {w:.2f} mm away, nearest is pin {d[0][1]}')
        worst=max(worst,(w,ref))
    ok+=1
plain=[x for x in none if x[0] in 'RCF' or x.startswith('TH')]
print(f'{N}: {ok} parts checked pin by pin, wrong: {len(bad)}; largest pad offset {worst[0]:.2f} mm ({worst[1]}). Without a stored shape: {len(plain)} plain R, C, fuse, thermistor (no direction); NOT PROVEN: {[x for x in none if x not in plain]}'); [print('   ',b) for b in bad]; sys.exit(bool(bad))
