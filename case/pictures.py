"""picture of the pod and the head. Python with CadQuery and VTK: pictures.py"""
import sys, os; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); sys.dont_write_bytecode=True
import case as W; from render import *
GOLD=(.83,.66,.30); STEEL=(.62,.63,.65); P=W.solids(); Q=W.headparts(); v=lambda s: s.val() if len(s.vals())==1 else cq.Compound.makeCompound(s.vals())
def scene(gap): return [actor(v(P['pod shell']),BLACK),actor(v(P['skin plate']),GLASS)]+[actor(v(P[k]),GOLD,.25,1.) for k in('contact +','contact -')]+[actor(v(Q[k]),(.86,.85,.82),.6,move=(0,gap,0)) for k in('head bottom','head top')]+[actor(v(W.pin(x)),GOLD,.25,1.,move=(0,gap,0)) for x in W.CX]
shot(scene(0),(-88,-46,30),(0,10,0),(0,0,1),30,HERE+'/../docs/images/head_on_pod.png')
K=actor(v(W.cover()),(.30,.42,.50),.5); shot([x for x in scene(60)][:4]+[K],(-40,70,40),(0,8,4),(0,0,1),30,HERE+'/../docs/images/cover_on.png')
a=[x for x in scene(60)][:4]; shot(a,(-14,75,26),(1,12,4),(0,0,1),18,HERE+'/../docs/images/contacts.png')
