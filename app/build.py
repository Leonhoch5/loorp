"""Joins loorp_page.html, loorp_data.js and LOOPØ's JavaScript SDK (sdk/js of github.com/Het-Bhavsar/loop0) into loorp.html:
python3 build.py path/to/loop0/sdk/js"""
import re,sys
def plain(f):
    s=open(f).read(); s=re.sub(r"^import .*?;\n","",s,flags=re.M); s=re.sub(r"^export \{.*?\};\n","",s,flags=re.M); return re.sub(r"^export ","",s,flags=re.M)
sdk='// ---- LOOPØ JavaScript SDK by Het Bhavsar, Apache-2.0, unchanged, joined into one file\n'+''.join(plain(f'{sys.argv[1]}/{f}')+'\n' for f in ('protocol.js','loop0.js'))
open('loorp.html','w').write(open('loorp_page.html').read().replace('/*SDK*/',sdk).replace('/*DATA*/','// ---- loorp_data.js\n'+plain('loorp_data.js')))
