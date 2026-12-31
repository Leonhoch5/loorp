#!/bin/sh
# Builds the band program and writes ready-to-flash/. Needs Zephyr 4 with its SDK (ZEPHYR_BASE; module list in ZMODS unless west is set up), cmake and ninja.
#   sh build.sh              band.hex, the normal start
#   sh build.sh my_key.pem   also band_with_update.hex and band_update.bin, signed with your key (see keys/README.md)
set -e
H=$(cd "$(dirname "$0")" && pwd); O=$H/ready-to-flash; W=$(mktemp -d); trap 'rm -rf "$W"' EXIT; KEY=${1:+$(cd "$(dirname "$1")" && pwd)/$(basename "$1")}
go() { # folder, then what cmake needs
  d=$1; shift; { cmake -GNinja -B "$d" -DBOARD=loorp_band ${ZMODS:+"-DZEPHYR_MODULES=$ZMODS"} "$@" && ninja -C "$d"; } > "$d.log" 2>&1 || { grep -E "error|Error" "$d.log" | head -20; tail -5 "$d.log"; exit 1; }
}
go "$W/plain" -S "$H/band"; grep -E "FLASH:|RAM:" "$W/plain.log" | tail -2; cp "$W/plain/zephyr/zephyr.hex" "$O/band.hex"
if [ -n "$KEY" ]; then
  go "$W/sys" -S "$ZEPHYR_BASE/share/sysbuild" "-DAPP_DIR=$H/band" "-DBOARD_ROOT=$H" "-DSB_CONFIG_BOOT_SIGNATURE_KEY_FILE=\"$KEY\""
  python3 "$ZEPHYR_BASE/scripts/build/mergehex.py" -o "$O/band_with_update.hex" "$W/sys/mcuboot/zephyr/zephyr.hex" "$W/sys/band/zephyr/zephyr.signed.hex"; cp "$W/sys/band/zephyr/zephyr.signed.bin" "$O/band_update.bin"
else rm -f "$O/band_with_update.hex" "$O/band_update.bin"; fi # never leave files of an older program beside the new one
cd "$O"; sha256sum band*.hex $(ls band_update.bin 2>/dev/null) > SHA256SUMS.txt; cat SHA256SUMS.txt
