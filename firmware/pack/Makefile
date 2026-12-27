# CROSS = compiler prefix, CMSIS = Arm's CMSIS/Core/Include, DEV = folder with stm32f030x6.h (both come with Zephyr's modules)
CROSS ?= arm-none-eabi-
CMSIS ?= ../../../zephyrproject/modules/hal/cmsis_6/CMSIS/Core/Include
DEV ?= ../../../zephyrproject/modules/hal/stm32/stm32cube/stm32f0xx/soc
CF = -mcpu=cortex-m0 -mthumb -Os -std=c11 -Wall -Wextra -ffunction-sections -fdata-sections -ffreestanding -I$(CMSIS) -I$(DEV) -DSTM32F030x6
all: pack.elf
pack.elf: src/main.c startup.c ../core/loorp_talk.c ../core/loorp_talk.h stm32f030f4.ld
	$(CROSS)gcc $(CF) src/main.c startup.c ../core/loorp_talk.c -o $@ -nostartfiles -Wl,--gc-sections -T stm32f030f4.ld -lc -lgcc
	$(CROSS)objcopy -O ihex $@ pack.hex
	$(CROSS)size $@
clean:
	rm -f pack.elf pack.hex
