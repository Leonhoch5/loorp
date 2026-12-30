import minute as mi,learn as le,numpy as np
from sklearn.ensemble import RandomForestClassifier
def rule(c):
    n=c.sum()
    if c[3]*10>=n*4: return 3
    if (c[2]+c[3])*2>=n and c[2]>=c[4]: return 2
    if c[4]*2>=n: return 4
    if c[5]*4>=n: return 5
    if c[0]*10>=n*6: return 0
    return 1
a,P=le.cv(lambda:RandomForestClassifier(12,max_depth=6,min_samples_leaf=8,max_features=.6,random_state=1),False); rng=np.random.default_rng(3)
rest={}
for i,(p,k,s,w) in enumerate(le.W):
    if k in('rest','standing') or k.startswith('daily drink'): rest.setdefault('r',[]).append(P[le.run==i])
rest=np.concatenate(rest['r'])
print('gym session: every set as recorded, then a pause of 60 to 120 s (standing, resting, drinking), each person unseen')
for p in sorted({w[0] for w in le.W if w[0][0]=='M'}):
    q=[]
    for i,(pp,k,s,w) in enumerate(le.W):
        if pp==p and k.startswith('lift'): q+=list(P[le.run==i]); j=rng.integers(0,len(rest)-30); q+=list(rest[j:j+rng.integers(12,25)])
    m=[rule(np.bincount(q[a:a+12],minlength=6)) for a in range(0,len(q)-11,12)]; print(p,'minutes',len(m),{le.C[c]:m.count(c) for c in range(6) if m.count(c)})
tot={}
for i,(pp,k,s,w) in enumerate(le.W):
    q=P[le.run==i]
    for a in range(0,len(q)-11,12): tot.setdefault(k,[]).append(le.C[rule(np.bincount(q[a:a+12],minlength=6))])
print('whole minutes, each person unseen, with the rule of the band'); 
for k,v in tot.items(): print(f'{k:22s}',{c:v.count(c) for c in le.C if v.count(c)})
