"""How long must an LED pulse be? Time-domain model of the photodiode amplifier (MCP6002: 1 MHz, 0.6 V/us) and of the LED current loop."""
import numpy as np
def tia(I,Rf=220e3,Cf=22e-12,Cin=150e-12,GBW=1e6,SR=.6e6,Vref=.3,T=200e-6,dt=5e-9):
    n=int(T/dt); vo=Vref; vm=Vref; out=np.empty(n); w=2*np.pi*GBW
    for k in range(n):
        d=np.clip(w*(Vref-vm),-SR,SR); vo=min(max(vo+d*dt,0.),3.25)
        # node: diode current I flows out of the node, feedback R||C from output
        dvo=d
        dvm=((vo-vm)/Rf+Cf*dvo-I)/(Cin+Cf); vm+=dvm*dt; out[k]=vo
    return np.arange(n)*dt,out
for I in (.5e-6,2e-6,5e-6,10e-6):
    for Cin in (90e-12,150e-12,260e-12):
        t,v=tia(I,Cin=Cin); f=v[-1]; e=np.abs(v-f)/(abs(f-.3)); s=t[np.nonzero(e>1e-3)[0][-1]]*1e6
        print(f'I {I*1e6:4.1f} uA  Cin {Cin*1e12:3.0f} pF  out {f:.3f} V  overshoot {(v.max()-f)/(f-.3)*100:4.1f} %  settled to 0.1 % after {s:5.1f} us')
def led(Iset,Rs=5.,GBW=1e6,SR=.6e6,k=.35,Vth=1.2,Cg=30e-12,Ro=200.,T=60e-6,dt=2e-9):
    vg=0.;vo=0.;w=2*np.pi*GBW;o=[]
    for n in range(int(T/dt)):
        # BSS138 square law with source resistor
        vs=0.
        a=k*Rs; u=max(vg-Vth,0); i=(1+2*a*u-np.sqrt(1+4*a*u))/(2*a*Rs) if u>0 else 0.
        vo+=np.clip(w*(Iset*Rs-i*Rs),-SR,SR)*dt; vo=min(max(vo,0),3.2); vg+=(vo-vg)/(Ro*Cg)*dt; o.append(i)
    o=np.array(o); f=o[-1]; s=np.nonzero(np.abs(o-f)>1e-3*f)[0][-1]*dt*1e6
    return f,o.max(),s
for i in (.007,.021,.048): print('LED set %.0f mA -> %.1f mA, peak %.1f, settled after %.1f us'%((i*1e3,)+(led(i)[0]*1e3,led(i)[1]*1e3,led(i)[2])))
