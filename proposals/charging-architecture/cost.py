"""Parts lists and cost of the options. Needs the price list of 27 Dec 2026 (DB=path) and the parts of today's boards. Writes parts_*.csv and costs.json"""
import json, csv, sqlite3, os
H=os.path.dirname(os.path.abspath(__file__))+'/'; ROOT='/home/claude/loorp/'; d=sqlite3.connect('/tmp/t/db/p.db'); d.row_factory=sqlite3.Row
def q(l): return d.execute('select * from p where lcsc=?',(l,)).fetchone()
band={}; pack={}
for f,D in (('band',band),('pack',pack)):
    for p in json.load(open(f'{ROOT}hardware/{f}/production/cost.json'))['parts']:
        if p['by_hand']: continue
        for r in p['refs']: D[r]=(p['value'],p['lcsc'])
OLD={'C1','D1','D2','D3','D4','C3','D5','R1','R2','U2','R3','R4','C4'}
rest={r:v for r,v in band.items() if r not in OLD}
W=[x for x in json.load(open(H+'wired_parts.json')) if x['lcsc']]
wire=lambda opt:{x['ref']:(x['val'],x['lcsc']) for x in W if not (opt=='B' and x['ref'] in('J9','R31','R32')) and not(opt=='A' and x['ref'] in('Q6','R34','R33'))}
bq=[x for x in csv.DictReader(open(ROOT+'proposals/bq21040/parts.csv')) if x['LCSC']]
new=lambda b:{('N'+x['Reference'] if x['Reference'] in (band if b=='band' else pack) else x['Reference']):(x['Value'],x['LCSC']) for x in bq if x['Board']==b and x['New or as today']=='new'}
O={'A':dict(b={**rest,**wire('A')},p={}, other=[('Memory chip W25Q128, soldered by hand',2.57,'P'),('Cell 402020, 120 mAh, protection board',3.45,'P'),('Two thermistor beads (10k at U2, 100k at the processor)',.60,'A'),('Gasket for the USB-C socket',.13,'P'),('Motor',1.50,'A'),('Strap',5.0,'A'),('Filament, resin, glue, sealant',1.5,'A'),('USB-C cable',2.0,'A')]),
 'B':dict(b={**rest,**wire('B')},p={}, other=[('Memory chip W25Q128, soldered by hand',2.57,'P'),('Cell 402020, 120 mAh, protection board',3.45,'P'),('Two thermistor beads (10k at U2, 100k at the processor)',.60,'A'),('Magnetic contact for the band (one half of a pair)',1.50,'W'),('Magnetic charging cable, 2 contacts',3.50,'W'),('Motor',1.50,'A'),('Strap',5.0,'A'),('Filament, resin, glue, sealant',1.5,'A')]),
 'C today':dict(b=band,p=pack, other=[('Memory chip W25Q128, soldered by hand',2.57,'P'),('Cell 402020, 120 mAh, protection board',3.45,'P'),('Thermistor bead',.30,'A'),('Pack cell 502530, 350 mAh',5.0,'A'),('Coil wire and ferrite',3.0,'A'),('Motor',1.50,'A'),('Strap',5.0,'A'),('Filament, resin, glue',1.5,'A')]),
 'C safer':dict(b={**{r:v for r,v in band.items() if r not in('U2','R3','R4')},**new('band')},p={**pack,**new('pack')}, other=[('Memory chip W25Q128, soldered by hand',2.57,'P'),('Cell 402020, 120 mAh, protection board',3.45,'P'),('Four thermistor beads',1.2,'A'),('Pack cell 502530, 350 mAh',5.0,'A'),('Coil wire and ferrite',3.0,'A'),('Motor',1.50,'A'),('Strap',5.0,'A'),('Filament, resin, glue',1.5,'A')])}
def lines(D):
    L={}
    for r,(v,l) in D.items(): L.setdefault((v,l),[]).append(r)
    return L
out={}
for n,o in O.items():
    with open(H+f'parts_{n.replace(" ","_")}.csv','w',newline='') as f:
        w=csv.writer(f); w.writerow(['Group','Reference','Part','LCSC','MPN','Quantity','Price each $','Price $','JLCPCB class','Price from']); tot={'b':0,'p':0}; ext={'b':0,'p':0}; joints=0; cnt={'b':0,'p':0}
        for g,nm in (('b','band board'),('p','pack board')):
            for (v,l),refs in sorted(lines(o[g]).items(),key=lambda x:x[1][0]):
                r=q(l)
                if not r: print('no price',v,l,refs); continue
                tot[g]+=r['price']*len(refs); ext[g]+=r['basic']=='Extended'; cnt[g]+=len(refs); joints+=(r['joints'] or 0)*len(refs) if g=='b' else 0
                w.writerow([nm,' '.join(refs),v,l,r['mfr'],len(refs),r['price'],round(r['price']*len(refs),4),r['basic'],'price list 27 Dec 2026'])
        for t,pr,k in o['other']: w.writerow(['other','',t,'','',1,pr,pr,'',{'P':'price list or shop page','A':'assumption','W':'web offers, December 2026'}[k]])
    oth=sum(x[1] for x in o['other']); fix=lambda N:(8.18+1.53+3.07*ext['b'])/N+.0016*joints
    pcb2=(2+(2 if o['p'] else 0))/2; pcb100=.70+(.50 if o['p'] else 0)
    two=pcb2+fix(2)+tot['b']+tot['p']+oth; hun=pcb100+fix(100)+tot['b']+tot['p']+oth+(ext['p']*3.07+9.71)/100*(bool(o['p']))
    jl=2+(2 if o['p'] else 0)+8.18+1.53+3.07*ext['b']+.0016*joints*2+2*tot['b']
    out[n]=dict(band_parts=cnt['b'],pack_parts=cnt['p'],band_usd=round(tot['b'],2),pack_usd=round(tot['p'],2),other=round(oth,2),extended=ext['b'],jlc_order=round(jl,2),per_device_two=round(two,2),per_device_100=round(hun,2),boards=round(pcb2,2),assembly=round(fix(2),2)); print(n,out[n])
json.dump(out,open(H+'costs.json','w'),indent=1)
