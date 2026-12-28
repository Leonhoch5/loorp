"""the loorp symbol and wordmark, drawn from numbers. python3 make_logo.py writes every SVG in this folder (and PNG previews with rsvg-convert).
Idea of the symbol: one strap, folded once, is an L. The 45 degree corner is the fold, the slit is the edge of the upper layer."""
import os, subprocess
O=os.path.dirname(os.path.abspath(__file__)); INK,PAPER='#111214','#F4F3F0'
P=lambda *q: 'M'+'L'.join(f'{x:g} {y:g}' for x,y in q)+'Z'
# ---- symbol: height 84, band 24, foot 62, slit 4. small: slit 6.5, for heights below 12 mm or 24 px. solid: no slit, below 5 mm or 12 px
H,B,F=84,24,62
def symbol(slit): return [P((0,0),(B,0),(B,H-B),(F,H-B),(F,H),(B,H),(0,H-B))] if not slit else [P((0,0),(B,0),(B,H-B-slit),(0,H-B-slit)),P((0,H-B),(F,H-B),(F,H),(B,H))]
def points(slit): # the same outlines as lists of points, for the CAD model
    return [[(0,0),(B,0),(B,H-B),(F,H-B),(F,H),(B,H),(0,H-B)]] if not slit else [[(0,0),(B,0),(B,H-B-slit),(0,H-B-slit)],[(0,H-B),(F,H-B),(F,H),(B,H)]]
# ---- wordmark: same height, band 17, the leg of the R runs parallel to the fold
def wordmark(w=17,wo=78,r=30,g=19,sl=4,wl=54,wr=62,h=54):
    p=[P((0,0),(w,0),(w,H-w-sl),(0,H-w-sl)),P((0,H-w),(wl,H-w),(wl,H),(w,H))]; x=wl+g; i=r-w
    for _ in 'OO':
        p.append(f'M{x+r} 0H{x+wo-r}a{r} {r} 0 0 1 {r} {r}V{H-r}a{r} {r} 0 0 1 {-r} {r}H{x+r}a{r} {r} 0 0 1 {-r} {-r}V{r}a{r} {r} 0 0 1 {r} {-r}ZM{x+w+i} {w}a{i} {i} 0 0 0 {-i} {i}V{H-w-i}a{i} {i} 0 0 0 {i} {i}H{x+wo-w-i}a{i} {i} 0 0 0 {i} {-i}V{w+i}a{i} {i} 0 0 0 {-i} {-i}Z'); x+=wo+g
    R=h/2; c=R-w; q=round(w*2**.5,2)
    for k in 'RP':
        if k=='R': a=x+w-7; p.append(P((a,h-1),(a+q,h-1),(a+q+H-h+1,H),(a+H-h+1,H)))
        p.append(f'M{x} 0H{x+wr-R}a{R:g} {R:g} 0 0 1 0 {h}H{x+w}V{H}H{x}ZM{x+w} {w}V{h-w}H{x+wr-R}a{c:g} {c:g} 0 0 0 0 {-(h-2*w)}Z'); x+=wr+(g+2 if k=='R' else 0)
    return p,x
def svg(n,paths,w,h,ink,bg=None,pad=0,rx=0,move=(0,0),scale=1,png=None,title='loorp'):
    W,Hh=w+2*pad,h+2*pad; s=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:g} {Hh:g}" role="img" aria-label="{title}"><title>{title}</title>'+(f'<rect width="{W:g}" height="{Hh:g}" rx="{rx:g}" fill="{bg}"/>' if bg else '')+f'<g fill="{ink}" fill-rule="evenodd" transform="translate({pad+move[0]:g} {pad+move[1]:g}) scale({scale:g})">'+''.join(f'<path d="{d}"/>' for d in paths)+'</g></svg>\n'
    open(f'{O}/{n}.svg','w').write(s)
    if png: subprocess.run(['rsvg-convert','-w',str(png),f'{O}/{n}.svg','-o',f'{O}/{n}.png'],check=True)
if __name__=='__main__':
    W,x=wordmark()
    for n,ink in (('black',INK),('white','#FFFFFF')):
        svg(f'symbol_{n}',symbol(4),F,H,ink); svg(f'symbol_small_{n}',symbol(6.5),F,H,ink); svg(f'symbol_solid_{n}',symbol(0),F,H,ink); svg(f'wordmark_{n}',W,x,H,ink)
        k=.42; Wd=x*k; svg(f'lockup_{n}',symbol(4),Wd,H+30+H*k,ink,move=((Wd-F)/2,0)); s=open(f'{O}/lockup_{n}.svg').read(); s=s.replace('</svg>',f'<g fill="{ink}" fill-rule="evenodd" transform="translate(0 {H+30}) scale({k})">'+''.join(f'<path d="{d}"/>' for d in W)+'</g></svg>'); open(f'{O}/lockup_{n}.svg','w').write(s)      # stacked: side by side it would read LLOORP
    svg('app_icon',symbol(4),200,200,PAPER,INK,rx=46,move=(100-F*.62,100-H*.6),scale=1.2,png=1024); svg('symbol_engraving',symbol(6.5),F,H,'#000000')
    subprocess.run(['rsvg-convert','-w','1200',f'{O}/wordmark_black.svg','-o',f'{O}/wordmark_black.png'],check=True); subprocess.run(['rsvg-convert','-w','600',f'{O}/symbol_black.svg','-o',f'{O}/symbol_black.png'],check=True); print('width of the wordmark',x)
