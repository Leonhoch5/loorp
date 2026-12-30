import session as se, learn as le, numpy as np, json
# minutes as an unseen person gives them (leave one person out), by activity
names={0:1,1:2,2:3,3:4,4:5,5:6}
pool={}
for i,(pp,k,s,w) in enumerate(le.W):
    q=se.P[le.run==i]
    for a in range(0,len(q)-11,12): pool.setdefault(k,{}).setdefault(pp,[]).append(names[int(se.rule(np.bincount(q[a:a+12],minlength=6)))])
gym={}
rng=np.random.default_rng(11)
for p in sorted({w[0] for w in le.W if w[0][0]=='M'}):
    for rep in range(8):
        q=[]
        for i,(pp,k,s,w) in enumerate(le.W):
            if pp==p and k.startswith('lift'): q+=list(se.P[le.run==i]); j=rng.integers(0,len(se.rest)-30); q+=list(se.rest[j:j+rng.integers(12,25)])
        gym.setdefault(p,[]).append([names[int(se.rule(np.bincount(q[a:a+12],minlength=6)))] for a in range(0,len(q)-11,12)])
json.dump({'pool':pool,'gym':gym},open('work/minutes.json','w')); print({k:{p:len(v) for p,v in d.items()} for k,d in pool.items()})
