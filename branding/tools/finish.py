"""last step for the pictures: calms the paper background, scales down for clean edges, writes the note into the corner. usage: finish.py in_folder out_folder"""
import sys,os,cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
I,O=sys.argv[1:3]; os.makedirs(O,exist_ok=True); font=lambda s:ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Regular.otf',s)
def paper(raw,shape):
    """which pixels show nothing but paper: the tracer writes the colour of the first surface it meets, the paper is the most common one"""
    A=np.memmap(raw,np.float32,'r').reshape(*shape,13)[...,3:6]; e=np.concatenate([A[:40].reshape(-1,3),A[-40:].reshape(-1,3)]); return np.abs(A-np.median(e,0)).max(2)<.004
def calm(a,mask,r=36,eps=(5/255)**2):
    """guided filter, the picture guides itself: noise below about 5 of 255 goes, shadow edges stay. Only on paper"""
    M=cv2.erode(mask.astype(np.float32),np.ones((5,5))); q=cv2.blur(M,(2*r+1,)*2)+1e-4; box=lambda x,r:cv2.blur(x*M,(2*r+1,)*2)/q   # mean over paper pixels only: no colour from the parts
    f=a.astype(np.float32)/255; g=f.mean(2); m=box(g,r); v=box(g*g,r)-m*m; k=v/(v+eps); s=np.stack([box(k,r)*g+box((1-k)*m,r)+(box(f[...,c],r)-m) for c in range(3)],2)
    edge=cv2.dilate((cv2.GaussianBlur(np.abs(cv2.Laplacian(cv2.GaussianBlur(g,(0,0),2),cv2.CV_32F)),(0,0),2)>.0022).astype(np.uint8),np.ones((9,9))); light=cv2.erode(mask.astype(np.float32),np.ones((7,7)))
    w=cv2.GaussianBlur(light*(1-edge),(0,0),5)[...,None]; w=np.clip(w*2-1,0,1); return ((f*(1-w)+s*w)*255+.5+(np.random.default_rng(1).normal(0,.5,f.shape[:2])[...,None])).clip(0,255).astype(np.uint8)
for n in sorted(os.listdir(I)):
    if not n.endswith('_f.png'): continue
    a=cv2.imread(f'{I}/{n}'); a=calm(a,paper(f'{I}/{n[:-4]}.raw',a.shape[:2])); W=1500 if a.shape[0]>a.shape[1] else 2000; a=cv2.resize(a,(W,round(a.shape[0]*W/a.shape[1])),interpolation=cv2.INTER_AREA) if a.shape[1]>W else a
    p=Image.fromarray(a[...,::-1]); d=ImageDraw.Draw(p); d.text((28,p.height-46),'Render from the CAD files, prototype 3.1. Not a photo.',font=font(20),fill=(96,99,104)); q=n[:-6]; p.save(f'{O}/{q}.jpg',quality=93,subsampling=0); print(q,p.size,os.path.getsize(f'{O}/{q}.jpg')//1000,'kB')
    if q=='hero': p.save(f'{O}/hero.png',optimize=True)
