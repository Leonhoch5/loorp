"""order files for the joined board. Uses the functions of order.py, so JLCPCB's part angles come from the same proven table.
usage (KiCad's python, K set by hardware/env.sh): order_joined.py. Writes only in ../out, never in ../order: that is what was ordered"""
import csv,os,re
HERE=os.path.dirname(os.path.abspath(__file__)); W=os.path.abspath(HERE+'/..'); G={'saw':3.0}
def merged(f):
    """both parts lists as one: head parts + 100, same part number = one line = one fee"""
    L={}; keys=None
    for n,add in(('band',0),('head',100)):
        for r in csv.DictReader(open(f'{W}/parts_{n}.csv')):
            keys=keys or list(r); r['Reference']=' '.join(re.sub(r'\d+$',lambda m:str(int(m[0])+add),x) for x in r['Reference'].split()); k=(r['LCSC'],r['Fitted by'])
            if k in L: L[k]['Reference']+=' '+r['Reference']; L[k]['Quantity']=str(int(L[k]['Quantity'])+int(r['Quantity'])); L[k]['Price $']=f"{float(L[k]['Price $'])+float(r['Price $']):.4f}"
            else: L[k]=r
    with open(f,'w',newline='') as o: w=csv.DictWriter(o,keys); w.writeheader(); w.writerows(L.values())
    fit=[r for r in L.values() if r['Fitted by']=='JLCPCB']; print('merged list:',sum(int(r['Quantity']) for r in fit),'parts,',len(fit),'kinds, with a fee (Extended):',sum(r['JLCPCB class'].startswith('Ext') for r in fit))
bom=os.path.abspath(HERE+'/../parts_joined.csv'); merged(bom)
for k,g in G.items():
    XO=100-g-26; s=open(W+'/src/order.py').read().split("if __name__")[0]
    def sub(a,b,n):
        global s
        assert s.count(a)==n,(a,s.count(a)); s=s.replace(a,b)
    # only the two pictures need the new left edge; the lists take KiCad's own places
    sub('.x/1e6-100)','.x/1e6-XO)',3); sub("X=lambda v:(v/1e6-100)*s;","X=lambda v:(v/1e6-100)*s; XX=lambda v:(v/1e6-XO)*s;",1)
    for a in('X(P.CPoint(i).x)','X(a.x)','X(c.x)','X(one.x)'): s=s.replace(a,'X'+a)
    sub("float(pos[x]['PosX'])-100","float(pos[x]['PosX'])-XO",1); sub("r!='J1'","r not in('J1','J101')",1); sub("r not in('J1','Y2')","r not in('J1','J101','Y2')",1)
    shp=lambda st: f'<g {st}><rect x="{{{100-XO}*s}}" y="0" width="{{42*s}}" height="{{22*s}}" rx="{{3.5*s}}"/><rect x="0" y="{{2.5*s}}" width="{{26*s}}" height="{{21*s}}" rx="{{1.5*s}}"/><rect x="{{26*s}}" y="{{4.5*s}}" width="{{{g}*s}}" height="{{10.6*s}}"/></g>'
    r=re.findall(r'<rect (?:x="2"|width="\{W\*s).*?/>',s); assert len(r)==2,r
    for a in r: s=s.replace(a,shp('fill="#e9f2ec" stroke="#456" stroke-width="1"'))
    ns={'__file__':W+'/src/order.py','__name__':'x','XO':XO}; exec(compile(s,'order.py','exec'),ns); ns['O']=os.path.abspath(HERE+'/../out'); ns['T']='/tmp/loorp/order_joined'; os.makedirs(ns['T'],exist_ok=True); os.makedirs('/tmp/loorp',exist_ok=True)
    c='F.Cu,In1.Cu,In2.Cu,B.Cu,F.Mask,B.Mask,F.Paste,F.Silkscreen,B.Silkscreen,Edge.Cuts'
    ns['go']('joined_'+k,os.path.abspath(f'{HERE}/../joined/loorp_joined_{k}.kicad_pcb'),bom,c,68+g,23.5,'Band right, charging head left (its part names are + 100). All parts on one side. U4 (memory chip, other side) is left out on purpose. 4 layers, 1.0 mm, green, lead-free HASL.')
