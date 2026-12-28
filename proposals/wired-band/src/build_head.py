"""builds the board of the charging head with the project's own board builder. Run with KiCad's python."""
import sys, os
HERE=os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path[:0]=[HERE,os.path.join(HERE,'../../../hardware/src')]; sys.dont_write_bytecode=True
import head, proj
from pcb import *
_w=proj.write; proj.write=lambda d,n: _w(d,n,power=('VBUS','V5','OUT','RET'))
build('head','../head/loorp_charging_head.kicad_pcb',22,13,1.5,1.0,2)
t=open('../head/fp-lib-table').read(); open('../head/fp-lib-table','w').write(t.replace('  (lib (name "loorp")','  (lib (name "Fuse")(type "KiCad")(uri "${KICAD10_FOOTPRINT_DIR}/Fuse.pretty")(options "")(descr ""))\n  (lib (name "loorp")'))
t=open('../head/sym-lib-table').read(); open('../head/sym-lib-table','w').write(t.replace('  (lib (name "loorp")','  (lib (name "MCU_Microchip_ATtiny")(type "KiCad")(uri "${KICAD10_SYMBOL_DIR}/MCU_Microchip_ATtiny.kicad_symdir")(options "")(descr ""))\n  (lib (name "loorp")'))
