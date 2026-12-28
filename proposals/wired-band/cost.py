"""parts lists and the whole prototype cost, two devices. Prices of electronic parts: price list of 27 Dec 2026 (DB). python3 cost.py > cost.txt"""
import sys, os, csv, sqlite3
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE+'/src'); sys.dont_write_bytecode=True
import wband, head
d=sqlite3.connect('/tmp/t/db/p.db'); d.row_factory=sqlite3.Row; EUR=.89; N=2
HAND={'U4','F1','TH3'}   # on the band these three are soldered by hand: chip on the cell side, and two parts whose fee is $3.07 each
def lines(P,k=False):
    L={}
    for p in P:
        if p.get('bom',True) and not p.get('dnp') and p['lcsc']: L.setdefault((p['lcsc'],p['val'],p['fp'].split(':')[-1],p.get('mpn','')),[]).append(p['ref'])
    out=[]
    for (l,v,f,m),refs in L.items():
        r=d.execute('select * from p where lcsc=?',(l,)).fetchone(); assert r,(l,v); out.append(dict(ref=refs,val=v,fp=f,lcsc=l,mpn=m or r['mfr'],price=r['price'],cls=r['basic'],stock=r['stock'],joints=r['joints'] or 0,hand=refs[0] in HAND and k))
    return out
def write(fn,L):
    with open(HERE+'/'+fn,'w',newline='') as f:
        w=csv.writer(f); w.writerow(['Reference','Quantity','Value','Footprint','LCSC','MPN','Price each $','Price $','JLCPCB class','Stock 27 Dec 2026','Fitted by'])
        for x in sorted(L,key=lambda x:x['ref'][0]): w.writerow([' '.join(x['ref']),len(x['ref']),x['val'],x['fp'],x['lcsc'],x['mpn'],x['price'],round(x['price']*len(x['ref']),4),x['cls'],x['stock'],'hand' if x['hand'] else 'JLCPCB'])
def jlc(L):
    a=[x for x in L if not x['hand']]; ext=sum(x['cls']=='Extended' for x in a); parts=N*sum(x['price']*len(x['ref']) for x in a); j=N*sum(x['joints']*len(x['ref']) for x in a)
    return dict(boards=2.0,setup=8.18,stencil=1.53,special=3.07*ext,placing=.0016*j,parts=parts),ext,[x['val'] for x in a if x['cls']=='Extended'],sum(len(x['ref']) for x in a)
B,H=lines(wband.P,True),lines(head.P); write('bom_band.csv',B); write('bom_head.csv',H); fb,eb,xb,nb=jlc(B); fh,eh,xh,nh=jlc(H); sb,sh=sum(fb.values()),sum(fh.values())
print(f'''PROTOTYPE COST FOR TWO DEVICES. $1 = EUR {EUR}. P = price list or shop page, A = assumption.

1  JLCPCB, bill for five boards each, two of each assembled (P, same fee table as docs/v0.2/COST.md)
                     band ({nb} parts)   head ({nh} parts)''')
for k in fb: print(f'   {k:10s}      ${fb[k]:6.2f}            ${fh[k]:6.2f}')
print(f'   together        ${sb:6.2f}            ${sh:6.2f}\n   special parts, $3.07 each: band {eb}: {", ".join(xb)}\n                              head {eh}: {", ".join(xh)}')
mem=[x for x in B if 'U4' in x['ref']][0]['price']; two=sum(x['price'] for x in B if x['hand'] and 'U4' not in x['ref'])
rest=[('Cell 402020, 120 mAh, protection board and built-in 10k thermistor',5.0,'A','LiPol sells the cell without thermistor from 5 pieces and offers to add one; eBay asks $3.45 without data'),
('Thermistor bead 10k B3435 for the cell (MF52D or similar)',.35,'P',''),('Memory chip W25Q128, by hand',mem,'P',''),('Fuse F1 and thermistor TH3 for the band, by hand',two,'P','saves $6.14 of fees per order'),('Coin motor 8 x 3 mm',1.5,'A',''),
('Contacts, 2 pieces, gold, for dry tests only',.6,'A','turned brass, gold plated'),('Spring pins, 2 pieces (C2826552)',.16,'P',''),('Magnets N52 4 x 2 mm, 4 pieces',.8,'P','EUR 0.14 to 0.26 each in EU shops'),
('Wire, polyimide tape, foam, epoxy, silicone, heat pad',2.5,'A',''),('Pod and skin plate, clear and black resin',2.0,'A','own printer or a friend'),('Head shells, printed',.7,'A',''),('Strap',5.0,'A',''),('USB-C cable',2.0,'A','most people have one')]
r=sum(x[1] for x in rest); print('\n2  EVERYTHING ELSE, PER DEVICE'); [print(f'   ${p:5.2f} {k}  {n}{"  ("+t+")" if t else ""}') for n,p,k,t in rest]; print(f'   ${r:5.2f}   together')
per=(sb+sh)/N+r; print(f'\n3  MATERIAL PER DEVICE, two built, before shipping and tax\n   band board ${sb/N:.2f} + head board ${sh/N:.2f} + the rest ${r:.2f} = ${per:.2f}      TARGET $50: {"reached" if per<=50 else f"MISSED by ${per-50:.2f}"}')
hand=2+N*sum(x['price']*len(x['ref']) for x in H); print(f'   If you solder the head yourself (0402 parts!): ${(sb+hand)/N+r:.2f}')
plain=(sb)/N+r+3.5-.16-.7-.4-2; print(f'   With a bought watch cable instead of the head: ${plain:.2f}. Then 5 V lies open on the cable end and nothing checks for sweat. Not recommended.')
def land(vat):
    ship=dict(jlc=12,cells=12,shop=8); du=dict(jlc=2*5/EUR,cells=5/EUR); goods=sb+sh; cn=goods+ship['jlc']+du['jlc']; cells=2*5+3*5*0+ship['cells']+du['cells']; cells5=5*5+ship['cells']+du['cells']
    eu=(r-5.0)*N; return dict(jlc=goods,spare=4,jship=ship['jlc'],jduty=du['jlc'],cells=25,cship=ship['cells'],cduty=du['cells'],eu=eu,eship=ship['shop'],vat=vat*(cn+4+cells5))
print('\n4  WHAT TWO DEVICES COST DELIVERED IN GERMANY (first order, 19 % VAT)'); L=land(.19)
T=[('JLCPCB bill, band and head','jlc','P'),('spare parts JLCPCB adds','spare','A'),('shipping JLCPCB','jship','A'),('customs: 2 kinds of goods x (EUR 3 duty + EUR 2 handling)','jduty','P'),('5 cells with thermistor (smallest order)','cells','A'),('shipping of the cells (lithium)','cship','A'),('customs for the cells','cduty','P'),('everything else from EU shops, VAT included','eu','A/P'),('shipping EU shops','eship','A'),('VAT 19 % on what comes from outside the EU','vat','P')]
for n,k,q in T: print(f'   ${L[k]:6.2f}  {q:4s} {n}')
t=sum(L.values()); t25=sum(land(.25).values()); print(f'   ${t:6.2f}        together, ${t/2:.0f} per device. With 25 % VAT: ${t25:.0f}. My assumptions can be wrong by 15 %: ${t*.85:.0f} to ${t*1.15:.0f}.')
print(f'''   Not in there: SWD programmer about $12 and UPDI adapter about $5 (A), your work, a second round of boards, broken parts.

5  BEFORE ANYBODY WEARS IT
   Contacts and pins with rhodium-ruthenium: no price list found. One maker offers samples from 5 sets, another asks $88 for a sample set of an ordinary
   custom connector (P). Plan $60 to 150 once (A). This is not in the sums above and it is not optional.

6  WHERE THE MONEY GOES THAT WAS NOT IN THE FIRST STUDY ($50)
   the head with its own board ${sh/N:.2f} instead of a $3.50 cable and a $1.50 contact, cell with thermistor $1.55 more.
   Nothing of this can go without giving up a protection. Cheaper only with quantity: at 100 devices the fees fall from ${(fb["setup"]+fb["stencil"]+fb["special"]+fh["setup"]+fh["stencil"]+fh["special"])/N:.2f} to ${(fb["setup"]+fb["stencil"]+fb["special"]+fh["setup"]+fh["stencil"]+fh["special"])/100:.2f} per device: about ${(fb["parts"]+fh["parts"]+fb["placing"]+fh["placing"])/N+.55+1.2+r:.0f} (C).''')
