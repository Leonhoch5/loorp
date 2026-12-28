# all_checks.sh: every check of the release in one go, from the board files as they are. Takes about three minutes. Reports go to /tmp/loorp/wired, the summary to the screen.
cd "$(dirname "$0")"; . ../../../hardware/env.sh; T=/tmp/loorp/wired; A=/tmp/loorp/all2; mkdir -p $T /tmp/loorp; B=../board/loorp_wired_band; H=../head/loorp_charging_head
c(){ grep -E '^\[' "$1" | cut -d: -f1 | sort | uniq -c | tr '\n' ' '; echo; }
echo "== circuit check (ERC)"; $K sch erc $B.kicad_sch -o $T/erc.txt --severity-all >/dev/null; c $T/erc.txt; $K sch erc $H.kicad_sch -o $T/erch.txt --severity-all >/dev/null; c $T/erch.txt; echo "errors: $(grep -c '; error' $T/erc.txt) band, $(grep -c '; error' $T/erch.txt) head"
echo "== board check (DRC) with the circuit compared"; for x in "$B drc" "$H drch"; do set -- $x; $K pcb drc $1.kicad_pcb -o $T/$2.txt --severity-all --schematic-parity --all-track-errors | grep Found; c $T/$2.txt; echo "errors: $(grep -c '; error' $T/$2.txt)"; done
echo "== the same with the switched-off checks on (in a copy)"; rm -rf $A; mkdir -p $A; cp -r ../board $A/loorp_wired_band; cp -r ../head $A/loorp_charging_head
for x in "loorp_wired_band all_board" "loorp_charging_head all_head"; do set -- $x; sed -i -E 's/"(silk_[a-z_]+|text_[a-z]+|track_not_centered_on_via|missing_courtyard|lib_footprint_mismatch|nonmirrored_text_on_back_layer|footprint_type_mismatch)": "ignore"/"\1": "warning"/' $A/$1/$1.kicad_pro; $K pcb drc $A/$1/$1.kicad_pcb -o $T/$2.txt --severity-all | grep Found; c $T/$2.txt; done
$KP body_gaps.py $B.kicad_pcb 600 >/tmp/loorp/gb.txt 2>/dev/null; $KP body_gaps.py $H.kicad_pcb 600 >/tmp/loorp/gh.txt 2>/dev/null; $KP spacing.py $B.kicad_pcb >/tmp/loorp/sb.txt 2>/dev/null; $KP spacing.py $H.kicad_pcb >/tmp/loorp/sh.txt 2>/dev/null
echo "== distance to the board edge"; $KP edge_gap.py $B.kicad_pcb 2>/dev/null; $KP edge_gap.py $H.kicad_pcb 2>/dev/null
echo "== warnings, sorted"; python3 warning_list.py $T /tmp/loorp/gb.txt /tmp/loorp/gh.txt
