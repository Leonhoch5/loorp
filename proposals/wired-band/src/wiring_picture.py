"""where which wire goes: the cell side of the band board and the pin pads of the head. usage: wiring_picture.py (needs /tmp/loorp/pb.json from dump_pads.py)"""
import json,subprocess,os
os.chdir(os.path.dirname(os.path.abspath(__file__))); s=34; W=42; X=lambda x:(W-x)*s+20; Y=lambda y:y*s+60      # seen from the cell side: left and right change places
N={'J1':('CONTACT +','#c62828'),'J2':('CONTACT −','#222'),'J3':('CELL + (with fuse)','#c62828'),'J4':('CELL −','#222'),'J5':('MOTOR','#666'),'J6':('MOTOR','#666'),'J7':('FILM SENSOR 1','#1565c0'),'J8':('SENSORS, common','#222'),'J9':('FILM SENSOR 2','#1565c0')}
o=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W*s+560} {22*s+130}" font-family="DejaVu Sans"><rect width="100%" height="100%" fill="#fff"/><text x="20" y="38" font-size="24" font-weight="bold">Band board, cell side: where the wires go</text><rect x="20" y="60" width="{W*s}" height="{22*s}" rx="{3.5*s}" fill="#e3efe6" stroke="#456" stroke-width="3"/>']
o+=[f'<rect x="{X(38.3)}" y="{Y(.75)}" width="{23*s}" height="{20.5*s}" fill="#bcd3e8" fill-opacity=".6"/><text x="{X(26.8)}" y="{Y(11)}" font-size="22" text-anchor="middle">cell lies here, tape below</text><rect x="{X(6.4)}" y="{Y(4)}" width="{5.9*s}" height="{15.6*s}" fill="#f5c9a8"/><text x="{X(3.5)}" y="{Y(12)}" font-size="18" text-anchor="middle">antenna: no wires</text>']
P=[(r,x-100,y-100) for r,n,side,x,y,th in json.load(open('/tmp/loorp/pb.json')) if side=='B' and r[0] in 'JT']
for r,x,y in P: o.append(f'<circle cx="{X(x)}" cy="{Y(y)}" r="{(.75 if r[0]=="J" and r not in("J7","J8","J9") else .5)*s}" fill="{N.get(r,("","#c9a227"))[1]}"/>')
for r in ('J4','J3'):      # at the far end: the name stands beside the pad
    x,y=[(a,b) for q,a,b in P if q==r][0]; o.append(f'<text x="{X(x)+1.0*s}" y="{Y(y)+8}" font-size="24" font-weight="bold" fill="{N[r][1]}">{r}  {N[r][0]}</text>')
for i,r in enumerate(('J2','J1','J9','J8','J7','J6','J5')):
    x,y=[(a,b) for q,a,b in P if q==r][0]; ty=430+i*56; o.append(f'<polyline points="{X(x)},{Y(y)} {W*s+40},{ty-7}" fill="none" stroke="{N[r][1]}" stroke-width="2" stroke-opacity=".55"/><text x="{W*s+48}" y="{ty}" font-size="24" font-weight="bold" fill="{N[r][1]}">{r}  {N[r][0]}</text>')
o.append(f'<text x="20" y="{22*s+110}" font-size="20">Measure plus and minus of the cell before soldering. Q9 blocks a swapped cell, but do not rely on it. Minus goes to J4 only, never to ground. TP pads (yellow) are for tests.</text></svg>')
open('/tmp/loorp/w.svg','w').write('\n'.join(o)); subprocess.run(['rsvg-convert','-w','1700','/tmp/loorp/w.svg','-o','../images/wiring.png'],check=True)
