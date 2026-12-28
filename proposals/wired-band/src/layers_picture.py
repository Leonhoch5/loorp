"""picture of the four copper layers, drawn from the exported Gerber files. usage: layers_picture.py"""
import sys,os; os.chdir(os.path.dirname(os.path.abspath(__file__))); sys.argv=['x','../order/wired_band','wired_band','n','p','40','22']; exec(open('check_gerbers.py').read().split("if __name__")[0])
T=(('F_Cu','1 parts side',(60,60,200)),('In1_Cu','2 ground',(60,150,60)),('In2_Cu','3 tracks',(190,120,40)),('B_Cu','4 cell side',(160,60,150))); o=[]
for l,t,c in T:
    a=cv2.resize(draw(files[l]),(1000,582),interpolation=cv2.INTER_AREA).astype(np.float32)[...,None]/255; q=(255*(1-a)+np.array(c)*a).astype(np.uint8); h=np.full((50,1000,3),255,np.uint8); cv2.putText(h,t,(12,36),cv2.FONT_HERSHEY_SIMPLEX,1.,(40,40,40),2,cv2.LINE_AA); o.append(np.vstack([h,q]))
cv2.imwrite('../images/band_layers.png',np.vstack([np.hstack(o[:2]),np.hstack(o[2:])]))
