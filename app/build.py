"""Joins loorp_page.html, loorp_data.js and LOOPØ's JavaScript SDK (sdk/js of github.com/Het-Bhavsar/loop0) into loorp.html:
python3 build.py path/to/loop0/sdk/js"""
import re,sys,base64
def plain(f):
    s=open(f).read(); s=re.sub(r"^import .*?;\n","",s,flags=re.M); s=re.sub(r"^export \{.*?\};\n","",s,flags=re.M); return re.sub(r"^export ","",s,flags=re.M)
sdk='// ---- LOOPØ JavaScript SDK by Het Bhavsar, Apache-2.0, unchanged, joined into one file\n'+''.join(plain(f'{sys.argv[1]}/{f}')+'\n' for f in ('protocol.js','loop0.js'))
font=''.join("@font-face{font-family:Inter;font-weight:%d;src:url(data:font/woff;base64,%s) format('woff')}\n"%(w,base64.b64encode(open(f'fonts/Inter-{n}.woff','rb').read()).decode()) for w,n in ((400,'Regular'),(600,'SemiBold')))
open('loorp.html','w').write(open('loorp_page.html').read().replace('/*FONT*/','/* Inter by Rasmus Andersson, SIL Open Font License 1.1, letters for Latin only: see fonts/README.md */\n'+font).replace('/*SDK*/',sdk).replace('/*DATA*/','// ---- loorp_data.js\n'+plain('loorp_data.js')))
