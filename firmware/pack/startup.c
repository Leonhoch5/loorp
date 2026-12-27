/* the smallest start for the STM32F030F4: vectors, data, bss */
#include <stdint.h>
extern uint32_t _sdata, _edata, _sidata, _sbss, _ebss, _estack;
int main(void);
void SysTick_Handler(void);
void RTC_IRQHandler(void);
void EXTI4_15_IRQHandler(void);
static void stop(void) { for (;;) {} } /* the watchdog ends it */
void Reset_Handler(void) {
    uint32_t *s = &_sidata;
    for (uint32_t *d = &_sdata; d < &_edata;) *d++ = *s++;
    for (uint32_t *d = &_sbss; d < &_ebss;) *d++ = 0;
    main();
    stop();
}
__attribute__((section(".vec"), used)) static void (*const vec[48])(void) = {(void (*)(void))(uintptr_t)&_estack, Reset_Handler, stop, stop, 0, 0, 0, 0, 0, 0, 0, stop, 0, 0, stop, SysTick_Handler,
    [18] = RTC_IRQHandler, [23] = EXTI4_15_IRQHandler};
