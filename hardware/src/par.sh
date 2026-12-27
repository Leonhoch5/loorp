# par.sh band first last rounds : builds the board, tries router starts side by side, prints the ones that work
. ../env.sh; python3 $1.py && $KP pcb.py $1 && $KP nr_io.py out ../$1/loorp_$1.kicad_pcb /tmp/loorp/geo_$1.json
seq $2 $3 | xargs -P 4 -I{} sh -c "timeout 200 python3 nroute.py /tmp/loorp/geo_$1.json /tmp/loorp/rb_{}.json {} ${4:-70} > /tmp/loorp/nr_{}.log 2>&1; echo {} \$(grep -E 'SOLVED|NOT|cannot' /tmp/loorp/nr_{}.log)"
