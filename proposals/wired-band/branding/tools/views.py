"""the pictures. python3 views.py name width samples"""
import sys; from scene import *
def pod(S,X=None,strap_line=None,board=False,tip=(3.2,3.2)):
    materials(S)
    for n,m in (('shell','shell'),('logo','logo'),('plate','plate'),('windows','window'),('contact_p','gold'),('contact_n','gold')): put(S,n,m,X,.5 if n=='plate' else 32)   # flat plate: no averaging of normals across its long triangles
    if board: put_board(S,X)
    if strap_line is not None:
        c,s=put_strap(S,strap_line,X,tip); stitches(S,strap_line,(4.6,6.4),X,side=1); stitches(S,strap_line,(s[-1]-4.6,s[-1]-6.4),X,side=1)
def around(az):
    """d: from the pod to the camera along the ground, r: to the right in the picture"""
    a=math.radians(az); d=np.array([math.cos(a),math.sin(a),0]); return d,np.array([-d[1],d[0],0])
def paper(S,az,floor,back=520,tone=.74): V,N,F=studio(S,floor,back=back,tone=tone); S.add(V,N,F,S.ix['paper'],X=T(rz=az+90))
def studio_lights(S,d,r,z=0,key=9.):
    """big soft light above, two strips for the edges, a weak card opposite the camera that puts a gradient on the lid"""
    S.light(d*10+r*-60+[0,0,z+330],(0,0,z),300,230,key); S.light(r*-300+d*60+[0,0,z+80],(0,0,z-5),60,300,8.); S.light(r*230+d*-150+[0,0,z+95],(0,0,z),36,260,14.); S.light(d*-300+r*60+[0,0,z+330],(0,0,z+10),260,60,3.)
def hero(W,spp):
    S=Scene(); az=-150; d,r=around(az); pod(S,None,strap.closed()); paper(S,az,-40.7)
    studio_lights(S,d,r)
    eye=d*222+np.array([0,0,178.]); return S,look(eye,(0,0,-13),17.2,ap=.55,focus=np.linalg.norm(eye-np.array([-9,-4,10])),env=(.06,.06,.064,.20,.20,.21)),W,int(W*2/3),dict(exposure=1.0,vig=.25)
def top(W,spp):
    S=Scene(); az=180; d,r=around(az); pod(S,None,strap.closed()); paper(S,az,-40.7,back=700,tone=.74); S.light(d*230+r*-170+[0,0,260],(0,0,0),300,200,17.); S.light(r*-320+[0,0,90],(0,0,0),60,300,9.); S.light(r*260+d*-60+[0,0,120],(0,0,0),50,280,12.)
    return S,look((-26,0,372),(0,0,8),13.2,ap=.5,focus=362,up=(1,0,0),env=(.07,.07,.074,.24,.24,.25)),W,int(W*3/4),dict(vig=.22,exposure=1.05)
def side(W,spp):
    S=Scene(); az=90; d,r=around(az); pod(S,None,strap.closed()); paper(S,az,-40.7,tone=.74); S.light(d*20+[0,0,330],(0,0,0),330,230,8.5); S.light(r*-290+d*140+[0,0,60],(0,0,-10),80,280,6.5); S.light(r*290+d*30+[0,0,80],(0,0,-10),50,280,9.); S.light(d*330+[0,0,150],(0,0,-10),260,120,2.4); S.light(d*-230+[0,0,330],d*-420+np.array([0,0,20.]),420,160,9.)
    eye=d*330+np.array([0,0,22.]); return S,look(eye,(0,0,-15.5),15.6,ap=.5,focus=318,env=(.08,.08,.084,.26,.26,.27)),W,int(W*2/3),dict(vig=.22,exposure=1.05)
def three_quarter(W,spp):
    """from the side of the charging contacts, low"""
    S=Scene(); az=152; d,r=around(az); pod(S,None,strap.closed()); paper(S,az,-40.7); studio_lights(S,d,r)
    eye=d*262+np.array([0,0,104.]); return S,look(eye,(0,0,-15.),17.2,ap=.5,focus=np.linalg.norm(eye-np.array([-8,10,2])),env=(.07,.07,.074,.22,.22,.23)),W,int(W*2/3),dict(vig=.25)
def complete(W,spp):
    """everything that belongs to one set: band with strap, charging head beside it"""
    S=Scene(); az=-152; d,r=around(az); pod(S,None,strap.closed()); head(S,T(*(r*-66+d*6),0)@T(z=-34.5)@T(rz=-8)); paper(S,az,-40.7,back=620); studio_lights(S,d,r+0*d,key=9.5)
    eye=d*300+r*-26+np.array([0,0,205.]); return S,look(eye,tuple(r*-31+[0,0,-19]),16.2,ap=.45,focus=np.linalg.norm(eye-np.array([-9,-4,5])),env=(.07,.07,.074,.22,.22,.23)),W,int(W*9/16),dict(vig=.25)
def underside(W,spp):
    S=Scene(); X=T(rx=180); X=T(z=10.55)@X; az=-118; d,r=around(az); pod(S,X,strap.OPEN_UNDER,board=True); paper(S,az,0,tone=.74); studio_lights(S,d,r,key=8.5)
    eye=d*205+np.array([12,0,205.]); return S,look(eye,(17,0,5),17.0,ap=.5,focus=np.linalg.norm(eye-np.array([0,0,10])),env=(.08,.08,.084,.26,.26,.27)),W,int(W*2/3),dict(vig=.22,exposure=1.05)
def head(S,X=None,pushed=False):
    for n,m in (('head_bottom','head'),('head_top','head'),('usb','steel'),('pin_p_in' if pushed else 'pin_p','gold'),('pin_n_in' if pushed else 'pin_n','gold')): put(S,n,m,X)
def charging(W,spp):
    """head and pod side by side on the table, both turned so that their contacts look at the camera"""
    S=Scene(); az=-104; d,r=around(az); pod(S,T(59,-6,-6.2)@T(rz=168)); head(S); paper(S,az,-6.2,tone=.74); studio_lights(S,d,r,key=8.5); S.light(d*300+r*40+[0,0,120],(20,0,0),160,90,3.)
    eye=np.array([25.,4.,0])+d*205+np.array([0,0,112.]); return S,look(eye,(33,-4,0),19.2,ap=.4,focus=np.linalg.norm(eye-np.array([22,-10,0])),env=(.08,.08,.084,.26,.26,.27)),W,int(W*9/16),dict(vig=.22)
def on_charger(W,spp):
    S=Scene(); az=-128; d,r=around(az); pod(S,None,strap.on_head()); head(S,pushed=True); paper(S,az,-7.75,tone=.74); studio_lights(S,d,r)
    eye=d*250+np.array([0,0,170.]); return S,look(eye,(0,5,0),21.,ap=.5,focus=np.linalg.norm(eye-np.array([0,0,10])),env=(.07,.07,.074,.22,.22,.23)),W,int(W*2/3),dict(vig=.25)
LIFT=dict(plate=-44,board=-24,motor=-8,cell=5,sensor=22,shell=52)
def exploded(W,spp):
    """without the strap; the contacts and magnets are pulled out of the side wall, the film sensors sit under the lid"""
    S=Scene(); materials(S); az=-150; d,r=around(az); U=T(z=LIFT['shell'])
    for n,m in (('shell','shell'),('logo','logo')): put(S,n,m,U)
    for n,m in (('contact_p','gold'),('contact_n','gold'),('magnet_1','steel'),('magnet_2','steel')): put(S,n,m,T(z=LIFT['shell'],y=16))
    put(S,'plate','plate',T(z=LIFT['plate']),2); put(S,'windows','window',T(z=LIFT['plate'])); put_board(S,T(z=LIFT['board'])); put(S,'motor','steel',T(z=LIFT['motor'])); put(S,'cell','foil',T(z=LIFT['cell'])); put_box(S,17.3-1.2,17.3+.12,-10.05,10.05,3.85+.25,3.85+3.65,'kapton',T(z=LIFT['cell']))
    for n in('sensor_1','sensor_2'): put(S,n,'film',T(z=LIFT['sensor']))
    paper(S,az,-68,back=620); studio_lights(S,d,r,z=10,key=9.5)
    eye=d*430+np.array([0,0,215.]); return S,look(eye,(0,1,7),16.4,ap=.25,focus=np.linalg.norm(eye),env=(.12,.12,.124,.34,.34,.35)),W,int(W*5/4),dict(vig=.15)
VIEWS=dict(hero=hero,three_quarter=three_quarter,top=top,side=side,underside=underside,charging=charging,complete=complete,exploded=exploded)
if __name__=='__main__':
    n,W,spp=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); S,cam,W,H,k=VIEWS[n](W,spp); render(S,cam,n+(sys.argv[4] if len(sys.argv)>4 else ''),W,H,spp,**k)
