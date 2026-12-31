"""Packs loorp.mcpb: a zip with the manifest, the server, the icon and the app as it is in ../app/loorp.html (build that first). The same input always gives the same file."""
import json,os,zipfile
here=os.path.dirname(os.path.abspath(__file__)); m=json.load(open(f'{here}/manifest.json')); v=open(f'{here}/server/index.js').read()
assert f"VERSION = '{m['version']}'" in v,'manifest and server have different versions'
assert all(f"name: '{t['name']}'" in v for t in m['tools']),'a tool of the manifest is missing in the server'
with zipfile.ZipFile(f'{here}/loorp.mcpb','w',zipfile.ZIP_DEFLATED) as z:
    for f,src in (('manifest.json','manifest.json'),('server/index.js','server/index.js'),('server/strava.js','server/strava.js'),('icon.png','icon.png'),('app/loorp.html','../app/loorp.html')): i=zipfile.ZipInfo(f,(2026,12,31,0,0,0)); i.compress_type=zipfile.ZIP_DEFLATED; i.external_attr=0o644<<16; z.writestr(i,open(f'{here}/{src}','rb').read())
print('loorp.mcpb',os.path.getsize(f'{here}/loorp.mcpb'),'bytes')
