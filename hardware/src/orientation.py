"""writes checks/orientation.md from the exported files, the board and jlc_footprints.json. usage: orientation.py (after order.py and dump_pads.py)"""
import json,sys,csv,collections,os
os.chdir(os.path.dirname(os.path.abspath(__file__))); LIB=json.load(open('jlc_footprints.json')); A=json.load; F={'wired_band':'band','charging_head':'head'}
DS={'U1':'pin 1 = DEC1, dot on the case. Nordic nRF52832 QFAA','U2':'pin 1 = TS, 2 = OUT, 6 = IN. TI BQ21040 DBV','U3':'pin 1 = VSS, 2 = VOUT, 3 = VIN. Torex XC6206 SOT-23','U5':'pin 1 = VDDIO, 14 = VDD, dot on the case. NXP MMA8452Q','U6':'pin 1 = OUT A, 4 = VSS, 8 = VDD. Microchip MCP6002','U7':'pin 1 = TRIPSET0, 3 = OUT, 5 = VS. TI TMP302','U8':'pin 1 = 1CLR, 7 = GND, 14 = VCC. TI SN74HCS74 BQA','U9':'pin 1 = 1OUT, 4 = GND, 8 = V+. TI LM393B DDF',
'Q1':'1 = gate, 2 = source, 3 = drain. BSS138','Q6':'1 = gate, 2 = source, 3 = drain. AO3401A','Q8':'1 = gate, 2 = source, 3 = drain. 2N7002W','D1':'both ways round the same (CA type)','D2':'bar = cathode. B5817WS (maker Hongjiacheng)','D3':'1, 2 = anodes, 3 = cathode. BAT54CW','D6':'bar = cathode. 1N5819WS','D7':'bar = cathode. 1N4148WS','D8':'bar = cathode. BAS70WS',
'LED':'cathode mark = minus','LED5':'cathode mark = minus','PD1':'wide lead = cathode. Osram BPW34S','Y1':'pins 1 and 3 = crystal, same after half a turn','Y2':'no direction','L1':'no direction','J1':'A12 at the right, opening over the board edge. HRO TYPE-C-31-M-17'}
DS.update({'U10':DS['U9'],'U11':DS['U9'],'D10':DS['D6'],'Q9':DS['Q6'],'Q10':DS['Q8'],'D2':'bar = cathode. B16WS','D9':'1 = anode 1, 2 = cathode 2, 3 = middle. BAT54SW (same in the data sheets of Nexperia, onsemi, Diotec)'})
DH={'U1':'pin 1 = OUT, 4 = EN, 6 = IN, pad = ground. TI TPS25200 DRV','U2':DS['U8'],'U3':'pin 1 = 1OUT, 4 = GND, 8 = V+. onsemi LM393 SOIC','U4':'pin 1 = 1OUT, 4 = GND, 8 = V+. onsemi LM393 SOIC','Q1':DS['Q6'],'Q2':DS['Q8'],'D1':DS['D1'],'D2':DS['LED'],'D3':DS['LED'],'D4':'bar = cathode. 1N5819WS','D5':'bar = cathode. 1N4148WS','D7':'bar = cathode. 1N4148WS','D6':'1, 2 = cathodes, 3 = both anodes. BAT54AW (same in the data sheets of Nexperia, onsemi, Diotec)','J1':DS['J1']}
def where(x,y): return (('top' if y<-.25 else 'bottom' if y>.25 else '')+' '+('left' if x<-.25 else 'right' if x>.25 else '')).strip() or 'middle'
o=['# Direction of every part','','Made by `src/orientation.py` from the exported files. **Datasheet** = pin order of the maker, compared with our circuit. **On the board** = where pin 1 or the cathode lies, seen from the parts side with the writing upright (same as `check_directions.png`).','',
'**How the angle was proven.** JLCPCB places its own library shape, and its zero angle differs from KiCad\'s. For each part number the pads of that shape were taken from public copies of the library (sources below). Turned to the angle in the CPL file, every pin must land on the pad with the same number. `src/check_placement.py` repeats this from the exported files. JLCPCB\'s own preview is still the last word: the library can change.','']
bad={}
for n,t,D,P in(('wired_band','Band',DS,'/tmp/loorp/pb.json'),('charging_head','Charging head',DH,'/tmp/loorp/ph.json')):
    pads=collections.defaultdict(list); [pads[r].append((k,x,y)) for r,k,s,x,y,h in json.load(open(P))]
    pos={r['Designator']:(float(r['Mid X'][:-2]),-float(r['Mid Y'][:-2]),r['Rotation']) for r in csv.DictReader(open(f'../two_boards/{F[n]}/loorp_{n}_CPL.csv'))}
    o+=[f'## {t}','','| Part | Maker\'s number | JLCPCB no. | Case | Datasheet | Pin 1 / cathode on the board | Angle in KiCad | Library turn | **Angle in CPL** | Largest pad error | State |','|---|---|---|---|---|---|---|---|---|---|---|']; plain=collections.OrderedDict()
    for r,l,v,m,fp,k,turn,dx,dy,e,e2,c in json.load(open(f'/tmp/loorp/order/{n}_angles.json')):
        if r[0] in 'RC' or r[0]=='F' or r.startswith('TH') or r[0]=='L' and not r.startswith('LED'): plain.setdefault((l,m,fp),[]).append(r); continue
        d=D.get(r) or D.get('Q1' if r[0]=='Q' and D is DS and r in('Q2','Q3','Q4','Q5') else 'Q6' if r=='Q7' else 'PD1' if r=='PD2' else 'LED' if r.startswith('LED') else '?','')
        b=pads[r]; cx=sum(p[1] for p in b)/len(b); cy=sum(p[2] for p in b)/len(b); q=[p for p in b if p[0]==('A12' if r=='J1' else '1')][0]; w=where(q[1]-cx,q[2]-cy)
        sym=r in('Y2','D1'); st='**proven**' if e is not None else '**NOT PROVEN, check in the preview**'
        if r=='J1': st+=f'; centre moved {abs(dy):.2f} mm, look at its position'
        o.append(f'| {r} | {m} | {l} | {fp.split("_")[0] if len(fp)<26 else fp[:24]} | {d} | {"no direction" if sym else w} | {k:g}° | {turn}° | **{c:g}°** | {"-" if e is None else f"{e:.2f} mm"} | {st} |')
    o+=['','Parts without a direction (resistors, ceramic capacitors, inductor, fuse, thermistor). All capacitors are ceramic, none is polarised:','','| Parts | Maker\'s number | JLCPCB no. | Case |','|---|---|---|---|']+[f'| {" ".join(x)} | {m} | {l} | {fp} |' for (l,m,fp),x in plain.items()]+['']
o+=['## Sources of the library shapes','','| JLCPCB no. | Library shape | Proof | Found in |','|---|---|---|---|']
use={r['JLCPCB Part #'] for n in('wired_band','charging_head') for r in csv.DictReader(open(f'../two_boards/{F[n]}/loorp_{n}_BOM.csv'))}
for l,v in LIB.items():
    if l in use: o.append(f'| {l} | {v["name"]} | {v["how"]} | {"/".join(v["source"].split("/")[:2])} |')
o+=['','Library IDs per part number: public list in Averyy/pcbparts-mcp (October 2026). Two parts with the same ID use the same shape.','','**LED5** was changed from XL-1608IRC940 (no public copy of its shape) to E6C0603IRAC1UDA(940nm): same size, same light, and it shares its library shape with the red LED C2286, whose direction is proven.']
open('../checks/orientation.md','w').write('\n'.join(o)+'\n')
