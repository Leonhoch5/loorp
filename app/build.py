"""joins loorp_page.html and LOOPØ's JavaScript SDK (sdk/js of github.com/Het-Bhavsar/loop0) into loorp.html: python3 build.py path/to/sdk/js"""
import re,sys
o='// ---- LOOPØ JavaScript SDK by Het Bhavsar, Apache-2.0, joined into one file for loorp ----\n'
for f in ('protocol.js','loop0.js','scores.js'):
    s=open(f'{sys.argv[1]}/{f}').read(); s=re.sub(r"^import .*?;\n","",s,flags=re.M); s=re.sub(r"^export \{.*?\};\n","",s,flags=re.M); o+=re.sub(r"^export ","",s,flags=re.M)+'\n'
open('loorp.html','w').write(open('loorp_page.html').read().replace('/*SDK*/',o+'// ---- loorp page ----'))
