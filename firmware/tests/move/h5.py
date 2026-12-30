import ctypes as C,numpy as np
L=C.CDLL('/usr/lib/x86_64-linux-gnu/libhdf5_serial.so.103.4.0'); H=C.c_int64
for f,a in(('H5Fopen',[C.c_char_p,C.c_uint,H]),('H5Dopen2',[H,C.c_char_p,H]),('H5Dget_space',[H]),('H5Sget_simple_extent_dims',[H,C.POINTER(C.c_uint64),C.POINTER(C.c_uint64)]),('H5Sget_simple_extent_ndims',[H]),('H5Dread',[H,H,H,H,H,C.c_void_p])): getattr(L,f).argtypes=a; getattr(L,f).restype=H if 'open' in f or f=='H5Dget_space' else C.c_int
L.H5open()
def read(p,name=b'/data',kind='f'):
    f=L.H5Fopen(p.encode(),0,0); assert f>=0,p; d=-1
    for n in(name,b'/data_0',b'/data/data_0',b'/data0/data_0'):
        d=L.H5Dopen2(f,n,0)
        if d>=0: break
    assert d>=0; s=L.H5Dget_space(d); n=L.H5Sget_simple_extent_ndims(s); D=(C.c_uint64*n)(); L.H5Sget_simple_extent_dims(s,D,None); a=np.zeros(list(D),np.float32 if kind=='f' else np.int32)
    t=C.c_int64.in_dll(L,'H5T_NATIVE_FLOAT_g' if kind=='f' else 'H5T_NATIVE_INT32_g').value; e=L.H5Dread(d,t,0,0,0,a.ctypes.data_as(C.c_void_p)); assert e>=0; return a
