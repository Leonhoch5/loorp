# everything that can be tested without hardware: make
# DEV = folder with stm32f030x6.h, as in ../pack/Makefile
DEV ?= ../../../zephyrproject/modules/hal/stm32/stm32cube/stm32f0xx/soc
CF = -std=gnu11 -O2 -Wall -Wno-misleading-indentation -I../core
all:
	$(CC) $(CF) test_talk.c ../core/loorp_talk.c -lm -o t_talk && ./t_talk
	$(CC) $(CF) test_hrv.c ../core/lp0_health.c ../core/lp0_core.c ../core/lp0_raw.c -lm -o t_hrv && ./t_hrv
	$(CC) $(CF) test_raw.c ../core/lp0_raw.c ../core/lp0_core.c -lm -o t_raw && ./t_raw
	$(CC) $(CF) -Wno-unused-function -Ihost -I../band/src test_main.c ../core/lp0_core.c ../core/lp0_health.c ../core/lp0_raw.c -lm -o t_main && ./t_main
	@if [ -f $(DEV)/stm32f030x6.h ]; then $(CC) $(CF) -Wno-unused -DSTM32F030x6 -Ihost_pack -I$(DEV) test_pack.c ../core/loorp_talk.c -lm -o t_pack && ./t_pack; else echo 'pack program: skipped, give DEV=folder with stm32f030x6.h'; fi
	rm -f t_pack t_talk t_hrv t_raw t_main
shapes:
	$(CC) -std=gnu11 -O2 -w -I../core study_shapes.c ../core/lp0_health.c ../core/lp0_core.c ../core/lp0_raw.c -lm -o t_shapes && ./t_shapes
	rm -f t_shapes
.PHONY: all shapes
