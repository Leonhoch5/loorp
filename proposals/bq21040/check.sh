# draws the sheets again, runs KiCad's rule check, prints the PDF files. Writes only in this folder.
cd "$(dirname "$0")"; . ../../hardware/env.sh; rm -f lib/loorp.kicad_symdir/*; python3 make_schematic.py
export KICAD10_SYMBOL_DIR=/opt/lt/squashfs-root/share/kicad/symbols
for n in band pack; do $K sch erc --severity-all loorp_bq21040_$n.kicad_sch -o ${TMPDIR:-/tmp}/erc_$n.txt >/dev/null; grep -E 'ERC messages' ${TMPDIR:-/tmp}/erc_$n.txt; grep -A4 -E '^\[' ${TMPDIR:-/tmp}/erc_$n.txt | head -40; $K sch export pdf loorp_bq21040_$n.kicad_sch -o loorp_bq21040_$n.pdf >/dev/null; done
