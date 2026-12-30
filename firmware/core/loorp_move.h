/* What kind of movement? Every 5 s of the motion sensor give one guess, 12 guesses give a minute. loorp only, not in LOOPØ.
 * The rules (loorp_move_trees.h) were learned from wrist recordings of other people with other sensors, see tests/move/README.md.
 * Never tried with this band. No use of the pulse here: the app looks at both. */
#pragma once
#include <stdbool.h>
#include <stdint.h>
enum { MOVE_UNKNOWN, MOVE_STILL, MOVE_OTHER, MOVE_WALK, MOVE_RUN, MOVE_CYCLE, MOVE_LIFT }; /* 0: older program, or no motion sensor. 3 bits */
#define MOVE_KINDS 6     /* as the trees count: still, other, walk, run, cycle, lift */
#define MOVE_N 125       /* readings in 5 s */
#define MOVE_SLOW 50     /* 10 s at 5 a second */
#define MOVE_FEATURES 13
typedef struct {
    int16_t a[MOVE_N][3];    /* 1/4096 g */
    float slow[MOVE_SLOW][3], last[3];
    int n, slows;
    bool have_last;
    uint8_t votes[MOVE_KINDS];
    float dyn; /* sum over the minute */
} move_t;
bool move_push(move_t *m, float x_g, float y_g, float z_g, int *kind); /* 25 Hz. True every 5 s, with a guess 0 .. 5 */
void move_features(move_t *m, float f[MOVE_FEATURES]);                /* for the tests: the numbers behind the guess */
int move_guess(const float f[MOVE_FEATURES]);
/* Ends the minute. The kind (3 bits) and the strength of the movement (4 bits), for the free upper bits of `steps` in a stored minute:
 * bits 0 to 8 steps, 9 to 11 kind, 12 to 15 strength */
uint16_t move_minute(move_t *m, uint32_t steps, bool alive);
#define MOVE_STEPS(s) ((uint16_t)((s) & 511))
