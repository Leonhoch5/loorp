"""puts the unchanged band and the unchanged charging head on one board. usage (KiCad's python): panel.py saw|snap out.kicad_pcb
Band: stays exactly where it is. Head: turned by 180 degrees, its quiet edge against the antenna end of the band,
every part name + 100 (U1 -> U101), every net name with H_ in front. Nothing is routed or filled again: the copper is copied.
saw : one closed outline, solid neck 10.6 x 3 mm, two printed lines. Cut with a fine saw, file to the lines.
snap: gap 2 mm, two tabs, each with 5 holes of 0.6 mm at both ends."""
import sys,os,re,math
import pcbnew as pn
KIND,OUT=sys.argv[1:3]; W=os.path.dirname(os.path.abspath(__file__))+'/../../wired-band/'
GAP={'saw':3.0,'snap':2.0}[KIND]; TOP=102.5; N0,N1=104.5,115.1      # upper edge of the head and the neck, in band coordinates (band: x 100 to 142, y 100 to 122)
mm=pn.FromMM; V=lambda x,y: pn.VECTOR2I(mm(x),mm(y))
b=pn.LoadBoard(W+'board/loorp_wired_band.kicad_pcb'); h=pn.LoadBoard(W+'head/loorp_charging_head.kicad_pcb')
assert b.GetDesignSettings().GetBoardThickness()==h.GetDesignSettings().GetBoardThickness()==mm(1.0) and b.GetCopperLayerCount()==4
def net(name):
    n='H_'+name
    if not b.FindNet(n): b.Add(pn.NETINFO_ITEM(b,n))
    return b.FindNet(n)
SHIFT=V(100-GAP,TOP+21)-V(100,100)                                    # the head's corner 100/100 goes to 100-GAP / TOP+21
def take(i):
    try: c=i.Duplicate(False)                                         # the call differs between item kinds in KiCad 10
    except TypeError: c=i.Duplicate()
    c=c.Cast() if hasattr(c,'Cast') else c; c.Rotate(V(100,100),pn.EDA_ANGLE(180,pn.DEGREES_T)); c.Move(SHIFT); return c
n=dict(parts=0,tracks=0,zones=0,drawings=0); used={f.GetReference() for f in b.GetFootprints()}
for f in list(h.GetFootprints()):
    c=take(f); m=re.fullmatch(r'([A-Z]+)(\d+)',f.GetReference()); assert m,f.GetReference(); r=f'{m[1]}{int(m[2])+100}'; assert r not in used,r; c.SetReference(r)
    for p,q in zip(f.Pads(),c.Pads()):
        assert p.GetNumber()==q.GetNumber()
        if p.GetNetname(): q.SetNet(net(p.GetNetname()))
    b.Add(c); n['parts']+=1
for t in list(h.GetTracks()): c=take(t); c.SetNet(net(t.GetNetname())); b.Add(c); n['tracks']+=1
for z in list(h.Zones()): c=take(z); c.SetNet(net(z.GetNetname())); c.SetZoneName('H_'+z.GetZoneName()); b.Add(c); n['zones']+=1
for d in list(h.GetDrawings()):
    if d.GetLayer()!=pn.Edge_Cuts: b.Add(take(d)); n['drawings']+=1
for d in list(b.GetDrawings()):
    if d.GetLayer()==pn.Edge_Cuts: b.Delete(d)
# ---- outline: places and corner radii as on the single boards, joined by the neck
def seg(x0,y0,x1,y1,l=pn.Edge_Cuts,w=.05):
    if math.hypot(x1-x0,y1-y0)<1e-6: return
    s=pn.PCB_SHAPE(b,pn.SHAPE_T_SEGMENT); s.SetStart(V(x0,y0)); s.SetEnd(V(x1,y1)); s.SetLayer(l); s.SetWidth(mm(w)); b.Add(s)
def arc(x0,y0,cx,cy,x1,y1):
    r=math.hypot(x0-cx,y0-cy); mx,my=(x0+x1)/2-cx,(y0+y1)/2-cy; k=r/math.hypot(mx,my); s=pn.PCB_SHAPE(b,pn.SHAPE_T_ARC); s.SetArcGeometry(V(x0,y0),V(cx+mx*k,cy+my*k),V(x1,y1)); s.SetLayer(pn.Edge_Cuts); s.SetWidth(mm(.05)); b.Add(s)
XR=100-GAP; XL=XR-26; YT=TOP; YB=TOP+21; R=3.5; Q=1.5; r=.5
seg(100,N0-r,100,100+R); arc(100,100+R,100+R,100+R,100+R,100); seg(100+R,100,142-R,100); arc(142-R,100,142-R,100+R,142,100+R); seg(142,100+R,142,122-R); arc(142,122-R,142-R,122-R,142-R,122); seg(142-R,122,100+R,122); arc(100+R,122,100+R,122-R,100,122-R); seg(100,122-R,100,N1+r)
arc(100,N1+r,100-r,N1+r,100-r,N1); seg(100-r,N1,XR+r,N1); arc(XR+r,N1,XR+r,N1+r,XR,N1+r)
seg(XR,N1+r,XR,YB-Q); arc(XR,YB-Q,XR-Q,YB-Q,XR-Q,YB); seg(XR-Q,YB,XL+Q,YB); arc(XL+Q,YB,XL+Q,YB-Q,XL,YB-Q); seg(XL,YB-Q,XL,YT+Q); arc(XL,YT+Q,XL+Q,YT+Q,XL+Q,YT); seg(XL+Q,YT,XR-Q,YT); arc(XR-Q,YT,XR-Q,YT+Q,XR,YT+Q)
seg(XR,YT+Q,XR,N0-r); arc(XR,N0-r,XR+r,N0-r,XR+r,N0); seg(XR+r,N0,100-r,N0); arc(100-r,N0,100-r,N0-r,100,N0-r)
def text(t,x,y,l,size,ang):
    c=pn.PCB_TEXT(b); c.SetText(t); c.SetPosition(V(x,y)); c.SetLayer(l); c.SetTextSize(V(size,size)); c.SetTextThickness(mm(.15)); c.SetTextAngle(pn.EDA_ANGLE(ang,pn.DEGREES_T)); c.SetMirrored(l==pn.B_SilkS); b.Add(c)
if KIND=='saw':
    for l in(pn.F_SilkS,pn.B_SilkS):
        for x in(100-.1,XR+.1): seg(x,N0+.3,x,N1-.3,l,.15)                 # the final edge of each board is the outer side of its line
        text('SAW HERE',100-GAP/2,(N0+N1)/2,l,1.0,90)
else:
    f=pn.FOOTPRINT(b); f.SetReference('MB1'); f.SetPosition(V(100-GAP/2,(N0+N1)/2)); f.SetAttributes(pn.FP_EXCLUDE_FROM_BOM|pn.FP_EXCLUDE_FROM_POS_FILES|pn.FP_BOARD_ONLY); f.Reference().SetVisible(False); f.Value().SetVisible(False); b.Add(f); D=.6; P=.98; e=(N1-N0-2*(4*P+D)-1.0)/2
    ys=[N0+e+D/2+i*P for i in range(5)]+[N1-e-D/2-i*P for i in range(5)]
    for x in(100-D/2,XR+D/2):                                               # holes touch the final edge from outside
        for y in ys:
            p=pn.PAD(f); p.SetAttribute(pn.PAD_ATTRIB_NPTH); p.SetShape(pn.PAD_SHAPE_CIRCLE); p.SetSize(V(D,D)); p.SetDrillSize(V(D,D)); p.SetLayerSet(p.UnplatedHoleMask()); p.SetPosition(V(x,y)); f.Add(p)
    print('   holes:',len(ys)*2,'web between holes',round(P-D,2),'mm, middle web',round(min(abs(a-c) for a in ys[:5] for c in ys[5:])-D,2),'mm, at the tab ends',round(e,2),'mm')
b.BuildListOfNets(); b.BuildConnectivity(); pn.SaveBoard(OUT,b)
print(KIND,'head copied:',n,'| parts now',len(b.GetFootprints()),'nets',b.GetNetCount(),'| neck at the head: y',round(121-(N1-TOP)-100,1),'to',round(121-(N0-TOP)-100,1))
