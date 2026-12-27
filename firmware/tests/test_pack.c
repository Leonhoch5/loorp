/* The pack's real main program (pack/src/main.c) on a computer: made-up registers, cell, USB and coil, and the band's own talking code on
 * the simulated coils. What it cannot show: real timing, real registers that behave differently from their manual, heat. */
#include "stm32f030x6.h"
#include <math.h>
#include <setjmp.h>
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <sys/wait.h>
#include <unistd.h>
static ADC_TypeDef adc_; static ADC_Common_TypeDef adcc_; static RCC_TypeDef rcc_; static PWR_TypeDef pwr_; static RTC_TypeDef rtc_; static EXTI_TypeDef exti_; static GPIO_TypeDef a_, b_, f_; static TIM_TypeDef tim_; static IWDG_TypeDef iwdg_; static FLASH_TypeDef flash_; SysTick_Type systick_; SCB_Type scb_;
static ADC_TypeDef *adc_sim(void); static RCC_TypeDef *rcc_sim(void); static RTC_TypeDef *rtc_sim(void); static IWDG_TypeDef *dog_sim(void); static GPIO_TypeDef *gpioa_sim(void);
#undef ADC1
#undef ADC
#undef RCC
#undef PWR
#undef RTC
#undef EXTI
#undef GPIOA
#undef GPIOB
#undef GPIOF
#undef TIM1
#undef IWDG
#undef FLASH
#define ADC1 adc_sim()
#define ADC (&adcc_)
#define RCC rcc_sim()
#define PWR (&pwr_)
#define RTC rtc_sim()
#define EXTI (&exti_)
#define GPIOA gpioa_sim()
#define GPIOB (&b_)
#define GPIOF (&f_)
#define TIM1 (&tim_)
#define IWDG dog_sim()
#define FLASH (&flash_)
#define main pack_main
#include "../pack/src/main.c"
#undef main
#include "link_table.h"
static float pick(const float *T, int geo, float vb, float d, float l) { int di = 0, li = 0; while (di < 5 && d > T_DUTY[di + 1]) di++; while (li < 2 && l > T_LOAD[li + 1]) li++; float fd = (d - T_DUTY[di]) / (T_DUTY[di + 1] - T_DUTY[di]), fl = (l - T_LOAD[li]) / (T_LOAD[li + 1] - T_LOAD[li]), fv = (vb - 3.4f) / .8f, r = 0; if (fd < 0) fd = 0; for (int v = 0; v < 2; v++) for (int a = 0; a < 2; a++) for (int b = 0; b < 2; b++) r += (v ? fv : 1 - fv) * (a ? fd : 1 - fd) * (b ? fl : 1 - fl) * T[((geo * 2 + v) * 7 + di + a) * 4 + li + b]; return r; }
static const char *title; static double now_ms, dog_ms; static double end_ms; static jmp_buf out;
#define CHECK(c, ...) do { if (!(c)) { printf("FAIL  %s, line %d, at %.1f s: ", title, __LINE__, now_ms / 1000); printf(__VA_ARGS__); puts(""); exit(1); } } while (0)
/* world and results */
static bool there, plugged, pressed; static double cell = 3.8, temp = 28, awake_ms, asleep_ms, charge_ms, coil_ms, hot_coil_ms; static float vr, ma; static int cur = CUR_SLOW; static talk_band_t bd; static bool vref_ok; static void (*world)(void); static double next_band;
static double duty(void) { return tim_.BDTR & TIM_BDTR_MOE ? (double)tim_.CCR3 / (tim_.ARR + 1) : 0; }
static int step_(void) { for (int i = 0; i < 6; i++) if (tim_.ARR + 1 == ARR[i]) return i; return 5; }
static bool fill_(void) { return !(gpioa_sim()->MODER >> 18 & 1) || (a_.ODR >> 9 & 1); }
static void pass(double dt) { static double frac; now_ms += dt; frac += dt; CHECK(!dog_ms || now_ms - dog_ms < 2000, "the watchdog has bitten"); if (now_ms > end_ms) longjmp(out, 1);
    double d = duty(); if (d > 0) { coil_ms += dt; if (temp > 52 && d > .1) hot_coil_ms += dt; /* the short search pulses at 5 % do not count */ }
    while (frac >= 1) { frac -= 1; if (systick_.CTRL) SysTick_Handler(); if (world) world(); d = duty(); int s = step_();
        if (d > 0 && s < 5) ma = T_SWEEP[(5 + (there ? 2 : 0)) * 5 + s] * (float)(cell / 3.8); else if (d > 0 && there) { static const float lim[3] = {.051f, .021f, 0}; float l = vr > 4 ? lim[cur] : 0, vt = pick(T_VRECT, 1, (float)cell, (float)d, l); vr += (vt > vr ? .2f : .07f) * (vt - vr); ma += .4f * (pick(T_IPACK, 1, (float)cell, (float)d, l) - ma); if (vr > 4) charge_ms += lim[cur] > 0; } else { vr *= .97f; ma += .4f * ((d > 0 ? T_EMPTY[2] * (float)(d / .24) : 0) - ma); }
        if (now_ms >= next_band) { next_band = now_ms + 40; talk_in_t in = {(uint16_t)(vr * 1000), 3800, 1000, false, 3300, true, 3300}; cur = talk_band_tick(&bd, &in); } } }
static ADC_TypeDef *adc_sim(void) { static uint32_t cal; if (adc_.CR & ADC_CR_ADCAL) { adc_.CR &= ~ADC_CR_ADCAL; cal = 3; } else if (cal) { cal--; adc_.CR &= ~ADC_CR_ADEN; } /* the chip ignores ADEN just after its calibration */
    if (adc_.CR & ADC_CR_ADDIS) adc_.CR = 0, adc_.ISR = 0; if (adc_.CR & ADC_CR_ADEN) adc_.ISR |= ADC_ISR_ADRDY; else adc_.ISR = 0; /* the real flag is cleared by writing a one */
    if (adc_.CR & ADC_CR_ADSTART) { CHECK(adc_.CR & ADC_CR_ADEN, "reading from a converter that is off"); adc_.CR &= ~ADC_CR_ADSTART; static const float C[8] = {1.5f, 7.5f, 13.5f, 28.5f, 41.5f, 55.5f, 71.5f, 239.5f}; float us = (C[adc_.SMPR & 7] + 12.5f) / 12; pass(us / 1000); double v = 0; uint32_t ch = 31 - (uint32_t)__builtin_clz(adc_.CHSELR);
        if (ch == 0) v = ma * .0005; else if (ch == 1) v = cell / 2; else if (ch == 2) v = plugged ? 2.5 : 0; else if (ch == 16) { CHECK(us >= 17 && (adcc_.CCR & ADC_CCR_TSEN), "thermometer read too fast"); v = 1.43 - (temp - 25) * .0043; } else if (ch == 17) { CHECK(us >= 4 && (adcc_.CCR & ADC_CCR_VREFEN), "reference read too fast"); v = 1.23; } adc_.DR = (uint32_t)(v / 3.3 * 4095); adc_.ISR |= ADC_ISR_EOC; }
    return &adc_; }
static RCC_TypeDef *rcc_sim(void) { if (rcc_.CR & RCC_CR_PLLON) rcc_.CR |= RCC_CR_PLLRDY; if (rcc_.CSR & RCC_CSR_LSION) rcc_.CSR |= RCC_CSR_LSIRDY; if (rcc_.CFGR & RCC_CFGR_SW_PLL) rcc_.CFGR |= RCC_CFGR_SWS_PLL; return &rcc_; }
static RTC_TypeDef *rtc_sim(void) { rtc_.ISR |= RTC_ISR_ALRAWF; if (rtc_.ISR & RTC_ISR_INIT) rtc_.ISR |= RTC_ISR_INITF; return &rtc_; }
static IWDG_TypeDef *dog_sim(void) { if (iwdg_.KR == 0xAAAA || iwdg_.KR == 0xCCCC) dog_ms = now_ms; return &iwdg_; }
static GPIO_TypeDef *gpioa_sim(void) { uint32_t w = a_.BSRR; a_.BSRR = 0; a_.ODR = (a_.ODR & ~(w >> 16)) | (w & 0xFFFF); a_.IDR = pressed ? 0 : 1u << 7; return &a_; }
uint32_t SysTick_Config(uint32_t t) { (void)t; systick_.CTRL = 7; return 0; }
void __WFI(void) { dog_sim(); if (scb_.SCR & SCB_SCR_SLEEPDEEP_Msk) { CHECK(!duty(), "asleep with the coil on"); CHECK(!(adc_.CR & ADC_CR_ADEN), "asleep with the converter on"); asleep_ms += 1000; dog_ms = now_ms; pass(1000); } else { awake_ms += 1; pass(1); } }
static void go_(double s) { end_ms = now_ms + s * 1000; if (!setjmp(out)) { if (now_ms < 1) pack_main(); else CHECK(0, "one run per case"); } }
/* cases */
static void w_day(void) { there = now_ms > 5000 && now_ms < 900000; }
static void c_day(void) { world = w_day; go_(1200); CHECK(charge_ms > 750000 /* the dips of the talk cost an eighth */, "charged for %.0f s only", charge_ms / 1000); CHECK(asleep_ms > 250000, "sleeps for %.0f s only", asleep_ms / 1000); }
static double first_light; static void w_usb(void) { plugged = now_ms > 30000; if (plugged && !first_light && (gpioa_sim()->ODR >> 3 & 15)) first_light = now_ms - 30000; }
static void c_usb(void) { world = w_usb; go_(60); CHECK(first_light && first_light < 3000, "lights %.1f s after plugging in", first_light / 1000); CHECK(fill_(), "charger off at 28 degrees"); }
static void w_hot(void) { there = now_ms > 5000; temp = now_ms < 60000 ? 30 : now_ms < 120000 ? 30 + (now_ms - 60000) / 2000 : 60; }
static void c_hot(void) { world = w_hot; go_(1800); CHECK(charge_ms > 60000, "must charge while cool"); CHECK(hot_coil_ms < 6000, "coil on for %.1f s above 52 degrees", hot_coil_ms / 1000); }
static int seen; static void w_cells(void) { plugged = true; temp = now_ms < 20000 ? 28 : now_ms < 60000 ? 44 : now_ms < 100000 ? 28 : -5; if (fabs(now_ms - 18000) < 1 && fill_()) seen |= 1; if (fabs(now_ms - 55000) < 1 && !fill_()) seen |= 2; if (fabs(now_ms - 95000) < 1 && fill_()) seen |= 4; if (fabs(now_ms - 135000) < 1 && !fill_()) seen |= 8; }
static void c_cells(void) { world = w_cells; go_(140); CHECK(seen == 15, "charger switch: %x", seen); }
static void w_empty(void) { there = now_ms > 5000; cell = now_ms < 60000 ? 3.6 : 3.6 - (now_ms - 60000) / 100000; if (cell < 3.0) cell = 3.0; }
static double low_; static void w_empty2(void) { w_empty(); if (cell < 3.12 && duty() > 0) low_++; }
static void c_empty(void) { world = w_empty2; go_(300); CHECK(low_ < 1500, "coil on for %.0f ms below 3.12 V", low_); }
static void w_long(void) { there = now_ms > 5000; }
static void c_long(void) { world = w_long; go_(14 * 3600); CHECK(charge_ms < 8.2 * 3600e3, "charged without end: %.1f h", charge_ms / 3600e3); CHECK(charge_ms > 6.5 * 3600e3 /* 8 h less the dips */, "%.1f h", charge_ms / 3600e3); }
static struct { const char *n; void (*f)(void); } L[] = {{"band on for 15 minutes, then off", c_day}, {"USB plugged in while asleep", c_usb}, {"pack gets hot", c_hot}, {"own cell: warm and cold", c_cells}, {"pack runs empty", c_empty}, {"band that is never full", c_long}};
int main(void) { uint16_t *cal = mmap((void *)0x1FFFF000, 4096, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS | MAP_FIXED_NOREPLACE, -1, 0); if (cal == MAP_FAILED) { puts("pack: cannot map the factory values here, skipped"); return 0; } cal[0x7B8 / 2] = (uint16_t)((1.43 - 5 * .0043) / 3.3 * 4095); cal[0x7BA / 2] = (uint16_t)(1.23 / 3.3 * 4095); int bad = 0;
    for (unsigned i = 0; i < sizeof L / sizeof *L; i++) { fflush(stdout); pid_t p = fork(); if (!p) { title = L[i].n; L[i].f(); printf("ok    %s\n", title); fflush(stdout); _exit(0); } int st; waitpid(p, &st, 0); if (st) { bad++; if (!WIFEXITED(st)) printf("CRASH %s\n", L[i].n); } } printf(bad ? "pack program: %d FAILED\n" : "pack program: pass\n", bad); return bad != 0; }
