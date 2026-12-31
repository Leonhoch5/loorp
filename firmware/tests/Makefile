# everything that can be tested without hardware: make
CF = -std=gnu11 -O2 -Wall -Wno-misleading-indentation -I../core
all:
	$(CC) $(CF) -I../band/src test_charge.c ../band/src/charge.c -lm -o t_charge && ./t_charge
	$(CC) $(CF) -Wno-unused -Ihost_sys -I../band/src test_wired.c ../band/src/charge.c -lm -o t_wired && ./t_wired
	$(CC) $(CF) test_move.c ../core/loorp_move.c ../core/lp0_core.c ../core/lp0_raw.c -lm -o t_move && ./t_move
	$(CC) $(CF) test_hrv.c ../core/lp0_health.c ../core/lp0_core.c ../core/lp0_raw.c -lm -o t_hrv && ./t_hrv
	$(CC) $(CF) test_raw.c ../core/lp0_raw.c ../core/lp0_core.c -lm -o t_raw && ./t_raw
	$(CC) $(CF) -Wno-unused-function -Ihost -I../band/src test_main.c ../core/loorp_move.c ../core/lp0_core.c ../core/lp0_health.c ../core/lp0_raw.c -lm -o t_main && ./t_main
	rm -f t_move t_charge t_wired t_hrv t_raw t_main
# LOOPØ's own tests, unchanged, on our core files. LOOPO = its firmware folder
LOOPO ?= ../../../loop0/firmware
loopo:
	rm -rf t_loopo && mkdir -p t_loopo/tests && cp -r ../core t_loopo/ && cp $(LOOPO)/tests/test_core.c $(LOOPO)/tests/test_health.c $(LOOPO)/tests/sim.h t_loopo/tests/
	cd t_loopo/tests && $(CC) -std=c11 -D_GNU_SOURCE -O2 -w -I../core test_core.c ../core/lp0_core.c ../core/lp0_raw.c ../core/lp0_health.c -lm -o c && ./c | tail -1
	cd t_loopo/tests && $(CC) -std=c11 -D_GNU_SOURCE -O2 -w -I../core test_health.c ../core/lp0_health.c ../core/lp0_core.c ../core/lp0_raw.c -lm -o h && ./h
	rm -rf t_loopo
shapes:
	$(CC) -std=gnu11 -O2 -w -I../core study_shapes.c ../core/lp0_health.c ../core/lp0_core.c ../core/lp0_raw.c -lm -o t_shapes && ./t_shapes
	rm -f t_shapes
.PHONY: all shapes loopo
