# rebuild.sh: builds the band board again from the stored routing (routes.json) and checks it. Takes under a minute.
cd "$(dirname "$0")"; . ../../../hardware/env.sh; H=../../../hardware/src; B=../board/loorp_wired_band; T=/tmp/loorp/wired; mkdir -p $T
python3 wband.py; $KP build.py >/dev/null 2>&1; $KP $H/nr_io.py in $B.kicad_pcb routes.json $T/routed.kicad_pcb && $KP $H/stitch.py $T/routed.kicad_pcb post && cp $T/routed.kicad_pcb $B.kicad_pcb && $KP cell_copper.py $B.kicad_pcb && $KP $H/models.py $B.kicad_pcb
$K pcb drc $B.kicad_pcb -o $T/drc.txt --severity-all --schematic-parity >/dev/null; grep -E '^\[' $T/drc.txt | cut -c1-60 | sort | uniq -c; $KP verify.py > ../board/verify.txt
