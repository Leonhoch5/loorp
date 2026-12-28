/* The pack's half of test_system.c: the real pack/src/main.c on made-up registers. Built as a library, so that loading it again is a restart. */
#include "stm32f030x6.h"
#include <stdbool.h>
#include <math.h>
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
#include "../core/loorp_talk.c"
void world_ms_over(void); void world_kick(void); double world_pack_volts(int ch); bool world_button(void);
static void pass(double ms_) { static double frac; frac += ms_; while (frac >= 1) { frac -= 1; world_ms_over(); if (systick_.CTRL) SysTick_Handler(); } }
static ADC_TypeDef *adc_sim(void) { static uint32_t cal; if (adc_.CR & ADC_CR_ADCAL) { adc_.CR &= ~ADC_CR_ADCAL; cal = 3; } else if (cal) { cal--; adc_.CR &= ~ADC_CR_ADEN; }
    if (adc_.CR & ADC_CR_ADDIS) adc_.CR = 0, adc_.ISR = 0; if (adc_.CR & ADC_CR_ADEN) adc_.ISR |= ADC_ISR_ADRDY; else adc_.ISR = 0;
    if (adc_.CR & ADC_CR_ADSTART) { adc_.CR &= ~ADC_CR_ADSTART; static const float C[8] = {1.5f, 7.5f, 13.5f, 28.5f, 41.5f, 55.5f, 71.5f, 239.5f}; pass((C[adc_.SMPR & 7] + 12.5) / 12000); double v = world_pack_volts(31 - __builtin_clz(adc_.CHSELR)); adc_.DR = (uint32_t)(v / 3.3 * 4095); adc_.ISR |= ADC_ISR_EOC; }
    return &adc_; }
static RCC_TypeDef *rcc_sim(void) { if (rcc_.CR & RCC_CR_PLLON) rcc_.CR |= RCC_CR_PLLRDY; if (rcc_.CSR & RCC_CSR_LSION) rcc_.CSR |= RCC_CSR_LSIRDY; if (rcc_.CFGR & RCC_CFGR_SW_PLL) rcc_.CFGR |= RCC_CFGR_SWS_PLL; return &rcc_; }
static RTC_TypeDef *rtc_sim(void) { rtc_.ISR |= RTC_ISR_ALRAWF; if (rtc_.ISR & RTC_ISR_INIT) rtc_.ISR |= RTC_ISR_INITF; return &rtc_; }
static IWDG_TypeDef *dog_sim(void) { if (iwdg_.KR == 0xAAAA || iwdg_.KR == 0xCCCC) { world_kick(); iwdg_.KR = 0; } return &iwdg_; } /* sees a write at the next look, 5 ms later at most */
static GPIO_TypeDef *gpioa_sim(void) { uint32_t w = a_.BSRR; a_.BSRR = 0; a_.ODR = (a_.ODR & ~(w >> 16)) | (w & 0xFFFF); a_.IDR = world_button() ? 0 : 1u << 7; return &a_; }
uint32_t SysTick_Config(uint32_t t) { (void)t; systick_.CTRL = 7; return 0; }
void __WFI(void) { dog_sim(); if (scb_.SCR & SCB_SCR_SLEEPDEEP_Msk) for (int i = 0; i < 1000 && !world_button(); i++) pass(1); else pass(1); }
void pack_run(void) { pack_main(); }
double pack_duty(void) { return tim_.BDTR & TIM_BDTR_MOE ? (double)tim_.CCR3 / (tim_.ARR + 1) : 0; }
int pack_step(void) { for (int i = 0; i < 6; i++) if (tim_.ARR + 1 == ARR[i]) return i; return 5; }
