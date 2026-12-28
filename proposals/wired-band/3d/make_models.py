"""simple 3D bodies for parts that KiCad's library has no model for"""
import cadquery as cq, os
D=os.path.dirname(os.path.abspath(__file__))+'/'
def save(parts,n):
    a=cq.Assembly()
    for s,c in parts: a.add(s,color=cq.Color(*c))
    a.export(D+n)
# photodiode, 4.4 x 3.9 x 1.2 mm, gull-wing leads along x
body=cq.Workplane().box(4.4,3.9,1.1,centered=(1,1,0)).translate((0,0,.1)); chip=cq.Workplane().box(2.65,2.65,.02,centered=(1,1,0)).translate((0,0,1.2))
leads=cq.Workplane().box(6.4,1.2,.2,centered=(1,1,0)).cut(cq.Workplane().box(4.4,3,.5,centered=(1,1,0)))
save([(body,(.10,.10,.13)),(chip,(.02,.02,.05)),(leads,(.8,.8,.82))],'PD70-01C.step')
# USB-C 6P shell
sh=cq.Workplane('XZ').rect(8.94,3.2).extrude(7.3).edges('|Y').fillet(1.5); sh=sh.cut(cq.Workplane('XZ').rect(8.3,2.56).extrude(6.3).edges('|Y').fillet(1.2)) 
sh=sh.translate((0,3.4-0,1.6+.0)); tongue=cq.Workplane().box(6.6,4.6,.7).translate((0,-.6+0.0,1.6))
sh=sh.rotate((0,0,0),(0,0,1),180)
save([(sh,(.82,.82,.84)),(tongue,(.05,.05,.05))],'USB-C-6P.step')
