"""runs the project's own router (hardware/src/nroute.py, unchanged) with the widths of the new supply nets"""
import os, sys
F=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../hardware/src/nroute.py'); s=open(F).read(); a="WIDE={'VBAT':.35,"; assert a in s
s=s.replace(a,"WIDE={'VIN':.4,'VF':.4,'VP':.35,'VSYS':.35,'VCHG':.4,'BAT':.6,'CELL_N':.6,'VBAT':.35,").replace("FONLY={'PDK','VREF'}","FONLY={'PDK','VREF','TS'}")
s=s.replace("pf=min(pf*1.35,40.)","pf=min(pf*1.08,40.) if rnd%60<50 else 3.")   # slower squeeze, and it lets go now and then
s=s.replace("else: print('NOT solved, left:'","""else:
    import pickle; CF=[]
    for n in order:
        apply(n,-1)
        for l in range(NL):
            if n.T[l]: q=np.fromiter(n.T[l],np.int64); CF+=[(n.name,l,int(z%NX),int(z//NX)) for z in q[occT[l].ravel()[q]>0]]
        if n.V: q=np.fromiter(n.V,np.int64); CF+=[(n.name,3,int(z%NX),int(z//NX)) for z in q[occV.ravel()[q]>0]]
        apply(n,1)
    pickle.dump((CF,[(n.name,n.T,n.V) for n in order],allowT),open(OUT+'.fail','wb')); print('NOT solved, left:'""")
s=s.replace('route(n,1e4)','route(n,300.)')      # with 1e4 one net of the 40 mm board sent the search back into a circle
# end game: when the slow squeeze does not finish, keep a legal state and only throw out who is in the way of the net being placed
a="    if not todo: print('SOLVED in round',rnd,round(time.time()-t0),'s'); break\n"; assert a in s
s=s.replace(a,a+"    if len(todo)<best0[0]: best0=(len(todo),[(n.paths,n.T,n.V) for n in order])\n")
s=s.replace("bestc=None","""bestc=None; best0=(999,None)
def endgame(limit=float(os.environ.get('END','900'))):
    global pf
    for n in order: apply(n,-1)
    assert not occT.any() and not occV.any()
    for n,(p,t,v) in zip(order,best0[1]): n.paths,n.T,n.V=p,t,v; apply(n,1)
    out=[]; tries={}
    for n in sorted(order,key=lambda n:-len(n.paths)):
        apply(n,-1)
        if conflicts(n): out.append(n)
        else: apply(n,1)
    histT[:]*=.2; histV[:]*=.2; t1=time.time(); it=0; low=len(out); snap=([(m.paths,m.T,m.V) for m in order],list(out)); print('end game starts with',low,flush=True)
    while out and time.time()-t1<limit:
        it+=1; n=out.pop(0 if random.random()<.8 else random.randrange(len(out))); tries[id(n)]=tries.get(id(n),0)+1
        if not route(n,200.): print('dead end',n.name); return False      # first a way that disturbs nobody
        if conflicts(n): route(n,random.choice([1.5,3.,6.,12.]))
        for l in range(NL):
            if n.T[l]: q=np.fromiter(n.T[l],np.int64); h=histT[l].ravel(); h[q[occT[l].ravel()[q]>0]]+=.5
        if n.V: q=np.fromiter(n.V,np.int64); h=histV.ravel(); h[q[occV.ravel()[q]>0]]+=1.
        apply(n,1)
        for m in order:
            if m is n or m in out: continue
            apply(m,-1)
            if conflicts(m): out.append(m)
            else: apply(m,1)
        if len(out)<=low: low=len(out); snap=([(m.paths,m.T,m.V) for m in order],list(out))
        elif len(out)>low+6:                      # lost its way: back to the best state, forget the map of trouble
            for m in order:
                if m not in out: apply(m,-1)
            for m,(p,t,v) in zip(order,snap[0]): m.paths,m.T,m.V=p,t,v
            out=list(snap[1]); random.shuffle(out); histT[:]*=random.choice([0,.3]); histV[:]*=random.choice([0,.3])
            for m in order:
                if m not in out: apply(m,1)
        if it%200==0: print('end game',it,'open',len(out),'lowest',low,[m.name for m in out][:8],round(time.time()-t1),'s',flush=True)
    return not out""")
s=s.replace("""else:
    import pickle; CF=[]""","""else: todo=[1]
if todo and endgame(): todo=[]; print('SOLVED in the end game',round(time.time()-t0),'s')
if todo:
    import pickle; CF=[]""").replace("print('NOT solved, left:',[n.name for n in todo]); sys.exit()","print('NOT solved'); sys.exit()")
# WARM=old_routes.json: nets that still fit keep their old way, only the rest is searched again
a="""for n in order:
    if not route(n,pf): bad.append(n.name)
    apply(n,1)"""; assert a in s
s=s.replace(a,"""import os
OLD=json.load(open(os.environ['WARM'])) if os.environ.get('WARM') else None; kept=0
def cells(t):
    x0,y0,x1,y1=[int(round(v/G)) for v in t[1:5]]; m=max(abs(x1-x0),abs(y1-y0)); return [t[5]*A+(y0+round((y1-y0)*i/max(m,1)))*NX+x0+round((x1-x0)*i/max(m,1)) for i in range(m+1)]
def warm(n):
    tr=[cells(t) for t in OLD['tracks'] if t[0]==n.name]; vi=[int(round(y/G))*NX+int(round(x/G)) for m,x,y in OLD['vias'] if m==n.name]; goal=[set(map(int,g[0])) for g in n.gs]
    seen=set(goal[0]); use=[]; uv=set(); ch=True          # grow from the first pin over touching tracks and vias
    while ch:
        ch=False
        for i,p in enumerate(tr):
            if i not in use and (any(q in seen for q in p)): use.append(i); seen.update(p); ch=True
        for v in vi:
            if v not in uv and any(l*A+v in seen for l in range(NL)): uv.add(v); seen.update(l*A+v for l in range(NL)); ch=True
        for g in goal:
            if not g<=seen and g&seen: seen|=g; ch=True
    if not all(g&seen for g in goal) or n.gnd and not uv: return False
    at,av=allowT.reshape(NL,-1),allowV.ravel()
    if any(at[q//A,q%A] not in(0,n.k) for i in use for q in tr[i]) or any(av[v] not in(0,n.k) for v in uv): return False
    n.paths=[tr[i] for i in use if len(tr[i])>1]; T,_=tracks_of(n.paths); n.T=T; n.V=set(uv); return True
late=[]
for n in order:
    if OLD and warm(n): kept+=1; apply(n,1)
    else: late.append(n)
for n in late:                    # the new ones look for free ways first
    if not route(n,12. if OLD else pf): bad.append(n.name)
    apply(n,1)
print('kept from the old board:',kept,'of',len(order),'| searched again:',[n.name for n in order if not OLD or not n.paths][:3])""")
exec(compile(s,F,'exec'))
