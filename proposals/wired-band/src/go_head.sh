# go_head.sh: list -> schematic -> board -> route -> rule check of the charging head. No manufacturing files.
cd "$(dirname "$0")"; . ../../../hardware/env.sh; H=../../../hardware/src; B=../head/loorp_charging_head; T=/tmp/loorp/head; mkdir -p $T
python3 head.py && $KP build_head.py && $KP $H/nr_io.py out $B.kicad_pcb $T/geo.json || exit 1
for s in 1 2 3 4 5 6; do python3 route.py $T/geo.json $T/routes.json $s 200 | tee $T/nr.log | grep -v ^round; grep -q SOLVED $T/nr.log && break; done; grep -q SOLVED $T/nr.log || exit 1
python3 mergevias.py $T/routes.json && $KP $H/nr_io.py in $B.kicad_pcb $T/routes.json $T/routed.kicad_pcb && $KP $H/stitch.py $T/routed.kicad_pcb post && cp $T/routed.kicad_pcb $B.kicad_pcb && $KP $H/models.py $B.kicad_pcb
$K pcb drc $B.kicad_pcb -o $T/drc.txt --severity-all --schematic-parity >/dev/null; grep -E '^\[' $T/drc.txt | cut -c1-60 | sort | uniq -c
