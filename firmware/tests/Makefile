# everything that can be tested without hardware: make
CF = -std=gnu11 -O2 -Wall -Wno-misleading-indentation -I../core
all:
	$(CC) $(CF) test_talk.c ../core/loorp_talk.c -lm -o t_talk && ./t_talk
	$(CC) $(CF) test_hrv.c ../core/lp0_health.c ../core/lp0_core.c ../core/lp0_raw.c -lm -o t_hrv && ./t_hrv
	$(CC) $(CF) test_raw.c ../core/lp0_raw.c ../core/lp0_core.c -lm -o t_raw && ./t_raw
	rm -f t_talk t_hrv t_raw
