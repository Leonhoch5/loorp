"""pictures of the assembled band. Offscreen VTK"""
import vtk,sys,math; from case import *; from vtk.util import numpy_support as ns
import numpy as np
def poly(shape,tol=.03):
    v,t=shape.tessellate(tol,.15); p=vtk.vtkPoints(); [p.InsertNextPoint(*q.toTuple()) for q in v]; c=vtk.vtkCellArray()
    for a in t: c.InsertNextCell(3); [c.InsertCellPoint(i) for i in a]
    d=vtk.vtkPolyData(); d.SetPoints(p); d.SetPolys(c); n=vtk.vtkPolyDataNormals(); n.SetInputData(d); n.SplittingOn(); n.SetFeatureAngle(28); n.Update(); return n.GetOutput()
def actor(shape,col,rough=.55,metal=0.,op=1.,move=(0,0,0)):
    m=vtk.vtkPolyDataMapper(); m.SetInputData(poly(shape)); a=vtk.vtkActor(); a.SetMapper(m); p=a.GetProperty(); p.SetInterpolationToPBR(); p.SetColor(*[c**2.2 for c in col]); p.SetRoughness(rough); p.SetMetallic(metal); p.SetOpacity(op); a.SetPosition(*move); return a
def env():
    h,w=128,256; y=np.linspace(1,-1,h)[:,None]*np.ones((1,w)); x=np.ones((h,1))*np.linspace(0,2*np.pi,w)[None]
    g=.55+.35*y; g=g+3.0*np.exp(-((x-1.2)**2/.25+(y-.55)**2/.06))+2.0*np.exp(-((x-4.2)**2/.5+(y-.5)**2/.05)); im=np.stack([g,g,g*1.04],-1).astype(np.float32)[::-1]
    d=vtk.vtkImageData(); d.SetDimensions(w,h,1); arr=ns.numpy_to_vtk(im.reshape(-1,3).copy(),deep=True); d.GetPointData().SetScalars(arr); t=vtk.vtkTexture(); t.SetInputData(d); t.SetColorModeToDirectScalars(); t.MipmapOn(); t.InterpolateOn(); return t
def shot(actors,cam,look,up,ang,fn,size=(1600,1000),bg=((.95,.95,.945),(.84,.845,.85))):
    r=vtk.vtkRenderer(); r.SetBackground(*[c**2.2 for c in bg[1]]); r.SetBackground2(*[c**2.2 for c in bg[0]]); r.GradientBackgroundOn(); [r.AddActor(a) for a in actors]
    r.SetEnvironmentTexture(env()); r.UseImageBasedLightingOn(); r.UseSphericalHarmonicsOff() if hasattr(r,'UseSphericalHarmonicsOff') else None
    l=vtk.vtkLight(); l.SetPosition(-60,-70,120); l.SetFocalPoint(0,0,0); l.SetIntensity(2.6); r.AddLight(l)
    ss=vtk.vtkSSAOPass(); ss.SetRadius(4); ss.SetBias(.05); ss.SetKernelSize(128); ss.BlurOn(); bp=vtk.vtkRenderStepsPass(); ss.SetDelegatePass(bp); tm=vtk.vtkToneMappingPass(); tm.SetDelegatePass(ss); tm.SetToneMappingType(3) ; fx=vtk.vtkOpenGLFXAAPass(); fx.SetDelegatePass(tm); r.SetPass(fx)
    w=vtk.vtkRenderWindow(); w.SetOffScreenRendering(1); w.SetMultiSamples(0); w.SetSize(*size); w.AddRenderer(r); c=r.GetActiveCamera(); c.SetPosition(*cam); c.SetFocalPoint(*look); c.SetViewUp(*up); c.SetViewAngle(ang); r.ResetCameraClippingRange(); w.Render()
    f=vtk.vtkWindowToImageFilter(); f.SetInput(w); f.ReadFrontBufferOff(); f.Update(); p=vtk.vtkPNGWriter(); p.SetFileName(fn); p.SetInputConnection(f.GetOutputPort()); p.Write()
BLACK=(.17,.175,.19);KNIT=(.27,.31,.37);GLASS=(.10,.11,.14)
def strap_loop(t=1.1,w=19.6):
    """elastic: over the pod, down through the slots, round the wrist"""
    xs=OW/2+SLOT/2+.05; zt=Z_TOP+t/2+.03
    half=[(0,zt),(6,zt),(12,zt),(OW/2-3,zt-.02),(OW/2-.8,zt-.35),(xs-.25,zt-1.8),(xs,zt-4),(xs+.1,2.5),(xs+.9,-1),(24.6,-6),(28,-14),(27.5,-25),(20,-35.5),(8,-40.6),(0,-41.3)]
    P=np.array(half+[(-x,z) for x,z in half[::-1][1:-1]]); n=len(P); X=[]
    for k in range(n): # Catmull-Rom through the points, closed
        p0,p1,p2,p3=P[k-1],P[k],P[(k+1)%n],P[(k+2)%n]
        for u in np.linspace(0,1,14,endpoint=False): X.append(.5*(2*p1+(p2-p0)*u+(2*p0-5*p1+4*p2-p3)*u*u+(3*p1-p0-3*p2+p3)*u**3))
    X=np.array(X); D=np.roll(X,-1,0)-np.roll(X,1,0); N=np.c_[-D[:,1],D[:,0]]/np.hypot(*D.T)[:,None]
    a=X+N*t/2; b=X-N*t/2; f=lambda q: cq.Workplane('XZ',origin=(0,w/2,0)).polyline([tuple(p) for p in q]).close().extrude(w)
    A,B=f(a),f(b); return (A.cut(B) if A.val().Volume()>B.val().Volume() else B.cut(A)).val()
def board(path,flip,w,h,zref,extra=(0,0,0)):
    """the KiCad board with its colours, from a GLB file. GLB is in metres and has y up"""
    m=vtk.vtkGLTFImporter(); m.SetFileName(path); rw=vtk.vtkRenderWindow(); rw.SetOffScreenRendering(1); m.SetRenderWindow(rw); m.Update(); r=m.GetRenderer(); out=[]; A=r.GetActors(); A.InitTraversal(); L=[A.GetNextActor() for _ in range(A.GetNumberOfItems())]
    t=vtk.vtkTransform(); t.PostMultiply(); t.RotateX(90); t.Scale(1000,1000,1000)
    bb=vtk.vtkBoundingBox()
    t.Translate(-100-w/2,100+h/2,0)
    if flip: t.RotateX(180)
    t.Translate(extra[0],extra[1],zref+extra[2])
    for a in L:
        c=vtk.vtkMatrix4x4(); vtk.vtkMatrix4x4.Multiply4x4(t.GetMatrix(),a.GetMatrix(),c); g=vtk.vtkTransform(); g.SetMatrix(c)
        f=vtk.vtkTransformPolyDataFilter(); a.GetMapper().Update(); f.SetInputData(a.GetMapper().GetInput()); f.SetTransform(g); f.Update(); pm=vtk.vtkPolyDataMapper(); pm.SetInputConnection(f.GetOutputPort()); pm.ScalarVisibilityOff(); b=vtk.vtkActor(); b.SetMapper(pm); p=b.GetProperty(); q=a.GetProperty(); p.SetInterpolationToPBR(); k=q.GetColor(); k=(.004,.055,.028) if k[1]>k[0]*1.25 and k[1]>k[2]*1.05 else k; p.SetColor(k); p.SetOpacity(max(q.GetOpacity(),.88) if q.GetOpacity()<1 else 1); met=q.GetMetallic(); p.SetMetallic(min(met,.5)); p.SetRoughness(.4); out.append(b)
    return out
