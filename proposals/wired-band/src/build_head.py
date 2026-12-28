"""builds the board of the charging head with the project's own board builder. Run with KiCad's python."""
import sys, os
HERE=os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path[:0]=[HERE,os.path.join(HERE,'../../../hardware/src')]; sys.dont_write_bytecode=True
import head, proj
from pcb import *
_w=proj.write; proj.write=lambda d,n: _w(d,n,power=('VBUS','VF','V5','OUT'))
build('head','../head/loorp_charging_head.kicad_pcb',26,21,1.5,1.0,2)
t=open('../head/fp-lib-table').read(); open('../head/fp-lib-table','w').write(t.replace('  (lib (name "loorp")',''.join(f'  (lib (name "{l}")(type "KiCad")(uri "${{KICAD10_FOOTPRINT_DIR}}/{l}.pretty")(options "")(descr ""))\n' for l in ('Fuse','Package_SON'))+'  (lib (name "loorp")'))
t=open('../head/sym-lib-table').read(); open('../head/sym-lib-table','w').write(t.replace('  (lib (name "loorp")',''.join(f'  (lib (name "{l}")(type "KiCad")(uri "${{KICAD10_SYMBOL_DIR}}/{l}.kicad_symdir")(options "")(descr ""))\n' for l in ('Comparator','Diode'))+'  (lib (name "loorp")'))
