"""parts lists and the whole prototype cost, two devices. JLCPCB: real quote of 29 Dec 2026 (QB, QH). Prices of single parts: price list of 27 Dec 2026 (DB). python3 cost.py > cost.txt"""
import sys, os, csv, sqlite3
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE+'/src'); sys.dont_write_bytecode=True
import wband, head
d=sqlite3.connect('/tmp/t/db/p.db'); d.row_factory=sqlite3.Row; EUR=.89; N=2
HAND={'U4'}   # JLCPCB fits everything except the memory chip: it sits on the other side, and the cheap line fits one side only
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
B,H=lines(wband.P,True),lines(head.P); write('bom_band.csv',B); write('bom_head.csv',H); fb,eb,xb,nb=jlc(B); fh,eh,xh,nh=jlc(H); eb_,eh_=sum(fb.values()),sum(fh.values())
# real quote of jlcpcb.com, 29 Dec 2026: 5 boards each, 2 assembled, Economic, both boards 1.0 mm thick, before shipping and tax
QB={'boards':8.05,'parts':30.75,'special parts, fee':33.99,'set-up':8.24,'stencil':1.55,'placing':2.44,'confirm placement':.45,'nitrogen':.86}; QH={'boards':4.15,'parts':8.42,'special parts, fee':15.45,'set-up':8.24,'stencil':1.55,'placing':.95,'confirm placement':.45,'nitrogen':.86}
sb,sh=round(sum(QB.values()),2),round(sum(QH.values()),2); assert (sb,sh)==(86.33,40.07)
print(f'''PROTOTYPE COST FOR TWO DEVICES. $1 = EUR {EUR}. Q = real quote, P = price list or shop page, A = assumption.

1  JLCPCB, five boards each, two of each assembled. Real quote of jlcpcb.com, 29 Dec 2026, Economic assembly, both boards 1.0 mm, before shipping and tax (Q)
                         band ({nb} parts)   head ({nh} parts)''')
for k in QB: print(f'   {k:20s} ${QB[k]:6.2f}            ${QH[k]:6.2f}')
print(f'''   together             ${sb:6.2f}            ${sh:6.2f}            both ${sb+sh:.2f}
   special parts, ${QB["special parts, fee"]/eb:.2f} each: band {eb}: {", ".join(xb)}
                              head {eh}: {", ".join(xh)}
   My estimate from the price list of 27 Dec was too low: band ${eb_:.2f}, head ${eh_:.2f}, both ${eb_+eh_:.2f}. The quote is {100*((sb+sh)/(eb_+eh_)-1):.0f} % higher.
   Parts ${QB["parts"]+QH["parts"]:.2f} instead of ${fb["parts"]+fh["parts"]:.2f} (probably spare parts, A), boards ${QB["boards"]+QH["boards"]:.2f} instead of ${fb["boards"]+fh["boards"]:.2f},
   placing ${QB["placing"]+QH["placing"]:.2f} instead of ${fb["placing"]+fh["placing"]:.2f}.
   The assembly remark and crystal Y2 can still cost extra after JLCPCB's review.''')
mem=[x for x in B if 'U4' in x['ref']][0]['price']
rest=[('Cell 402020, 120 mAh, with protection board, no thermistor needed',5.0,'A','sample price of DNK or LiPol, to be asked'),
('Two film sensors 10k 1 %, B 3435, on the cell (MF55 103F3435)',.44,'P','C394026'),('Memory chip W25Q128, by hand',mem,'P',''),('Coin motor 8 x 3 mm',1.5,'A',''),
('Contacts, 2 pieces, gold, for dry tests only',.6,'A','turned brass, gold plated'),('Spring pins, 2 pieces (C2826552)',.16,'P',''),('Magnets N52 4 x 2 mm, 4 pieces',.8,'P','EUR 0.14 to 0.26 each in EU shops'),
('Wire, polyimide tape, foam, epoxy, silicone, heat pad',2.5,'A',''),('Pod and skin plate, clear and black resin',2.0,'A','own printer or a friend'),('Head shells, printed',.7,'A',''),('Strap',5.0,'A',''),('USB-C cable',2.0,'A','most people have one')]
r=sum(x[1] for x in rest); print('\n2  EVERYTHING ELSE, PER DEVICE'); [print(f'   ${p:5.2f} {k}  {n}{"  ("+t+")" if t else ""}') for n,p,k,t in rest]; print(f'   ${r:5.2f}   together')
per=(sb+sh)/N+r; print(f'\n3  MATERIAL PER DEVICE, two built, before shipping and tax\n   band board ${sb/N:.2f} + head board ${sh/N:.2f} + the rest ${r:.2f} = ${per:.2f}      TARGET $50: {"reached" if per<=50 else f"MISSED by ${per-50:.2f}"}')
hand=QH['boards']+N*sum(x['price']*len(x['ref']) for x in H); print(f'   If you solder the head yourself (0402 parts!): ${(sb+hand)/N+r:.2f} (boards Q, parts P)')
plain=(sb)/N+r+3.5-.16-.7-.4-2; print(f'   Without the head, with a bought watch cable: ${plain:.2f}. Then 5 V lies open on the cable end and nothing checks for sweat. Not recommended.')
def land(vat):
    ship=dict(jlc=12,cells=12,shop=8); du=dict(jlc=2*5/EUR,cells=5/EUR); goods=sb+sh; cn=goods+ship['jlc']+du['jlc']; cells=2*5+3*5*0+ship['cells']+du['cells']; cells5=5*5+ship['cells']+du['cells']
    eu=(r-5.0)*N; return dict(jlc=goods,jship=ship['jlc'],jduty=du['jlc'],cells=25,cship=ship['cells'],cduty=du['cells'],eu=eu,eship=ship['shop'],vat=vat*(cn+cells5))
print('\n4  WHAT TWO DEVICES COST DELIVERED IN GERMANY (first order, 19 % VAT)'); L=land(.19)
T=[('JLCPCB bill, band and head','jlc','Q'),('shipping JLCPCB','jship','A'),('customs: 2 kinds of goods x (EUR 3 duty + EUR 2 handling)','jduty','P'),('5 cells (smallest order)','cells','A'),('shipping of the cells (lithium)','cship','A'),('customs for the cells','cduty','P'),('everything else from EU shops, VAT included','eu','A/P'),('shipping EU shops','eship','A'),('VAT 19 % on what comes from outside the EU','vat','P')]
for n,k,q in T: print(f'   ${L[k]:6.2f}  {q:4s} {n}')
t=sum(L.values()); t25=sum(land(.25).values()); print(f'   ${t:6.2f}        together, ${t/2:.0f} per device. With 25 % VAT: ${t25:.0f}. My assumptions can be wrong by 15 %: ${t*.85:.0f} to ${t*1.15:.0f}.')
CNY=6.69
fees=20*(eb+eh); parts=(fb['parts']+fh['parts'])*CNY; place=(fb['placing']+fh['placing'])*CNY
G=[('Making both boards, 5 pieces each',35,250,'A','jlc.com, low = special offer for small 4-layer boards applies, high = it does not'),('Assembly: set-up and stencils',100,100,'P','¥50 per design'),('Assembly: placing',place,place,'P',''),
(f'Assembly: fee for {eb+eh} special parts',fees,fees*1.25,'P/A','¥20 each; high = some "preferred" parts count as special'),('Electronic parts on the boards',parts,parts*1.15,'P/A','price list 27 Dec; high = the shop adds spares'),
('Cells: 5 pieces, smallest order',5*20,5*45,'A','no price from DNK or LiPol'),('Film sensors 4, memory chips 2, fuses 2',(4*.2197+2*mem+.1)*CNY,(4*.2197+2*mem+.1)*CNY*1.3,'P',''),
('Contacts and spring pins, gold, dry tests only',10,40,'A','turned part made to drawing: a maker may ask much more for 4 pieces'),('Magnets 8, motors 2',25,50,'A',''),('USB-C cables 2',15,30,'A',''),
('Printing: 2 pods, 2 heads, 2 covers',40,120,'A','resin; the head needs about 13 cm3 each now'),('Straps 2, foam, tape, epoxy, silicone, wire',60,120,'A',''),
('Shipping in China: boards free (advertised), 4 small parcels, 1 with cells',30,60,'A',''),('Tax',0,0,'P','Chinese shop prices include it')]
lo=sum(x[1] for x in G); hi=sum(x[2] for x in G)
print('''\n4b TWO COMPLETE DEVICES, DELIVERED IN SHANGHAI (bought in China at jlc.com, yuan, 6.69 per dollar). No line comes from a cart''')
for n,a,b,k,t in G: print(f'   ¥{a:5.0f} to {b:4.0f}  {k:4s} {n}{"  ("+t+")" if t else ""}')
print(f'   ¥{lo:5.0f} to {hi:4.0f}       together = ${lo/CNY:.0f} to {hi/CNY:.0f}, or ${lo/CNY/2:.0f} to {hi/CNY/2:.0f} per device. Target $50 per device: MISSED')
b_=[x for x in G[:5]]; print(f'   of this the boards with parts: ¥{sum(x[1] for x in b_):.0f} to {sum(x[2] for x in b_):.0f} = ${sum(x[1] for x in b_)/CNY:.0f} to {sum(x[2] for x in b_)/CNY:.0f}')
print(f'''   Not in this sum: programmer about ¥80 (A), contacts and pins with rhodium-ruthenium ¥400 to 1000 once (A; needed before wearing), a second round of boards.
   Boards from jlcpcb.com instead of jlc.com: ${sb+sh:.2f} (Q) in place of the first five lines. Then two devices cost ${sb+sh+(lo-sum(x[1] for x in b_))/CNY:.0f} to {sb+sh+(hi-sum(x[2] for x in b_))/CNY:.0f},
   ${(sb+sh+(lo-sum(x[1] for x in b_))/CNY)/2:.0f} to {(sb+sh+(hi-sum(x[2] for x in b_))/CNY)/2:.0f} each, before shipping and tax of JLCPCB. JLCPCB's notice of 16 July 2024 covers orders
   shipped inside mainland China, 8 % VAT then, check the rate. https://jlcpcb.com/news/update-vat-refund-policy-china''')
fee=sum(q[k] for q in(QB,QH) for k in('special parts, fee','set-up','stencil'))
print(f'''   Not in there: SWD programmer about $12 (A; the head needs no program), your work, a second round of boards, broken parts.

5  BEFORE ANYBODY WEARS IT
   Contacts and pins with rhodium-ruthenium: no price list found. One maker offers samples from 5 sets, another asks $88 for a sample set of an ordinary
   custom connector (P). Plan $60 to 150 once (A). This is not in the sums above and it is not optional.

6  WHERE THE MONEY GOES THAT WAS NOT IN THE FIRST STUDY ($50)
   the head with its own board ${sh/N:.2f} instead of a $3.50 cable and a $1.50 contact, two film sensors $0.44.
   Nothing of this can go without giving up a protection. Cheaper only with quantity: at 100 devices the fees fall from ${fee/N:.2f} to ${fee/100:.2f} per device: about ${(fb["parts"]+fh["parts"]+QB["placing"]+QH["placing"])/N+.55+1.2+r:.0f} (C).''')
