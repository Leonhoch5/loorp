"""dimensioned drawings of the contacts, the head and the pod, from the numbers in wired_case.py. python3 drawings.py  (needs /tmp/loorp/wired/iface.json from wired_case.py)"""
import json, os, math
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, FancyBboxPatch, Polygon
from matplotlib.backends.backend_pdf import PdfPages
HERE=os.path.dirname(os.path.abspath(__file__)); g=type('G',(),json.load(open('/tmp/loorp/wired/iface.json')))
PL,GO,MG,CE,BD,HD,IN='#d9dde3','#d9a400','#8a8f98','#bcd3e8','#5b8c5a','#e9dfd0','#1c1f24'; plt.rcParams.update({'font.size':8,'font.family':'DejaVu Sans','hatch.linewidth':.5})
def page(pdf,title,sub,scale):
    f=plt.figure(figsize=(11.69,8.27)); f.text(.04,.955,title,size=14,weight='bold',color=IN); f.text(.04,.93,sub,size=8.5,color='#444'); f.text(.96,.03,'loorp trial, 28 Dec 2026. Concept, not released for making. All mm. Free tolerance 0.15 (resin print).',size=7.5,ha='right',color='#444'); return f
def ax(f,r,xl,yl,t=''):
    a=f.add_axes(r); a.set_xlim(*xl); a.set_ylim(*yl); a.set_aspect('equal'); a.axis('off'); a.set_title(t,size=9.5,loc='left',weight='bold',color=IN); return a
def dim(a,p,q,off,txt=None,v=False,s=7.5):
    """dimension line between two points, shifted by off"""
    if v: x=p[0]+off if off>0 else p[0]+off; a.plot([p[0],x],[p[1]]*2,[q[0],x],[q[1]]*2,color='#777',lw=.5); a.annotate('',(x,p[1]),(x,q[1]),arrowprops=dict(arrowstyle='<->',lw=.7,color=IN,shrinkA=0,shrinkB=0,mutation_scale=7)); a.text(x,(p[1]+q[1])/2,txt or f'{abs(q[1]-p[1]):.2f}'.rstrip('0').rstrip('.'),rotation=90,ha='center',va='center',size=s,bbox=dict(fc='w',ec='none',pad=.6))
    else: y=p[1]+off; a.plot([p[0]]*2,[p[1],y],[q[0]]*2,[q[1],y],color='#777',lw=.5); a.annotate('',(p[0],y),(q[0],y),arrowprops=dict(arrowstyle='<->',lw=.7,color=IN,shrinkA=0,shrinkB=0,mutation_scale=7)); a.text((p[0]+q[0])/2,y,txt or f'{abs(q[0]-p[0]):.2f}'.rstrip('0').rstrip('.'),ha='center',va='center',size=s,bbox=dict(fc='w',ec='none',pad=.6))
def note(a,p,q,t,ha='left'): a.annotate(t,p,q,size=7.5,ha=ha,va='center',arrowprops=dict(arrowstyle='-',lw=.6,color='#555'),color=IN)
def R(x,y,w,h,c,**k):
    k.setdefault('zorder',3 if c in(GO,MG,'#f1cf5b','#f3e7b8') else 1); return Rectangle((x,y),w,h,fc=c,ec=IN,lw=.8,**k)
def rbox(a,x,y,w,h,r,c,**k): a.add_patch(FancyBboxPatch((x+r,y+r),w-2*r,h-2*r,boxstyle=f'round,pad={r}',fc=c,ec=IN,lw=.8,**k))
P2=g.pitch/2; bot=-g.boss_h/2
def band_section(a,dy=0,contacts=True):
    """cut through both contacts, seen from above: x along the pod, y outwards; 0 = face of the contact field"""
    wall=g.boss_t+1.3; L=13.2; a.add_patch(R(-L,-wall+dy,2*L,1.3,PL,hatch='////')); a.add_patch(R(-g.boss_l/2,-g.boss_t+dy,g.boss_l,g.boss_t,PL,hatch='////')); a.plot([-g.boss_l/2+.05,g.boss_l/2-.05],[-g.boss_t+dy]*2,color=PL,lw=1.6)
    a.add_patch(R(-g.pock_l/2,-g.pock_d+dy,g.pock_l,g.pock_d+.02,'w')); a.plot([-g.pock_l/2+.03,g.pock_l/2-.03],[.02+dy]*2,color='w',lw=2)
    for s in (-1,1):
        x=s*P2; a.add_patch(R(x-g.fl_d/2-.1,-wall+dy,g.fl_d+.2,wall-g.pock_d-g.floor,'#f3e7b8')); a.add_patch(R(x-g.fl_d/2,-g.pock_d-g.floor-g.fl_t+dy,g.fl_d,g.fl_t,GO)); a.add_patch(R(x-g.dome_d/2,-g.pock_d-g.floor+dy,g.dome_d,g.floor+g.dome_h,GO))
        m=s*g.mag; a.add_patch(R(m-g.mag_d/2,-wall+dy,g.mag_d,wall-g.skin-g.mag_h,'#f3e7b8')); a.add_patch(R(m-g.mag_d/2,-g.skin-g.mag_h+dy,g.mag_d,g.mag_h,MG)); a.text(m,-g.skin-g.mag_h/2+dy,'N out' if s<0 else 'S out',ha='center',va='center',size=7,color='w',weight='bold',zorder=5)
def head_section(a,y0,push=0.):
    fr=2.9; a.add_patch(R(-12.7,y0,25.4,fr,HD,hatch='\\\\\\\\')); a.add_patch(R(-g.nose_l/2,y0-g.nose_t,g.nose_l,g.nose_t,HD,hatch='\\\\\\\\')); a.plot([-g.nose_l/2+.05,g.nose_l/2-.05],[y0]*2,color=HD,lw=1.6)
    for s in (-1,1):
        x=s*P2; a.add_patch(R(x-g.well_d/2,y0-g.nose_t,g.well_d,g.nose_t+.3,'w')); a.add_patch(R(x-g.pin_d/2,y0+.35,g.pin_d,fr-.35+2.6,'#f1cf5b')); t=y0-g.nose_t+g.tip+push; a.add_patch(R(x-g.tip_d/2,t,g.tip_d,y0+.35-t,GO))
        m=s*g.mag; a.add_patch(R(m-g.mag_d/2,y0+g.skin,g.mag_d,g.mag_h,MG)); a.text(m,y0+g.skin+g.mag_h/2,'S out' if s<0 else 'N out',ha='center',va='center',size=7,color='w',weight='bold',zorder=5)
    a.add_patch(R(-11,y0+fr+.2,22,3.2,BD,alpha=.85)); a.text(8,y0+fr+1.8,'head board',ha='center',color='w',size=7.5)
out=PdfPages(HERE+'/contact_and_head_drawings.pdf')
# ---------------- 1 band side
f=page(out,'1  Charging contacts on the band','Raised field on the long side of the pod, where the rails of the old pack were. Contacts lie below the surface, magnets behind closed plastic.',10)
a=ax(f,[.05,.53,.9,.36],(-15,15),(-5.4,5.4),'Front view (from outside, skin side down; + is on the right)'); rbox(a,-13.2,-4.6,26.4,10.25,.9,'#eceff3'); rbox(a,-g.boss_l/2,bot,g.boss_l,g.boss_h,1.3,PL); rbox(a,-g.pock_l/2,-g.pock_h/2,g.pock_l,g.pock_h,1.55,'#aeb6c1')
for s in (-1,1):
    a.add_patch(R(s*P2-g.drain/2,bot,g.drain,g.boss_h/2-1.0,'#aeb6c1')); a.plot([s*P2-g.drain/2+.05,s*P2+g.drain/2-.05],[-1.0]*2,color='#aeb6c1',lw=2); a.add_patch(Circle((s*P2,0),g.dome_d/2,fc=GO,ec=IN,lw=.8)); a.text(s*P2,0,'+' if s>0 else '\u2212',ha='center',va='center',size=11,weight='bold',zorder=6); a.add_patch(Circle((s*g.mag,0),g.mag_d/2,fc='none',ec='#555',lw=.8,ls='--'))
dim(a,(-P2,1.2),(P2,1.2),2.6); dim(a,(-g.mag,2),(g.mag,2),2.7); dim(a,(-g.boss_l/2,-2.6),(g.boss_l/2,-2.6),-2.3); dim(a,(g.boss_l/2,bot),(g.boss_l/2,-bot),1.3,v=True); dim(a,(-g.pock_l/2,-1.6),(g.pock_l/2,-1.6),-2.35); dim(a,(-g.boss_l/2,-g.pock_h/2),(-g.boss_l/2,g.pock_h/2),-1.0,v=True)
note(a,(P2+.3,bot+.4),(11.3,-4.7),'two drains 1.6 wide, open to the skin side'); note(a,(-g.mag-1.2,1.5),(-14.8,4.6),'magnet 4 x 2 behind 0.35 closed plastic'); note(a,(P2+.9,.8),(11.2,4.6),'contact dome 2.4')
a=ax(f,[.05,.10,.6,.40],(-14,14),(-5.2,3.2),'Section through both contacts (from above)'); band_section(a); dim(a,(-g.pock_l/2,0),(-g.pock_l/2,-g.pock_d),-.7,v=True); dim(a,(g.boss_l/2,0),(g.boss_l/2,-g.boss_t),1.0,v=True); dim(a,(g.boss_l/2+2.5,-g.boss_t),(g.boss_l/2+2.5,-g.boss_t-1.3),.7,v=True)
a.plot([-3.6,-1],[-(g.pock_d-g.dome_h)]*2,color='#777',lw=.5); note(a,(-P2,-(g.pock_d-g.dome_h)),(-7.5,1.9),'top of the contact 0.3 below the surface',ha='center'); note(a,(P2,-2.45),(3.2,-4.2),'wire, then epoxy: this is the seal'); note(a,(-g.mag,-2.5),(-10.5,-4.2),'epoxy behind the magnet'); a.text(0,-4.9,'inside of the pod (gap to the cell: about 1 mm)',ha='center',size=7.5,color='#444')
f.text(.68,.46,'Contact part',size=9.5,weight='bold'); f.text(.68,.44,"""Turned copper alloy, dome \u2300 2.4, flange \u2300 3.2 x 0.4.

Plating, wanted:
  rhodium-ruthenium on top, at least 0.5 \u00b5m,
  palladium or gold below, no bare nickel edge.
  Ask the maker for the layers in writing.

NOT for wearing: usual gold on nickel.
  0.75 \u00b5m of gold is gone after 2.5 minutes
  at 5 V in salt water (Umicore's test).
  Good enough for the first dry bench tests.

Water path between + and \u2212 on the band: 2.0
at least, plus the walls of the nose when mated.

Magnets N52, 4 x 2, nickel plated, glued in
from inside. Poles as drawn: turned round,
the head is pushed away.""",size=8,va='top',linespacing=1.35); out.savefig(f); plt.close(f)
# ---------------- 2 head
f=page(out,'2  Charging head','A small block with a USB-C socket. Any USB-C cable fits. Its base reaches under the whole pod: it cannot be put on while the band is worn.',10); HL,HT=29.4,25.8
a=ax(f,[.04,.40,.56,.50],(-18,18),(-4.5,28.5),'Section from above'); rbox(a,-HL/2,0,HL,HT,2.5,'#f4efe6'); head_section(a,0); a.add_patch(R(-13,3.1,26,21,BD,alpha=.25)); a.add_patch(R(-4.5,HT-1.5-6.6,9,8.1,'#c9ccd1')); a.text(0,HT-5,'USB-C socket',ha='center',size=7.5)
dim(a,(-HL/2,HT),(HL/2,HT),1.5); dim(a,(HL/2,0),(HL/2,HT),1.6,v=True); dim(a,(-g.nose_l/2,-1.3),(g.nose_l/2,-1.3),-1.6); dim(a,(-HL/2,0),(-HL/2,-g.nose_t),-1.0,v=True); dim(a,(-P2,6),(P2,6),1.2); a.text(0,8.8,'board 26 x 21 x 1.0, parts up. Seen from above + is on the left',ha='center',size=7.5,color='#234')
a=ax(f,[.62,.60,.35,.28],(-16.5,16.5),(-1.5,11),'Front (side with the pins)'); rbox(a,-HL/2,0,HL,9.1,.9,'#f4efe6'); rbox(a,-g.nose_l/2,4.6-g.nose_h/2,g.nose_l,g.nose_h,1.4,HD)
for s in (-1,1): a.add_patch(Circle((s*P2,4.6),g.well_d/2,fc='w',ec=IN,lw=.8)); a.add_patch(Circle((s*P2,4.6),g.tip_d/2,fc=GO,ec=IN,lw=.8)); a.add_patch(Circle((s*g.mag,4.6),2,fc='none',ec='#555',ls='--',lw=.8)); a.text(s*P2,1.75,'\u2212' if s>0 else '+',ha='center',size=10,weight='bold')
dim(a,(HL/2,0),(HL/2,9.1),1.0,v=True); dim(a,(-HL/2,0),(-HL/2,4.6),-1.0,v=True); dim(a,(-P2-1.5,6.1),(-P2+1.5,6.1),1.8,'\u2300 3 well')
a=ax(f,[.60,.33,.37,.22],(-7.5,7.5),(-3.0,4.2),'Detail: why nothing metal reaches the pins'); head_section(a,0); a.set_xlim(-7.5,7.5); a.add_patch(R(-7,-g.nose_t-.75,14,.7,'#b5b9bf')); a.text(0,-g.nose_t-.42,'coin or key',ha='center',va='center',size=7); dim(a,(-P2+.6,-g.nose_t),(-P2+.6,-g.nose_t+g.tip),1.35,v=True,s=7)
f.text(.05,.36,'Pins and board',size=9.5,weight='bold'); f.text(.05,.34,"""Spring pin: \u2300 2.0 x 6.5, tip \u2300 1.2, travel at least 1.0, force 0.6 to 1 N. Example: BWCD-L6.5W2.0H2.0 (C2826552), gold.
The pins lie on the board and are soldered to J2 and J3. For sweat they need the same plating as the contacts.

What the head does (all in hardware, no program)
  Nothing there, or something wet: only 0.1 mA through 47 k\u2126. No 5 V. No light.
  A dry band answers with 2.4 k\u2126: 5 V on, green light. It asks again about 7 times a second, 1 ms each.
  Wet (6 k\u2126 or less), shorted, taken off, or the band reports a fault: 5 V off within 0.3 s.
  More than 0.08 to 0.16 A, or pins above 57 \u00b0C: off and locked, red light. Pull the cable to reset.

Two shells of printed resin or PETG, split at height 5.6, glued. The slot for the plug is not sealed:
the head is not waterproof. Keep it dry. The lower shell goes on under the whole pod, 6.1 mm thick.""",size=8,va='top',linespacing=1.4); out.savefig(f); plt.close(f)
# ---------------- 3 mated
play=g.play; push=(-g.pock_d+g.dome_h)-(play-g.nose_t+g.tip)
f=page(out,'3  Head on the band','Section through both contacts. The nose sits in the pocket, each contact dips into its own well.',10)
a=ax(f,[.05,.42,.9,.48],(-14,14),(-4.4,6.8)); band_section(a); head_section(a,play,push); note(a,(0,play-g.nose_t-.03),(0,-4.0),'0.1 play at the bottom of the pocket',ha='center'); note(a,(g.mag,.1),(12.6,-3.4),f'magnet to magnet {2*g.skin+play:.2f}',ha='center'); note(a,(-P2,-.3),(-11.8,-3.6),f'pin pushed back {push:.2f} of {g.stroke:.1f}',ha='center')
import numpy as np
def pull(gap,D=4e-3,hh=2e-3,Br=1.42,n=14):
    r=(np.arange(n)+.5)/n*D/2; p=[]
    for i,x in enumerate(r): m=6*(i+1); t=(np.arange(m)+.5*(i%2))*2*np.pi/m; p+=[(x*np.cos(q),x*np.sin(q),np.pi*((x+D/4/n)**2-(x-D/4/n)**2)/m) for q in t]
    p=np.array(p); q=Br*p[:,2]; F=0
    for z1,s1 in ((0,1),(-hh,-1)):
        for z2,s2 in ((gap*1e-3,-1),(gap*1e-3+hh,1)): z=z2-z1; Rr=((p[:,None,:2]-p[None,:,:2])**2).sum(2)+z*z; F+=s1*s2*(q[:,None]*q[None]*z/Rr**1.5).sum()/(16e-7*np.pi**2)
    return -F
G0=2*g.skin+play; rows=[(d,2*pull(G0+d)) for d in (0,.3,.6,1.0,2.0,4.0)]
f.text(.05,.37,'Holding force (calculated)',size=9.5,weight='bold'); f.text(.05,.35,'Gap added   both magnets\n'+'\n'.join(f'  {d:.1f} mm          {v:.1f} N' for d,v in rows)+f'\n\nTwo pins push back with 1.2 to 2 N.\nRest: {rows[0][1]-2:.1f} to {rows[0][1]-1.2:.1f} N = {(rows[0][1]-2)/9.81*1000:.0f} to {(rows[0][1]-1.2)/9.81*1000:.0f} g. The band weighs about 20 g.\nThe method gives 4.6 N for one magnet on steel, shops say 4 N.',size=8,va='top',linespacing=1.4)
f.text(.45,.37,'What tolerance does to the spring pins',size=9.5,weight='bold'); f.text(.45,.35,f"""Pin travel used: {push:.2f} mm.
Print and board can add or take 0.25 mm: {push-.25:.2f} to {push+.25:.2f} mm, out of 1.0 mm. Contact is kept.

Three protections against a wrong polarity
1. Magnets: the head is pushed away when turned round.
2. D2 in the band blocks: tested in simulation with \u22125 V.
3. Only 2 mA flow through R4.

Order when the head comes near: nose finds the pocket, contacts touch, the head measures
for 0.4 s, 5 V on, the band checks its sensors for 2 s, then charging starts.
Taken off: the contacts are at 0 V at once (R4), the latch in the band falls back to off.""",size=8,va='top',linespacing=1.4); out.savefig(f); plt.close(f)
# ---------------- 4 pod
f=page(out,'4  Pod with board, cell, motor, antenna and magnets','Seen from outside through the lid. Board 42 x 22 mm.',4)
a=ax(f,[.05,.30,.9,.60],(-28,28),(-15,16)); rbox(a,-26.95,-12.55,53.9,25.1,4.5,'#f2f4f7'); rbox(a,-22.55,-12.55,45.1,25.1,3.9,PL); a.add_patch(R(-g.boss_l/2+g.xc,12.55,g.boss_l,g.boss_t,PL)); rbox(a,-21,-11,42,22,3.5,'#cfe0ce'); X=lambda x:x-21; Y=lambda y:y-11
a.add_patch(R(X(.53),Y(4.08),6.04,15.59,'#f5c9a8')); a.text(X(3.5),Y(12),'antenna\nno metal',ha='center',va='center',size=7.5); a.add_patch(R(X(15.3),Y(.75),23,20.5,CE,alpha=.85)); a.add_patch(R(X(24),Y(8.7),9,4.6,'#f1cf5b',alpha=.8)); a.text(X(28.5),Y(9.6),'film sensor 1',ha='center',va='center',size=7); a.add_patch(R(X(15.8),Y(15.0),7,4.6,'#f1cf5b',alpha=.8)); a.text(X(19.3),Y(17.3),'film sensor 2',ha='center',va='center',size=7); a.text(X(39.2),Y(8),'cell wires',rotation=90,ha='center',va='center',size=7); a.text(X(26.8),Y(5.5),'cell 402020 with protection board\nlargest size 23.0 x 20.5 x 4.3',ha='center',va='center',size=8.5)
a.add_patch(Circle((X(10.6),Y(13.5)),4,fc='#c9ccd1',ec=IN,lw=.8)); a.text(X(10.6),Y(13.5),'motor\n8 x 3',ha='center',va='center',size=7.5); a.add_patch(R(X(8.5),Y(.35),5.4,8.9,'#4a4f57')); a.text(X(11.2),Y(4.8),'memory\nchip',ha='center',va='center',size=7.5,color='w')
for i in range(2): a.add_patch(Circle((X(40.95),Y(18.0-2.8*i)),.75,fc=GO,ec=IN,lw=.5)); a.text(X(40.95),Y(18.0-2.8*i),'+-'[i],ha='center',va='center',size=8,weight='bold')
for i in range(2): a.add_patch(Circle((X(8.0+1.9*i),Y(20.7)),.75,fc=GO,ec=IN,lw=.5))
for i in range(5): a.add_patch(Circle((X((8.3,10.05,11.6,12.9,14.2)[i]),Y((18.7,18.7,18.8,18.8,18.8)[i])),(.75,.75,.5,.5,.5)[i],fc=GO,ec=IN,lw=.5))
for s in (-1,1): a.add_patch(R(g.xc+s*g.mag-2,12.55+g.boss_t-.35-2,4,2,MG)); a.add_patch(R(g.xc+s*P2-1.2,12.55+g.boss_t-1.9,2.4,1.6,GO))
yb=12.55+g.boss_t; dim(a,(-26.95,-12.55),(26.95,-12.55),-2.0); dim(a,(-22.55,-12.55),(22.55,-12.55),-.9); dim(a,(26.95,-12.55),(26.95,yb),1.4,v=True); dim(a,(X(6.57),12.0),(g.xc-g.mag-2,12.0),2.9); note(a,(X(9),Y(20.7)),(-25.5,14.6),'wire pads: contacts, motor, sensors')
f.text(.05,.27,"""Height: skin plate 1.0, parts 1.9, board 0.8, gap 0.15 with tape, cell space 5.5, lid 0.9 = 10.25 mm. Today: 9.95 mm.
Cell space 5.5 mm: new cell 4.3 at most, film sensor 0.6, swelling 0.4, soft foam 0.2 when squeezed (0.8 to 1 mm loose). Never hard glue: the foam presses both sensors onto the cell.
23.0 mm is the limit in length, 20.5 in width: 3.7 mm more are free for the bend of the wires. Sellers state 21, 22 and 22.5 mm for a \u201c402020\u201d with protection board.
Protection board and wires of the cell point AWAY from the motor, to J3 and J4 at the end of the board. Two film sensors, each with its own tape.
Strap: nylon 20 wide, up to 1.5 thick. Each end goes up through its slot (2.1 x 20.8), over the bar in its recess (1.3 deep) and back onto itself.
Symbol on the lid: raised 0.3, 9.0 x 6.6, in the middle: 10.55 mm there. The lid keeps its 0.9 mm everywhere.""",size=8,va='top',linespacing=1.5); out.savefig(f); plt.close(f); out.close(); print('holding force',[(d,round(v,1)) for d,v in rows])
