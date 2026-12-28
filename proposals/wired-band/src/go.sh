# go.sh [first seed] [tries]: list -> schematic -> board -> route -> ground vias -> rule check. Writes only in ../board and /tmp. No manufacturing files.
cd "$(dirname "$0")"; . ../../../hardware/env.sh; H=../../../hardware/src; B=../board/loorp_wired_band; T=/tmp/loorp/wired; mkdir -p $T
python3 wband.py && $KP build.py && $KP $H/nr_io.py out $B.kicad_pcb $T/geo.json || exit 1
for s in $(seq ${1:-1} $((${1:-1}+${2:-4}-1))); do python3 route.py $T/geo.json $T/routes.json $s 240 | tee $T/nr.log | grep -v ^round; grep -q SOLVED $T/nr.log && break; done; grep -q SOLVED $T/nr.log || { tail -3 $T/nr.log; exit 1; }
python3 mergevias.py $T/routes.json && $KP $H/nr_io.py in $B.kicad_pcb $T/routes.json $T/routed.kicad_pcb && $KP $H/stitch.py $T/routed.kicad_pcb post && cp $T/routed.kicad_pcb $B.kicad_pcb && $KP cell_copper.py $B.kicad_pcb && $KP $H/models.py $B.kicad_pcb
$K pcb drc $B.kicad_pcb -o $T/drc.txt --severity-all --schematic-parity >/dev/null; grep -E '^\[' $T/drc.txt | cut -c1-60 | sort | uniq -c
