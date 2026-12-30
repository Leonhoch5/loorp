# How the band learned to tell movements apart

`firmware/core/loorp_move.c` looks at 5 seconds of the motion sensor at a time and lets 12 small decision trees vote: still, walking, running, cycling, lifting, other. Twelve votes make a minute. The trees are in `loorp_move_trees.h`. These scripts made and checked them.

**The recordings are not in this repository.** They belong to other people, and one set may not be passed on.

| Recordings | Used for | People | Licence |
|---|---|---|---|
| PAMAP2, sensor on the wrist. Taken from the normalised files in `Alii-Awada/Lightweight-HART-Transformer` on GitHub. The scale was recovered from gravity: still minutes give 1.000 ± 0.008 g | lying, sitting, standing, walking, Nordic walking, stairs, running, cycling | 8 | CC BY 4.0 as far as I know, not checked again. Reiss and Stricker, 2012 |
| `vik090/fitness-tracker-ml` on GitHub, MetaMotion on the wrist, 12.5 Hz | sets of bench press, squat, row, deadlift, overhead press, and rest | 5 | no licence in the repository: used for learning only, nothing copied |
| HMP, `wchill/HMP_Dataset` on GitHub, wrist, 32 Hz, up to 1.5 g | teeth, hair, soup, stairs, phone, pouring, getting up | 16 | own research only, no redistribution |

## Results

Always **leave one person out**: the trees never saw the person they are tested on. The trees in the firmware are trained on all of them.

| | Result |
|---|---|
| 5 second windows, mean over the kinds | 90 % |
| Whole minutes: running | 13 of 13 |
| Whole minutes: cycling | 23 of 24 |
| Whole minutes: walking and Nordic walking | 63 of 63 |
| Whole minutes: lying | 27 of 27 |
| Gym, sets with 60 to 120 s of pause | 27 to 50 % of the minutes show lifting. The app joins them to one workout |
| Daily tasks taken for running, cycling or lifting | never. Combing hair looks like walking in 5 of 9 minutes |
| C program against Python | same guess in 5,958 of 5,960 windows |

`whole_days.mjs` then builds 1,500 days out of such minutes and lets the app find the workouts. **The minutes of movement are real, the pulse is made up**, and some limits of the app were tuned on the same days, so real life will be worse:

| 300 days each | Found with the right type |
|---|---|
| Run, 30 min | 300 |
| Ride, 40 min | 297, and 3 cut in two |
| Walk, 30 min | 300 |
| Strength, 15 to 45 min | 276. The missed ones are the sessions of 15 to 17 minutes |
| No workout | 0 found, correct |
| Invented workouts on all 1,500 days | 12, all walks |

## What this does not show

- No loorp has ever recorded anything. Another sensor, another strap and another arm will change the numbers.
- 8 people for sport and 5 for lifting are few. Cycling was recorded outdoors only.
- There is no rowing, swimming, ball sport, climbing or dancing in the recordings. They come out as "other", and the app shows "Workout, type not clear" when the pulse is high.
- How much battery the counting costs was not measured.

## Doing it again

Put the recordings into `data/` as the paths in `load.py` and `feat.py` say, make a folder `work/`, then `python3 units.py`, `feat.py`, `minute.py`, `session.py`, `export.py ../../core/loorp_move_trees.h`. For the comparison: `gcc -O2 -shared -fPIC -I../../core ../../core/loorp_move.c ../../core/lp0_health.c -lm -o work/move.so`, then `compare_c.py`, `whole_days.py` and `node whole_days.mjs`. Needs numpy, scipy and scikit-learn.
