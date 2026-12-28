# builds the head again from the stored routing (head_routes.json) and checks it
cd "$(dirname "$0")"; . ../../../hardware/env.sh; H=../../../hardware/src; B=../head/loorp_charging_head; T=/tmp/loorp/head; mkdir -p $T
python3 head.py; $KP build_head.py >/dev/null 2>&1; $KP $H/nr_io.py in $B.kicad_pcb head_routes.json $T/routed.kicad_pcb && $KP $H/stitch.py $T/routed.kicad_pcb post && cp $T/routed.kicad_pcb $B.kicad_pcb && $KP $H/models.py $B.kicad_pcb
$K pcb drc $B.kicad_pcb -o /tmp/loorp/wired/drch.txt --severity-all --schematic-parity --all-track-errors | tail -3; grep -E '^\[' /tmp/loorp/wired/drch.txt | cut -c1-60 | sort | uniq -c
