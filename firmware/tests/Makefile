# everything that can be tested without hardware: make
# DEV = folder with stm32f030x6.h, as in ../pack/Makefile
DEV ?= ../../../zephyrproject/modules/hal/stm32/stm32cube/stm32f0xx/soc
CF = -std=gnu11 -O2 -Wall -Wno-misleading-indentation -I../core
all:
	$(CC) $(CF) test_talk.c ../core/loorp_talk.c -lm -o t_talk && ./t_talk
	$(CC) $(CF) test_move.c ../core/loorp_move.c ../core/lp0_core.c ../core/lp0_raw.c -lm -o t_move && ./t_move
	$(CC) $(CF) test_hrv.c ../core/lp0_health.c ../core/lp0_core.c ../core/lp0_raw.c -lm -o t_hrv && ./t_hrv
	$(CC) $(CF) test_raw.c ../core/lp0_raw.c ../core/lp0_core.c -lm -o t_raw && ./t_raw
	$(CC) $(CF) -Wno-unused-function -Ihost -I../band/src test_main.c ../core/loorp_move.c ../core/lp0_core.c ../core/lp0_health.c ../core/lp0_raw.c -lm -o t_main && ./t_main
	@if [ -f $(DEV)/stm32f030x6.h ]; then $(CC) $(CF) -Wno-unused -DSTM32F030x6 -Ihost_pack -I$(DEV) test_pack.c ../core/loorp_talk.c -lm -o t_pack && ./t_pack; else echo 'pack program: skipped, give DEV=folder with stm32f030x6.h'; fi
	@if [ -f $(DEV)/stm32f030x6.h ]; then $(MAKE) --no-print-directory system DEV=$(DEV); fi
	rm -f t_move t_pack t_talk t_hrv t_raw t_main
# band and pack together, with faults. One case, every run: make system CASE='cell gets hot'
CASE ?=
system:
	$(CC) -std=gnu11 -O3 -w -fPIC -shared -Ihost_sys -I../core -I../band/src sys_band.c -lm -o sys_band.so
	$(CC) -std=gnu11 -O3 -w -fPIC -shared -DSTM32F030x6 -Ihost_pack -I$(DEV) sys_pack.c -lm -o sys_pack.so
	$(CC) -std=gnu11 -O3 -Wall -Wno-misleading-indentation -U_FORTIFY_SOURCE -rdynamic test_system.c -ldl -lm -o t_system
	./t_system $(if $(CASE),'$(CASE)',); e=$$?; rm -f t_system sys_band.so sys_pack.so; exit $$e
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
.PHONY: all shapes system loopo
