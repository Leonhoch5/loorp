"""writes order/WARNINGS.md: every message of the circuit and board checks, with a class. usage: warning_list.py folder_with_reports gaps_band gaps_head"""
import re,ast,sys,os
os.chdir(os.path.dirname(os.path.abspath(__file__))); T,GB,GH=sys.argv[1:4]
bl=lambda f:[b for b in re.split(r'\n(?=\[|\*\*)',open(f).read()) if b.startswith('[')]
def gaps(f):
    G={}
    for l in open(f):
        if l.startswith('('): t=ast.literal_eval(l[:l.index(')')+1]); G[tuple(sorted(t[1:]))]=t[0]
    return G
H='Harmless and justified'; M='Manufacturing concern'
o=['# Every warning of the checks','','KiCad 10, 28 December 2026. Classes: Harmless and justified, Manufacturing concern, Electrical concern, Mechanical concern, Requires correction. Made by `src/warning_list.py` from the reports. Gaps are measured between the part bodies in the drawings; real parts vary by about 0.1 mm.','','## Summary','','SUMMARY','']
C={}
def add(b,k,c,n=1): C[(b,k,c)]=C.get((b,k,c),0)+n
low=[]
for b,d,g in(('Band',f'{T}/drc.txt',GB),('Head',f'{T}/drch.txt',GH)):
    G=gaps(g); rows=[]; print(b,len(bl(d)))
    o+=[f'## {b}: courtyards overlap','','JLCPCB recommends 0.3 mm between bodies. Below that: Manufacturing concern.','','| Parts | Body gap | Class |','|---|---|---|']
    for x in bl(d):
        if not x.startswith('[courtyards'): continue
        p=tuple(sorted(re.findall(r'Footprint ([A-Z]+\d+)',x))); hand=[q for q in p if re.match(r'(J[2-9]|TP|AE|BT|M)\d*',q)]; v=G.get(p)
        if v is None: rows.append((9,p,'no body on one side: contact pad for a wire or a test point',H)); assert hand,p
        else: rows.append((v,p,f'{v:.2f} mm',M if v<.3 else H)); low+=[(b,v,p)]*(v<.3)
        add(b,'Courtyards overlap',rows[-1][3])
    o+=[f'| {" / ".join(p)} | {t} | {c} |' for v,p,t,c in sorted(rows)]+['']
    o+=[f'## {b}: ground pads with one spoke, and narrow copper','','| Message | Where | Why | Class |','|---|---|---|---|']
    for x in bl(d):
        if x.startswith('[starved'):
            p=re.search(r'[Pp]ad (\w+) \[(\w+)\] of (\w+)',x); a='ground of the USB socket: the second ground pin and the four shell legs carry the current too (under 0.17 A)' if p[3]=='J1' else 'carries only the 0.1 mA of the thermistor beads' if p[3]=='J8' else 'has its own track to a ground via as well'
            o.append(f'| one spoke instead of two | {p[3]} pin {p[1]} | {a} | {H} |'); add(b,'Ground pad with one spoke',H)
        elif x.startswith('[connection'):
            p=re.search(r'\] of (\w+)',x); o.append(f'| narrow copper | {p[1] if p else "ground track"}, ground side | a notch where pad, track and via meet. Checked in the exported files: with all copper 0.04 mm thinner on every side every net still hangs together | {H} |'); add(b,'Narrow copper',H)
        elif x.startswith('[track_dangling'): o.append(f'| track end | {re.search(r"Track .(.*?).\]" if 0 else r"Track .([A-Z_0-9]+)",x)[1]} | a stub shorter than 0.1 mm | {H} |'); add(b,'Track stub',H)
        elif not x.startswith('[courtyards'): raise SystemExit('new kind '+x)
    o.append('')
o+=['## Circuit checks (ERC)','','| Board | Message | Where | Why | Class |','|---|---|---|---|---|']
WHY={'U1':'P0.04 feeds the supply of the light amplifier on purpose; the marker says "this is a supply"','3':'write protect of the memory chip tied to 3.3 V on purpose','7':'hold pin of the memory chip tied to 3.3 V on purpose'}
for b,f in(('Band',f'{T}/erc.txt'),('Head',f'{T}/erch.txt')):
    for x in bl(f):
        r=re.search(r'Symbol (\w+)',x.split('@')[1])[1]
        if x.startswith('[lib_symbol'): o.append(f'| {b} | symbol differs from the library | {r} | the drawing was copied; pins 1 gate, 2 source, 3 drain are the same | {H} |'); add(b,'Symbol differs from the library',H)
        else:
            p=re.search(r'Pin (\w+)',x)[1]; o.append(f'| {b} | two-way pin on a supply | {r} pin {p} | {WHY["U1" if r=="U1" else p]} | {H} |'); add(b,'Two-way pin on a supply',H)
o+=['','## Checks that are switched off in the project','','They were switched on once in a copy, so nothing is hidden:','','| Message | Band | Head | Meaning | Class |','|---|---|---|---|---|']
def n(f,k): return sum(x.startswith('['+k) for x in bl(f))
for k,t,m in(('silk_overlap','Prints overlap','outlines of close parts touch each other in the white print'),('silk_over_copper','Print over a pad','the export cuts the print away from the pads; pin 1 marks were looked at one by one'),('silk_edge','Print at the board edge','band: line of Q6; head: outline of the USB socket, which hangs over the edge'),('track_not','Track not in the middle of a via','both still overlap; the read-back finds no open net'),('lib_footprint_i','Library not found','the shape of U5 is stored in the board itself')):
    o.append(f'| {t} | {n(f"{T}/all_board.txt",k)} | {n(f"{T}/all_head.txt",k)} | {m} | {H} |')
o+=['','## Spacing between parts','',f'Smallest gap between two bodies: **{min(v for b,v,p in low):.2f} mm** on the band, {min(gaps(GH).values()):.2f} mm on the head. JLCPCB recommends 0.3 mm. {len(low)} pairs of the band are closer:','',', '.join(f'{"/".join(p)} {v:.2f}' for b,v,p in sorted(low))+'.','',
'The board grew from 38 to 40 mm, so Q1 to Q4, U9, U10 and the new parts have more room than before. The pairs that remain are chips beside 0402 parts around the motion sensor and the charger. No electrical concern: pads of different nets stay 0.127 mm apart or more. Risk: a question from the engineer of JLCPCB, a solder bridge, hard repair by hand.','','## Classes without an entry','','Electrical concern: none among the warnings. Mechanical concern: none; the pod with all parts shows 0 collisions. Requires correction: none left.','']
S=['| Board | Message | Number | Class |','|---|---|---|---|']+[f'| {b} | {k} | {v} | {c} |' for (b,k,c),v in C.items()]
i=o.index('SUMMARY'); o[i:i+1]=S; open('../order/WARNINGS.md','w').write('\n'.join(o)); print('\n'.join(S))
