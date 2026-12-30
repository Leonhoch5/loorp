from learn import *
from sklearn.ensemble import RandomForestClassifier
X0=X.copy(); peri=np.maximum(X[:,3],X[:,5]); X=np.c_[X,peri,X[:,1]/np.maximum(X[:,0],1e-3)]; import learn; learn.X=X; NAMES2=NAMES+['peri','share']
def minutes(P,n=12):
    out=[]
    for i,(p,kk,s,w) in enumerate(W):
        q=P[run==i]; t=k[run==i][0] if (run==i).any() else kk
        for a in range(0,len(q)-n+1,n): out.append((p,kk,np.bincount(q[a:a+n],minlength=6)))
    return out
def rule(c): # 12 windows -> minute
    s=c.sum(); 
    if c[3]>=.4*s: return 3
    if c[2]+c[3]>=.5*s and c[2]>=c[4]: return 2
    if c[4]>=.5*s: return 4
    if c[5]>=.33*s: return 5
    if c[0]>=.6*s: return 0
    return 1
def report(name,make):
    a,P=learn.cv(make,False); m=minutes(P); K={}
    for p,kk,c in m: K.setdefault(kk,np.zeros(6,int))[rule(c)]+=1
    print(f'--- {name}: windows {a:.3f}. Whole minutes:'); print(f'{"":22s}',*[f'{c:>6s}' for c in C])
    for kk,v in K.items(): print(f'{kk:22s}',*[f'{x:6d}' for x in v])
    return P
if __name__=='__main__':
    P=report('tree 6',lambda:DecisionTreeClassifier(max_depth=6,min_samples_leaf=15,random_state=0))
    P=report('tree 8',lambda:DecisionTreeClassifier(max_depth=8,min_samples_leaf=12,random_state=0))
    P=report('forest 12 x 6',lambda:RandomForestClassifier(12,max_depth=6,min_samples_leaf=8,max_features=.6,random_state=1))
    P=report('forest 100 x 12 (upper limit)',lambda:RandomForestClassifier(100,max_depth=12,min_samples_leaf=4,random_state=1))
