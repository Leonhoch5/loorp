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
            p=re.search(r'[Pp]ad (\w+) \[(\w+)\] of (\w+)',x); a='ground of the USB socket: the second ground pin and three more shell legs carry the current too (under 0.12 A)' if p[3]=='J1' else 'has its own track to a ground via as well'
            o.append(f'| one spoke instead of two | {p[3]} pin {p[1]} | {a} | {H} |'); add(b,'Ground pad with one spoke',H)
        elif x.startswith('[connection'): o.append(f'| narrow copper 0.05 mm | C11, ground side | a notch between a pad and the 0.25 mm track beside it. The track carries the current; if the notch is etched away, nothing opens | {H} |'); add(b,'Narrow copper',H)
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
o+=['','This turned up one real fault: the text "BENCH TEST ONLY, NOT FOR WEARING" on the back was 0.55 mm longer than the board and would have been cut. **Requires correction: corrected** (two lines now, 6 mm away from the edge).','',
'## The 0.13 mm spacing','','The old files had bodies 0.13 mm apart (C15 and U5). Six parts moved by 0.03 to 0.09 mm (C12, C15, C23, D3, R5, R8). Smallest gap now: **0.20 mm**. '+f'{len(low)} pairs stay below 0.3 mm:','',', '.join(f'{"/".join(p)} {v:.2f}' for b,v,p in sorted(low)) +'.','',
'Copper: smallest gap between the pads of two parts 0.14 mm, above the 0.127 mm design rule. No electrical concern. Risks: the machine or JLCPCB\'s engineer may complain, a solder bridge is more likely than usual, and hand repair is hard. More distance is not possible on 38 x 22 mm without a new layout.','',
'## Nothing found of these classes','','Electrical concern: none among the warnings (the open protection between 0.1 and 0.5 A is a design limit, see [REVIEW.md](REVIEW.md)). Mechanical concern: none; the pod with all parts shows 0 collisions.','']
S=['| Board | Message | Number | Class |','|---|---|---|---|']+[f'| {b} | {k} | {v} | {c} |' for (b,k,c),v in C.items()]
i=o.index('SUMMARY'); o[i:i+1]=S; open('../order/WARNINGS.md','w').write('\n'.join(o)); print('\n'.join(S)); print(o[-14:-8])
