"""runs the project's own router (hardware/src/nroute.py, unchanged) with the widths of the new supply nets"""
import os, sys
F=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../hardware/src/nroute.py'); s=open(F).read(); a="WIDE={'VBAT':.35,"; assert a in s
s=s.replace(a,"WIDE={'VIN':.4,'VF':.4,'VP':.35,'VSYS':.35,'VCHG':.4,'BAT':.35,'VBAT':.35,").replace("FONLY={'PDK','VREF'}","FONLY={'PDK','VREF','TS'}")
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
exec(compile(s,F,'exec'))
