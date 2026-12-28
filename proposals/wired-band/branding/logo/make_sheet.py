"""logo sheet for the branding guide: idea, construction, versions, sizes, colours. python3 make_sheet.py writes logo_sheet.svg and .png"""
import os,subprocess; from make_logo import *
C=dict(ink='#111214',paper='#F4F3F0',graphite='#2A2C30',steel='#7C8188',signal='#1FA85B'); W,wx=wordmark(); o=[]
def g(paths,x,y,s,f): o.append(f'<g transform="translate({x:g} {y:g}) scale({s:g})" fill="{f}" fill-rule="evenodd">'+''.join(f'<path d="{d}"/>' for d in paths)+'</g>')
def t(x,y,s,txt,f=C['ink'],w=400,a='start'): o.append(f'<text x="{x:g}" y="{y:g}" font-size="{s}" fill="{f}" font-weight="{w}" text-anchor="{a}">{txt}</text>')
def box(x,y,w,h,f,r=10): o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{f}"/>')
def line(x1,y1,x2,y2,f=C['steel'],w=1.2,d=''): o.append(f'<path d="M{x1:g} {y1:g}L{x2:g} {y2:g}" stroke="{f}" stroke-width="{w}" fill="none" {f"stroke-dasharray=\'{d}\'" if d else ""}/>')
def lockup(x,y,k,f):
    s=.42; wd=wx*s; g(symbol(4),x+(wd-F)/2*k,y,k,f); g(W,x,y+(H+30)*k,k*s,f)
o.append(f'<rect width="1600" height="1330" fill="{C["paper"]}"/>'); L=80
# 1 idea
t(L,92,19,'Idea',w=600); t(L,120,16,'One strap, folded once, is an L.',C['steel'])
s=2.1; y=165
o.append(f'<path d="M{L} {y}h{B*s}v{(H+F-B)*s:g}h{-B*s}Z" fill="{C["graphite"]}"/>'); fy=y+(H-B)*s; line(L-10,fy-10*0,L+B*s+10,fy+B*s+10-10*0,C['paper'],2.5,'6 5')
t(L+B*s/2,y+(H+F-B)*s+26,14,'strap',C['steel'],a='middle')
x=L+150; line(x-65,y+90,x-22,y+90,C['steel'],2); o.append(f'<path d="M{x-24} {y+84}l10 6l-10 6Z" fill="{C["steel"]}"/>')
g(symbol(4),x+10,y,s,C['ink']); t(x+10+F*s/2,y+H*s+26,14,'folded',C['steel'],a='middle')
# 2 construction
X=480; t(X,92,19,'Construction',w=600); t(X,120,16,'Everything from the width of the strap, 24 units.',C['steel']); k=2.9; x0=X+80; y0=182
g(symbol(4),x0,y0,k,C['ink'])
def dv(xa,ya,yb,txt): line(xa,ya,xa,yb); line(xa-5,ya,xa+5,ya); line(xa-5,yb,xa+5,yb); t(xa-10,(ya+yb)/2+5,14,txt,C['steel'],a='end')
def dh(ya,xa,xb,txt,up=True): line(xa,ya,xb,ya); line(xa,ya-5,xa,ya+5); line(xb,ya-5,xb,ya+5); t((xa+xb)/2,ya+(-10 if up else 20),14,txt,C['steel'],a='middle')
dv(x0-24,y0,y0+H*k,'84'); dh(y0-16,x0,x0+B*k,'24'); dh(y0+H*k+20,x0,x0+F*k,'62',False); xx=x0+F*k+16; line(xx,y0+(H-B)*k,xx,y0+H*k); line(xx-5,y0+(H-B)*k,xx+5,y0+(H-B)*k); line(xx-5,y0+H*k,xx+5,y0+H*k); t(xx+10,y0+(H-B/2)*k+5,14,'24',C['steel'])
t(x0+B*k+14,y0+(H-B-2)*k+5-6,14,'slit 4',C['steel']); line(x0+B*k*.42,y0+(H-B*.5)*k+6,x0-14,y0+H*k+34); t(x0-20,y0+H*k+50,14,'45° fold',C['steel'],a='middle')
# 3 clear space
X=1010; t(X,92,19,'Clear space',w=600); t(X,120,16,'One strap width on every side.',C['steel']); k=2.0; x0=X+B*k; y0=165+B*k-20
o.append(f'<rect x="{X}" y="{y0-B*k:g}" width="{(F+2*B)*k}" height="{(H+2*B)*k}" fill="none" stroke="{C["steel"]}" stroke-dasharray="5 5" stroke-width="1.2"/>'); g(symbol(4),x0,y0,k,C['ink'])
X=1290; t(X,92,19,'On the pod',w=600); t(X,120,16,'Top view, true proportions.',C['steel']); m=5.0; pw,ph=25.1*m,45.1*m; o.append(f'<rect x="{X}" y="165" width="{pw}" height="{ph}" rx="{3.9*m}" fill="{C["graphite"]}"/>'); q=9.0/H*m; g(symbol(6.5),X+pw/2-F*q/2,165+ph/2-H*q/2,q,C['paper']); t(X+pw+14,165+ph/2-4,14,'9.0 mm high',C['steel']); t(X+pw+14,165+ph/2+16,14,'raised 0.3 mm',C['steel'])
# 4 versions
Y=520; t(L,Y,19,'Versions',w=600); w=345; h=250
for i,(bg,f,kind,name) in enumerate(((C['ink'],'#FFFFFF','l','Lockup, white'),('#FFFFFF',C['ink'],'l','Lockup, black'),(C['ink'],'#FFFFFF','w','Wordmark, white'),('#FFFFFF',C['ink'],'w','Wordmark, black'))):
    x=L+i*(w+20); box(x,Y+24,w,h,bg)
    if kind=='l': k=.95; lockup(x+(w-wx*.42*k)/2,Y+24+(h-(H+30+H*.42)*k)/2,k,f)
    else: k=.62; g(W,x+(w-wx*k)/2,Y+24+(h-H*k)/2,k,f)
    t(x,Y+24+h+26,14,name,C['steel'])
# 5 sizes
Y=880; t(L,Y,19,'Small sizes',w=600); t(L,Y+28,16,'The slit grows, then goes.',C['steel'])
for i,(sl,px,n1,n2) in enumerate(((4,96,'Symbol','24 px or 12 mm and up'),(6.5,22,'Small','12 to 24 px, 5 to 12 mm'),(0,11,'Solid','below 12 px or 5 mm'))):
    x=L+i*190; g(symbol(sl),x,Y+60+(96-px),px/H,C['ink']); t(x,Y+190,15,n1,w=600); t(x,Y+212,13,n2,C['steel'])
# 6 colours
X=700; t(X,Y,19,'Colours',w=600); t(X,Y+28,16,'The logo is one colour only: ink, or white on dark.',C['steel'])
for i,(n,d) in enumerate((('ink','logo, text'),('paper','background'),('graphite','pod, surfaces'),('steel','second text'),('signal','live data only'))):
    x=X+i*164; box(x,Y+60,146,96,C[n],8); o.append(f'<rect x="{x}" y="{Y+60}" width="146" height="96" rx="8" fill="none" stroke="#D8D6D0"/>') if n=='paper' else 0; t(x,Y+190,15,n.capitalize(),w=600); t(x,Y+212,13,C[n].upper(),C['steel']); t(x,Y+232,13,d,C['steel'])
# 7 type
Y=1190; line(L,Y-34,1520,Y-34,'#D8D6D0'); t(L,Y+6,19,'Type',w=600); t(260,Y+12,38,'Know your day.',w=600); t(640,Y+4,17,'Inter, SemiBold for headlines, Regular for text. Free and open (SIL OFL).'); t(640,Y+32,17,'The wordmark is drawn, not typed: never set it in a font.',C['steel'])
open(f'{O}/logo_sheet.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 1330" font-family="Inter, Helvetica, Arial, sans-serif">{"".join(o)}</svg>\n'); subprocess.run(['rsvg-convert','-w','1600',f'{O}/logo_sheet.svg','-o',f'{O}/logo_sheet.png'],check=True)
