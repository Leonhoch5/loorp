import minute as mi,learn,numpy as np
from sklearn.ensemble import RandomForestClassifier
from learn import *
import sys
X,ok=learn.X,learn.ok; q=1/np.sqrt(np.bincount(y[ok],minlength=6)[y[ok]]); m=RandomForestClassifier(12,max_depth=6,min_samples_leaf=8,max_features=.6,random_state=1).fit(X[ok],y[ok],sample_weight=q)
nodes=[];roots=[];leaves=[]
def walk(t,i):
    at=len(nodes); nodes.append(None)
    if t.children_left[i]<0:
        v=t.value[i][0]; v=v/v.sum(); leaves.append([int(round(255*a)) for a in v]); nodes[at]=(-1,0.,len(leaves)-1); return
    walk(t,t.children_left[i]); no=len(nodes); walk(t,t.children_right[i]); nodes[at]=(int(t.feature[i]),float(t.threshold[i]),no)
for e in m.estimators_: roots.append(len(nodes)); walk(e.tree_,0)
o=['/* Made by tests/move/export.py. Do not edit. 12 small decision trees */','#pragma once','#include <stdint.h>','#define MOVE_TREES 12','static const uint16_t move_root[]={'+','.join(map(str,roots))+'};','/* f: feature, -1 = leaf. Next node when the value is <= at, else `no`. In a leaf `no` is the line in move_leaf */','static const struct {float at; int16_t f; uint16_t no;} move_node[]={']
o+=[','.join(f'{{{repr(float(np.float32(a)))}f,{f},{n}}}' if f>=0 else f'{{0,-1,{n}}}' for f,a,n in nodes[i:i+8])+',' for i in range(0,len(nodes),8)]+['};','static const uint8_t move_leaf[][6]={']+[','.join('{'+','.join(map(str,l))+'}' for l in leaves[i:i+8])+',' for i in range(0,len(leaves),8)]+['};']
open(sys.argv[1],'w').write('\n'.join(o)+'\n'); print(len(nodes),'nodes',len(leaves),'leaves',len(nodes)*8+len(leaves)*6,'bytes')
import pickle; pickle.dump(m,open('work/final.pkl','wb'))
