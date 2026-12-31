#!/bin/bash
# check.sh: every check of the boards in one go, about two minutes. Changes nothing in order/, two_boards/ or the board files. Results go to ../out
# Needs KiCad 10 (paths in ../env.sh), Python with numpy, scipy and OpenCV, poppler
set -e; cd "$(dirname "$0")"; . ../env.sh; O=../out; rm -rf $O; mkdir -p $O /tmp/loorp /tmp/loorp/order; B=../band/loorp_wired_band; H=../head/loorp_charging_head; J=../joined/loorp_joined_saw; bad=0
say(){ if [ "$1" = 0 ]; then echo "ok    $2"; else echo "FAIL  $2"; bad=1; fi; }
for x in "$B band" "$H head"; do set -- $x; $K sch erc $1.kicad_sch -o $O/erc_$2.txt --severity-error >/dev/null 2>&1 || true; n=$(grep -c '; error' $O/erc_$2.txt || true); say "$n" "$2: circuit check, $n errors"; $K sch export netlist $1.kicad_sch -o $O/$2.net >/dev/null; done
for x in "$B band --schematic-parity" "$H head --schematic-parity" "$J joined"; do set -- $x; $K pcb drc $1.kicad_pcb -o $O/drc_$2.txt --severity-all --all-track-errors $3 >/dev/null 2>&1 || true; n=$(grep -c '; error' $O/drc_$2.txt || true); u=$(grep -oE 'Found [0-9]+ unconnected' $O/drc_$2.txt | grep -oE '[0-9]+'); say $((n+u)) "$2: board check, $n errors, $u open connections, $(grep -c '; warning' $O/drc_$2.txt) warnings (explained in checks/warnings.md)"; done
$KP order.py >$O/order.log 2>&1; $KP order_joined.py >>$O/order.log 2>&1; git -C .. diff --quiet -- parts_joined.csv; say $? "parts list of the joined board = parts of band and head"
python3 - $O <<'P'; say $? "fresh export = the ordered files and the two single boards"
import sys,zipfile
O=sys.argv[1]; bad=0
for n,ref in(('joined_saw','../order'),('wired_band','../two_boards/band'),('charging_head','../two_boards/head')):
    for f in('BOM.csv','CPL.csv'):
        a,b=open(f'{O}/{n}/loorp_{n}_{f}','rb').read(),open(f'{ref}/loorp_{n}_{f}','rb').read(); print('     ',n,f,'the same' if a==b else 'DIFFERENT'); bad+=a!=b
    a,b=zipfile.ZipFile(f'{O}/{n}/loorp_{n}_gerbers.zip'),zipfile.ZipFile(f'{ref}/loorp_{n}_gerbers.zip'); keep=lambda t: [l for l in t.decode().split('\n') if not l.startswith(('G04 Created by','; DRILL file','; #@! TF.CreationDate','%TF.CreationDate','G04 #@! TF.CreationDate'))]
    d=[x for x in sorted(set(a.namelist())|set(b.namelist())) if x not in a.namelist() or x not in b.namelist() or keep(a.read(x))!=keep(b.read(x))]; print('     ',n,len(b.namelist()),'Gerber and drill files,', 'the same except for the date' if not d else f'DIFFERENT {d}'); bad+=bool(d)
sys.exit(bool(bad))
P
for x in "$B band" "$H head" "$J joined"; do set -- $x; $KP dump_pads.py $1.kicad_pcb $O/$2.json 2>/dev/null; done
python3 check_joined.py saw $O/band.net $O/head.net $O/joined.json > $O/joined_check.txt; say $? "ordered files read back: $(grep RESULT $O/joined_check.txt | tr '\n' ' ')"
python3 pair_check.py $O/band.net $O/head.net > $O/pair_check.txt; say $? "band and head together: $(tail -1 $O/pair_check.txt)"
$KP verify.py > $O/verify.txt 2>/dev/null; cmp -s $O/verify.txt ../checks/verify.txt; say $? "antenna, cell, contacts, current paths: as in checks/verify.txt"
[ $bad = 0 ] && echo "boards: pass" || { echo "boards: FAILED"; exit 1; }
