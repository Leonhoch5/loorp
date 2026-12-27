"""Small KiCad schematic writer: takes a python list of parts with pin->net maps and writes a .kicad_sch that KiCad opens and checks."""
import re, os, uuid, math
from sx import parse
LIB='/opt/lt/squashfs-root/share/kicad/symbols/'
OWN=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../lib/')
NS=uuid.UUID('6c6f6f72-7000-4000-8000-000000000001')
def U(*a): return str(uuid.uuid5(NS,'/'.join(map(str,a))))
def dump(t,ind=0):
    if not isinstance(t,list): return t
    s='('+' '.join(dump(x) if not isinstance(x,list) else '\n'+'\t'*(ind+1)+dump(x,ind+1) for x in t)
    return s+')'
_c={}
def sym(lib,n):
    if (lib,n) in _c: return _c[lib,n]
    L=OWN if lib=='loorp' else LIB
    t=parse(open(f'{L}{lib}.kicad_symdir/{n}.kicad_sym').read())
    s=[x for x in t if isinstance(x,list) and x[0]=='symbol' and x[1]==f'"{n}"'][0]
    ext=[x[1].strip('"') for x in s if isinstance(x,list) and x[0]=='extends']
    if ext:
        base=sym(lib,ext[0]); props={x[1]:x for x in s if isinstance(x,list) and x[0]=='property'}
        out=['symbol',f'"{n}"']
        for x in base[2:]:
            if x[0]=='property': out.append(props.pop(x[1],x))
            elif x[0]=='symbol': out.append(['symbol',x[1].replace(f'"{ext[0]}_',f'"{n}_')]+x[2:])
            else: out.append(x)
        s=out
    _c[lib,n]=s; return s
def pins(s):
    """number -> (unit,x,y,angle,type)"""
    r={}
    for u in s:
        if isinstance(u,list) and u[0]=='symbol':
            unit=int(u[1].strip('"').split('_')[-2])
            for q in u:
                if isinstance(q,list) and q[0]=='pin':
                    d={x[0]:x for x in q if isinstance(x,list)}
                    r.setdefault(d['number'][1].strip('"'),[]).append((unit,float(d['at'][1]),float(d['at'][2]),float(d['at'][3]),q[1]))
    return r
def bodybox(t):
    X=[];Y=[]
    for u in t:
        if isinstance(u,list) and u[0]=='symbol':
            for q in u:
                if isinstance(q,list) and q[0]=='rectangle':
                    for z in q:
                        if isinstance(z,list) and z[0] in('start','end'): X.append(float(z[1]));Y.append(float(z[2]))
    return (min(X),min(Y),max(X),max(Y)) if X else (0,0,0,0)
def snap(v): return round(round(v/2.54)*2.54,3)
class Sheet:
    def __init__(s,name,title,paper='A3',rev='1.0',notes=()):
        s.name=name;s.title=title;s.paper=paper;s.rev=rev;s.libs={};s.body={};s.items=[];s.root=U(name,'root');s.pw=0;s.done=set();s.comment=notes
    def uselib(s,lib,n):
        k=f'{lib}:{n}'
        if k not in s.libs:
            t=sym(lib,n); s.body[k]=bodybox(t); s.libs[k]=['symbol',f'"{k}"']+t[2:]
        return k
    def text(s,x,y,t,size=2.0,bold=False):
        t=t.replace('"',"'").replace('\n','\\n')
        s.items.append(f'(text "{t}" (exclude_from_sim no) (at {x} {y} 0) (effects (font (size {size} {size}){" (bold yes)" if bold else ""}) (justify left top)) (uuid "{U(s.name,"t",x,y,t)}"))')
    def box(s,x1,y1,x2,y2,t):
        s.items.append(f'(rectangle (start {x1} {y1}) (end {x2} {y2}) (stroke (width 0.2) (type dash) (color 120 120 120 1)) (fill (type none)) (uuid "{U(s.name,"b",x1,y1)}"))'); s.text(x1+1.5,y1+1.5,t,2.2,True)
    def wire(s,x1,y1,x2,y2):
        s.items.append(f'(wire (pts (xy {x1:g} {y1:g}) (xy {x2:g} {y2:g})) (stroke (width 0) (type default)) (uuid "{U(s.name,"w",x1,y1,x2,y2)}"))')
    def label(s,x,y,net,ang):
        just='left' if ang in(0,90) else 'right'
        s.items.append(f'(global_label "{net}" (shape passive) (at {x:g} {y:g} {ang}) (fields_autoplaced yes) (effects (font (size 1.1 1.1)) (justify {just})) (uuid "{U(s.name,"l",x,y,net)}") (property "Intersheetrefs" "${{INTERSHEET_REFS}}" (at {x:g} {y:g} 0) (effects (font (size 1.1 1.1)) (hide yes))))')
    def inst(s,k,ref,val,x,y,rot,unit,pinnums,fp='',props={},dnp=False,hideval=False,power=False,bom=True,dx=None):
        hid='(hide yes)'
        ta=90 if rot in(90,270) else 0
        def prop(n,v,px,py,h=False): return f'(property "{n}" "{v}" (at {px:g} {py:g} {ta}) (effects (font (size 1.1 1.1)) (justify {"right" if rot==90 else "left"}){" "+hid if h else ""}))'
        base=k.split(':')[1]; horiz=(base in('R','C','L') and rot in(90,270)) or (base in('LED','D','D_Schottky','D_Zener','Crystal') and rot in(0,180)); 
        if dx is not None: rx,ry=x+dx[0],y+dx[1]
        elif base=='Crystal_GND24': rx,ry=x-3,y-7.2
        elif horiz: rx,ry=x-3,y-3.2
        elif k in s.body and s.body[k][2]-s.body[k][0]>9 and not base.startswith('MCP'): rx,ry=x+s.body[k][0],y-s.body[k][1]+2
        elif base.startswith('MCP') : rx,ry=(x+3,y-1.5) if unit==3 else (x-1,y+5.6)
        elif base in('AO3400A','AO3401A','2N7002'): rx,ry=x+4.2,y-1.2
        elif base=='SW_Push': rx,ry=x-3,y-5.5
        elif base=='USB_C_Receptacle_PowerOnly_6P': rx,ry=x-9,y-14.5
        else: rx,ry=x+2.8,y-1.2
        vy=ry+(6.2 if horiz else 2.2)
        out=f'(symbol (lib_id "{k}") (at {x:g} {y:g} {rot}) (unit {unit}) (exclude_from_sim no) (in_bom {"yes" if bom and not dnp else "no"}) (on_board yes) (dnp {"yes" if dnp else "no"}) (uuid "{U(s.name,ref,unit)}") '
        out+=prop('Reference',ref,rx,ry,power)+prop('Value',val,rx,vy,hideval)+prop('Footprint',fp,x,y,True)+prop('Datasheet','',x,y,True)
        for a,b in props.items(): out+=prop(a,b,x,y,True)
        for p in pinnums: out+=f'(pin "{p}" (uuid "{U(s.name,ref,unit,p)}"))'
        out+=f'(instances (project "{s.name}" (path "/{s.root}" (reference "{ref}") (unit {unit})))))'
        s.items.append(out)
    def gnd(s,x,y):
        s.pw+=1; k=s.uselib('power','GND'); s.inst(k,f'#PWR{s.pw:03d}','GND',x,y,0,1,['1'],power=True,hideval=True)
    def flag(s,x,y,net):
        x,y=snap(x),snap(y)
        s.pw+=1; k=s.uselib('power','PWR_FLAG'); s.inst(k,f'#FLG{s.pw:03d}','PWR_FLAG',x,y,0,1,['1'],power=True,hideval=True); s.wire(x,y,x,y+2.54)
        if net=='GND': s.gnd(x,y+2.54)
        else: s.label(x,y+2.54,net,270)
    def part(s,p):
        lib,n=p['sym'].split(':'); k=s.uselib(lib,n); P=pins(sym(lib,n)); units=sorted({q[0] for v in P.values() for q in v}); real=[u for u in units if u>0] or [1]
        pos=p['sch']; pos=pos if isinstance(pos,list) else [pos]
        for un,(x,y,*r) in zip(real,pos):
            x,y=snap(x),snap(y)
            rot=r[0] if r else 0; nums=[a for a,v in P.items() if any(q[0] in(un,0) for q in v)]
            s.inst(k,p['ref'],p['val'],x,y,rot,un,nums,p['fp'],{'LCSC':p.get('lcsc',''),'MPN':p.get('mpn','')} ,p.get('dnp',False),bom=p.get('bom',True),dx=p.get('dx'))
            seen=set()
            for num in nums:
                for (uu,px,py,pa,ty) in P[num]:
                    c,sn=round(math.cos(math.radians(rot))),round(math.sin(math.radians(rot)))
                    X=round(x+px*c-py*sn,3);Y=round(y-(px*sn+py*c),3)
                    net=p['nets'].get(num); 
                    if (X,Y) in seen: continue
                    seen.add((X,Y))
                    if net is None:
                        s.items.append(f'(no_connect (at {X:g} {Y:g}) (uuid "{U(s.name,"nc",X,Y)}"))'); continue
                    out=(pa+180+rot)%360   # direction away from the body
                    ox,oy={0:(1,0),90:(0,-1),180:(-1,0),270:(0,1)}[int(out)]
                    L=2.54
                    ex,ey=X+ox*L,Y+oy*L
                    s.wire(X,Y,ex,ey)
                    if net=='GND' and oy==1: s.gnd(ex,ey)
                    else: s.label(ex,ey,net,{(1,0):0,(0,-1):90,(-1,0):180,(0,1):270}[ox,oy])
    def write(s,path):
        c=''.join(f'(comment {i+1} "{t}")' for i,t in enumerate(s.comment))
        o=f'(kicad_sch (version 20250114) (generator "loorp_schgen") (generator_version "9.0") (uuid "{s.root}") (paper "{s.paper}") (title_block (title "{s.title}") (date "2026-12-27") (rev "{s.rev}") (company "loorp, open wrist band") {c})\n(lib_symbols\n'
        o+='\n'.join(dump(v,1) for v in s.libs.values())+')\n'+'\n'.join(s.items)+f'\n(sheet_instances (path "/" (page "1"))) (embedded_fonts no))\n'
        open(path,'w').write(o)
