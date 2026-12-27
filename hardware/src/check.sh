. /home/claude/loorp/hardware/env.sh; $K pcb drc $1 -o /tmp/loorp/drc.txt --severity-error ${2} ; grep -E '^\[' /tmp/loorp/drc.txt | cut -c1-90| sort | uniq -c
