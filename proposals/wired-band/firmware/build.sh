# builds the band program for the trial 2 board from a copy of ../../../firmware plus trial.patch. The original stays as it is. usage: . your Zephyr environment (ZEPHYR_BASE, SDK, ZMODS = module list), then: bash build.sh [folder]
set -e; H=$(cd "$(dirname "$0")"; pwd); W=${1:-/tmp/loorp/fwbuild}; rm -rf "$W"; mkdir -p "$W"; cp -r "$H/../../../firmware/." "$W/"
patch -s -d "$W" -p1 < "$H/trial.patch"; cp "$H/power.c" "$H/charge.c" "$H/charge.h" "$W/band/src/"
gcc -O2 -Wall -Wextra "$H/test_charge.c" "$H/charge.c" -lm -o "$W/t" && "$W/t" | tail -1
cmake -GNinja -B "$W/out" -S "$W/band" -DBOARD=loorp_band ${ZMODS:+-DZEPHYR_MODULES="$ZMODS"} > "$W/log" 2>&1 || { tail -20 "$W/log"; exit 1; }
ninja -C "$W/out" >> "$W/log" 2>&1 || { grep -E "error|warning" "$W/log" | head -20; tail -5 "$W/log"; exit 1; }
grep -E "warning:" "$W/log" | head; grep -E "FLASH|RAM" "$W/log" | tail -2; cp "$W/out/zephyr/zephyr.hex" "$H/band_trial2.hex"; sha256sum "$H/band_trial2.hex" | cut -c1-16
