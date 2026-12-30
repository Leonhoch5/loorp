import ctypes as C,numpy as np,pickle
L=C.CDLL('./work/move.so')
class M(C.Structure): _fields_=[('a',C.c_int16*3*125),('slow',C.c_float*3*50),('last',C.c_float*3),('n',C.c_int),('slows',C.c_int),('have',C.c_bool),('votes',C.c_uint8*6),('dyn',C.c_float)]
class S(C.Structure): _fields_=[('g',C.c_float),('avg',C.c_float),('t',C.c_uint32),('last',C.c_uint32),('high',C.c_bool),('steps',C.c_uint32),('activity',C.c_float)]
L.move_push.argtypes=[C.POINTER(M),C.c_float,C.c_float,C.c_float,C.POINTER(C.c_int)]; L.move_push.restype=C.c_bool; L.move_minute.argtypes=[C.POINTER(M),C.c_uint32,C.c_bool]; L.move_minute.restype=C.c_uint16; L.lp0_motion_push.argtypes=[C.POINTER(S),C.c_float,C.c_float,C.c_float]
def run(a):
    """what the band would do: guesses every 5 s, minutes, steps"""
    m,s,k=M(),S(),C.c_int(); g=[]; mi=[]; s0=0
    for i,v in enumerate(a):
        v=[float(x) for x in v]; L.lp0_motion_push(C.byref(s),*v)
        if L.move_push(C.byref(m),*v,C.byref(k)): g.append(k.value)
        if (i+1)%1500==0: mi.append(L.move_minute(C.byref(m),s.steps-s0,True)); s0=s.steps
    return g,mi
if __name__=='__main__':
    import minute,learn as le; F=pickle.load(open('work/final.pkl','rb')); same=n=0; st={}
    for i,(p,kk,ss,a) in enumerate(le.R):
        g_,mi=run(a); k_=le.run==i; P=F.predict(le.X[k_]) if k_.any() else np.array([]); n+=len(P); same+=int((np.array(g_[:len(P)])==P).sum())
        for x in mi: st.setdefault(kk,[]).append((x&511,x>>9&7,x>>12))
    print('C against Python, same guess in',same,'of',n)
    for q,v in st.items(): v=np.array(v); print(f'{q:22s} minutes {len(v):3d} steps a minute {np.percentile(v[:,0],[10,50,90]).astype(int)} strength {np.median(v[:,2]):.0f} kinds {np.bincount(v[:,1],minlength=7)}')
