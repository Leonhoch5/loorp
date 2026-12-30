import pickle,numpy as np,warnings; warnings.filterwarnings('ignore')
from sklearn.tree import DecisionTreeClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from feat import NAMES
R,W=pickle.load(open('feat.pkl','rb')); C=['still','other','walk','run','cycle','lift']
M={'lying':0,'sitting':0,'standing':0,'walking':2,'nordic':2,'stairs up':2,'stairs down':2,'running':3,'cycling':4,'rest':0,'daily walk':2,'daily climb_stairs':2,'daily descend_stairs':2,'daily eat_meat':0,'daily eat_soup':1,'daily use_telephone':0}
X=[];y=[];g=[];k=[];run=[]
for i,(p,n,s,w) in enumerate(W):
    c=5 if n.startswith('lift') else M.get(n,1)
    for r in w:
        X.append(r); g.append(p); k.append(n); run.append(i); l=c
        if n in('rest','standing','sitting','daily eat_meat','daily use_telephone') and r[0]>.12: l=1        # fidgeting is not stillness
        if c!=0 and r[0]<.03: l=0                                                                              # nothing moves: whatever the label says
        if n.startswith('lift') and (r[7]<.35 or r[0]<.06): l=-1                                                 # rack, unrack, pause: no repetition in it
        if n=='running' and r[1]<.45: l=-1                                                                      # standing at the end of the treadmill
        if n in('walking','nordic') and r[1]<.08: l=-1
        y.append(l)
X=np.array(X);y=np.array(y);g=np.array(g);k=np.array(k);run=np.array(run); ok=y>=0; print('windows',len(y),'left out',(~ok).sum(),{C[c]:int((y==c).sum()) for c in range(6)})
def cv(make,show=True):
    P=np.full(len(y),-1)
    for p in np.unique(g):
        te=g==p; tr=~te&ok; q=np.ones(tr.sum()); cnt=np.bincount(y[tr],minlength=6); q=1/np.sqrt(cnt[y[tr]]); m=make(); m.fit(X[tr],y[tr],**({'sample_weight':q} if not hasattr(m,'steps') else {m.steps[-1][0]+'__sample_weight':q})); P[te]=m.predict(X[te])
    A=np.zeros((6,6),int); np.add.at(A,(y[ok],P[ok]),1); rec=A.diagonal()/A.sum(1); pre=A.diagonal()/np.maximum(1,A.sum(0))
    if show:
        print('truth \\ found',*[f'{c:>6s}' for c in C],'  found again'); [print(f'{C[i]:13s}',*[f'{v:6d}' for v in A[i]],f'   {rec[i]*100:5.1f} %') for i in range(6)]; print('right when said ',*[f'{v*100:5.1f}%' for v in pre])
    return rec.mean(),P
if __name__=='__main__':
    for d,l in((3,20),(4,20),(5,20),(6,15),(7,10)): print('tree depth',d,'leaf',l,round(cv(lambda:DecisionTreeClassifier(max_depth=d,min_samples_leaf=l,random_state=0),False)[0],3))
    print('straight lines',round(cv(lambda:make_pipeline(StandardScaler(),LogisticRegression(max_iter=3000)),False)[0],3))
    cv(lambda:DecisionTreeClassifier(max_depth=5,min_samples_leaf=20,random_state=0))
