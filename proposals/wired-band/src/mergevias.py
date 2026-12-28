"""two vias of one net that nearly touch become one. usage: mergevias.py routes.json"""
import json, sys, math
R=json.load(open(sys.argv[1])); n=0; out=[]
for net,x,y in R['vias']:
    q=next((v for v in out if v[0]==net and math.hypot(v[1]-x,v[2]-y)<.56),None)
    if q is None: out.append([net,x,y]); continue
    ls={t[5] for t in R['tracks'] if t[0]==net and min(math.hypot(t[1]-x,t[2]-y),math.hypot(t[3]-x,t[4]-y))<.03}
    for l in ls: R['tracks'].append([net,x,y,q[1],q[2],l,.15])
    n+=1
R['vias']=out; json.dump(R,open(sys.argv[1],'w')); print('double vias merged:',n)
