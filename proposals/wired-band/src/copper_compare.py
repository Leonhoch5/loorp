"""copper, mask and outline of the exported Gerber files against the board file, by a second way: the board is plotted as PDF and drawn by poppler, the Gerber files are drawn by check_gerbers.py.
usage: copper_compare.py folder_with_zip name W H board.kicad_pcb kicad-cli"""
import sys,os,subprocess,tempfile,cv2,numpy as np
D,N,W,H,B,K=sys.argv[1:7]; HERE=os.path.dirname(os.path.abspath(__file__)); sys.argv=['x',D,N,'n','p',W,H]; exec(open(HERE+'/check_gerbers.py').read().split("if __name__")[0]); T=tempfile.mkdtemp(); worst=0
def edge(): # outline: the drawn line, filled
    k=[f for f in files if 'Edge' in f][0]; a=draw(files[k]); return a>0
def plot(l):
    f=f'{T}/{l}.pdf'; subprocess.run([K,'pcb','export','pdf',B,'-o',f,'-l',l,'--mode-single','--black-and-white','--drill-shape-opt','0'],capture_output=True); subprocess.run(['pdftoppm','-r','2540','-x',str(100*S-M),'-y',str(100*S-M),'-W',str(shape[1]),'-H',str(shape[0]),'-gray','-singlefile',f,f[:-4]]); return cv2.imread(f[:-4]+'.pgm',0)<128
for l in [k for k in files if k.endswith('_Cu')]+['F_Mask','B_Mask','F_Paste','Edge_Cuts']:
    if l not in files: continue
    a=edge() if l=='Edge_Cuts' else draw(files[l])>0; b=plot(l.replace('_','.')); d=a!=b; k=np.ones((5,5),np.uint8); q=cv2.erode(d.astype(np.uint8),k); n=int(q.sum()); worst=max(worst,n)
    print(f'   {l:10s} {a.sum()/S/S:7.1f} mm2 in the Gerber file, {b.sum()/S/S:7.1f} mm2 in the board; places that differ by 0.05 mm or more: {n}')
print('  ',N,'same shapes' if worst==0 else 'DIFFERENT')
