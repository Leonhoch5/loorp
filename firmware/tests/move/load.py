import sys; sys.path.insert(0,'.')
from h5 import read
import numpy as np
D='data/Alii-Awada_Lightweight-HART-Transformer/datasetStandardized/PAMAP2/'; ACT=['lying','sitting','standing','walking','running','cycling','nordic','stairs up','stairs down']
Z=[read(D+f'UserData{i}.hkl')[:,:,:3].astype(float) for i in range(9)]; Y=[read(D+f'UserLabel{i}.hkl',kind='i') for i in range(9)]
if __name__=='__main__':
    for i in range(9): print(i,Z[i].shape,{ACT[k]:round((Y[i]==k).sum()*.64/60,1) for k in range(9) if (Y[i]==k).any()})
    z=Z[0]; print('overlap check: second half of window n equals first half of n+1 in',np.mean([np.allclose(z[k,64:],z[k+1,:64],atol=1e-4) for k in range(len(z)-1)]))
