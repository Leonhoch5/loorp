import sys
from render import *
I='../docs/images/'; S=shell().val(); P=plate().val(); K=pack_base().val(); L=pack_lid().val(); ST=strap_loop()
win=[(20.25,11,3.9,4.9),(28.75,11,3.9,4.9),(24.5,10.75,2.2,8.5)]
glass=lambda dz=0:[actor(cq.Workplane('XY',origin=(px(x),py(y),.05+dz)).rect(a,b).extrude(.9).edges('|Z').fillet(.5).val(),GLASS,.08) for x,y,a,b in win]
led=lambda dz=0:[actor(box(px(12.5),px(18.3),-OH/2-.02,-OH/2+.4,1.8+0,2.9).val(),(.2,.95,.45),.2)]
pod=[actor(S,BLACK,.5),actor(P,(.12,.12,.13),.45)]
shot(pod+glass()+led()+[actor(ST,KNIT,.95)],(-62,-105,62),(0,0,-13),(0,0,1),31,I+'band.png')
usb=[actor(cq.Workplane('YZ',origin=(-KO[0]/2+.2,0,Z_KP+1.62)).rect(8.9,3.2).extrude(5).edges('|X').fillet(1.4).cut(cq.Workplane('YZ',origin=(-KO[0]/2+.1,0,Z_KP+1.62)).rect(8.2,2.5).extrude(4).edges('|X').fillet(1.1)).val(),(.8,.8,.82),.25,.9)]
lts=lambda:[actor(cq.Workplane('XY',origin=(kx(4.2),ky(y),Z_KTOP+.9)).circle(.62).extrude(.33).val(),(.3,1,.5) if i<3 else (.35,.38,.36),.2) for i,y in enumerate((19.6,21.4,23.2,25.0))]
packed=[actor(K,(.2,.205,.22),.5),actor(L,(.2,.205,.22),.5)]+usb+lts()
for a in packed: a.SetPosition(-21,0,0)
shot(pod+glass()+led()+[actor(ST,KNIT,.95)]+packed,(-80,-105,82),(-6,0,-9),(0,0,1),33,I+'band_with_pack.png')
shot(pod+glass()+[actor(ST,KNIT,.95,0,.0)] if False else pod+glass(),(-32,-52,-72),(0,0,3),(0,1,0) if False else (0,-1,-.2),32,I+'skin_side.png')
# exploded
z=0; ex=[]
def add(shape,col,dz,r=.5,m=0): ex.append(actor(shape,col,r,m,1,(0,0,dz)))
add(P,(.15,.15,.165),-24); ex+= [a for a in glass()]; [a.SetPosition(0,0,-30) for a in ex[1:]]
ex+=board('/tmp/loorp/band.glb',True,PW,PH,Z_BOARD+T_BOARD,(0,0,-9))
add(cq.Workplane(obj=box(px(14.9),px(35.2),-10.1,10.1,Z_CELL,Z_CELL+4).val()).edges().fillet(.6).val(),(.78,.79,.82),0,.35,.6); add(cq.Workplane('XY',origin=(px(10.6),0,Z_CELL)).circle(4.05).extrude(3).val(),(.75,.75,.77),0,.3,.9)
add(rr(29.4,19.4,3.5,Z_FER,Z_FER+T_FER).translate((COILX,0,0)).val(),(.22,.22,.24),7)
for i in range(13):
    w,h=29-.47*i,19-.47*i; add(rr(w,h,max(4-.235*i,.7),Z_FER+.4,Z_FER+.85).cut(rr(w-.34,h-.34,max(3.83-.235*i,.55),Z_FER,Z_FER+2)).translate((COILX,0,0)).val(),(.85,.47,.25),11,.3,.9)
add(S,BLACK,20)
add(rr(41,19.6,2,Z_TOP,Z_TOP+1.1).val(),KNIT,29,.95)
shot(ex,(-78,-118,46),(0,0,4),(0,0,1),34,I+'exploded.png',(1300,1500))
# the pack open
op=[actor(K,(.2,.205,.22),.5)]+board('/tmp/loorp/pack.glb',False,KW,KH,Z_KB)+[actor(cq.Workplane(obj=box(kx(9.5),kx(40),-12.6,12.6,Z_KP+1.95,Z_KP+6.9).val()).edges().fillet(.7).val(),(.78,.79,.82),.35,.6,1,(0,0,16)),actor(L,(.2,.205,.22),.5,0,1,(0,0,30))]
shot(op,(-75,-95,75),(0,0,28),(0,0,1),31,I+'pack_open.png',(1300,1200))
