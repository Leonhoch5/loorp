/* loorp power pack: STM32F030F4P6 at 48 MHz. The thinking is in core/loorp_talk.c, this file only moves pins.
 * PA10 TIM1_CH3  -> C8 -> gate of Q1 (P channel), active low      PB1 TIM1_CH3N -> gate of Q2 (N channel), active high
 * PA0 supply current of the coil over 0.5 ohm   PA1 cell / 2   PA2 USB / 2   PA3..PA6 lights   PA7 button, low = pressed
 * PA9 open drain: low = the charger for the pack's own cell is off (CE of the TP4056)
 * PF0 CHRG, PF1 STDBY of the TP4056, low = active */
#include "../../core/loorp_talk.h"
#include "stm32f030x6.h"
static volatile uint32_t ms;
void SysTick_Handler(void) { ms++; }
static const uint16_t ARR[6] = PACK_ARR;
static void coil(uint16_t permille, uint8_t step) {
    if (!permille) {
        TIM1->BDTR &= ~TIM_BDTR_MOE; /* both transistors off: idle states below */
        return;
    }
    TIM1->ARR = ARR[step] - 1u;
    TIM1->CCR3 = (uint32_t)ARR[step] * permille / 1000u;
    TIM1->BDTR |= TIM_BDTR_MOE;
}
static uint16_t adc(uint32_t ch) {
    ADC1->CHSELR = 1u << ch;
    ADC1->CR |= ADC_CR_ADSTART;
    while (!(ADC1->ISR & ADC_ISR_EOC)) {}
    return (uint16_t)ADC1->DR;
}
static uint16_t vdd = 3300;
static uint32_t mv(uint32_t ch) { return (uint32_t)adc(ch) * vdd / 4095u; }
/* The processor's own thermometer, 0.1 degrees. ST gives a calibration at 30 degrees and 4.3 mV per degree; the result can be off by
 * about 5, so the limits below keep that distance. It sits on the board between coil and cell */
#define HOT_COIL 500   /* stop feeding the band */
#define HOT_CHARGE 400 /* stop filling the pack's own cell, which may not be charged above 45 */
#define COLD_CHARGE 50
static int board_temp(void) {
    ADC1->SMPR = 7; /* 239.5 clocks = 20 us, the sensor needs 4 to 17 */
    int32_t raw = adc(16);
    ADC1->SMPR = 5;
    int32_t mv30 = *(const uint16_t *)0x1FFFF7B8u * 3300 / 4095, now = raw * vdd / 4095;
    return (int)(300 + (mv30 - now) * 100 / 43);
}
static void clock_on(void) {
    FLASH->ACR = FLASH_ACR_PRFTBE | FLASH_ACR_LATENCY;
    RCC->CFGR = RCC_CFGR_PLLMUL12; /* 8 MHz / 2 * 12 = 48 MHz */
    RCC->CR |= RCC_CR_PLLON;
    while (!(RCC->CR & RCC_CR_PLLRDY)) {}
    RCC->CFGR |= RCC_CFGR_SW_PLL;
    while ((RCC->CFGR & RCC_CFGR_SWS) != RCC_CFGR_SWS_PLL) {}
}
/* Sleep: about 30 uA instead of 8 mA, most of it in the two dividers. The clock chip wakes it every second, the button at once */
void RTC_IRQHandler(void) {
    RTC->ISR &= ~RTC_ISR_ALRAF;
    EXTI->PR = 1u << 17;
}
void EXTI4_15_IRQHandler(void) { EXTI->PR = 1u << 7; }
static void rtc_on(void) {
    RCC->APB1ENR |= RCC_APB1ENR_PWREN;
    PWR->CR |= PWR_CR_DBP;
    RCC->CSR |= RCC_CSR_LSION;
    while (!(RCC->CSR & RCC_CSR_LSIRDY)) {}
    RCC->BDCR |= RCC_BDCR_RTCSEL_1 | RCC_BDCR_RTCEN;
    RTC->WPR = 0xCA;
    RTC->WPR = 0x53;
    RTC->CR = 0;
    while (!(RTC->ISR & RTC_ISR_ALRAWF)) {}
    RTC->ALRMAR = RTC_ALRMAR_MSK1 | RTC_ALRMAR_MSK2 | RTC_ALRMAR_MSK3 | RTC_ALRMAR_MSK4; /* every second */
    RTC->ISR |= RTC_ISR_INIT;
    while (!(RTC->ISR & RTC_ISR_INITF)) {}
    RTC->PRER = 311;
    RTC->PRER |= 127u << 16;
    RTC->ISR &= ~RTC_ISR_INIT;
    RTC->CR = RTC_CR_ALRAE | RTC_CR_ALRAIE;
    EXTI->IMR |= 1u << 17 | 1u << 7;
    EXTI->RTSR |= 1u << 17;
    EXTI->FTSR |= 1u << 7;
    NVIC_EnableIRQ(RTC_IRQn);
    NVIC_EnableIRQ(EXTI4_15_IRQn);
}
static void adc_on(void) {
    ADC->CCR = ADC_CCR_VREFEN | ADC_CCR_TSEN;
    /* the chip ignores ADEN for a few clocks after its calibration, so ask until it answers. If it never does, the watchdog ends it */
    while (!(ADC1->ISR & ADC_ISR_ADRDY))
        ADC1->CR |= ADC_CR_ADEN;
}
static void adc_off(void) {
    ADC1->CR |= ADC_CR_ADDIS;
    while (ADC1->CR & ADC_CR_ADEN) {}
    ADC1->ISR = ADC_ISR_ADRDY;
    ADC->CCR = 0;
}
static void nap(void) {
    adc_off();
    SysTick->CTRL = 0;
    PWR->CR = (PWR->CR & ~PWR_CR_PDDS) | PWR_CR_LPDS | PWR_CR_CWUF;
    SCB->SCR |= SCB_SCR_SLEEPDEEP_Msk;
    __WFI();
    SCB->SCR &= ~SCB_SCR_SLEEPDEEP_Msk;
    clock_on();
    SysTick_Config(48000);
    adc_on();
}
static void init(void) {
    IWDG->KR = 0x5555; /* a hang ends after 2 s: reset, and all pins let go */
    IWDG->PR = 3;
    IWDG->RLR = 2500;
    IWDG->KR = 0xCCCC;
    clock_on();
    SysTick_Config(48000);
    RCC->AHBENR |= RCC_AHBENR_GPIOAEN | RCC_AHBENR_GPIOBEN | RCC_AHBENR_GPIOFEN;
    RCC->APB2ENR |= RCC_APB2ENR_TIM1EN | RCC_APB2ENR_ADC1EN;
    /* timer first, pins last: the gates never see a wrong level */
    TIM1->CCMR2 = 6u << TIM_CCMR2_OC3M_Pos | TIM_CCMR2_OC3PE;
    TIM1->CCER = TIM_CCER_CC3E | TIM_CCER_CC3P | TIM_CCER_CC3NE; /* CH3 low = on, CH3N high = on */
    TIM1->CR2 = TIM_CR2_OIS3; /* idle: PA10 high (Q1 off), PB1 low (Q2 off) */
    TIM1->BDTR = TIM_BDTR_OSSI | TIM_BDTR_OSSR | 14u; /* 0.3 us between the two */
    TIM1->ARR = ARR[5] - 1u;
    TIM1->CR1 = TIM_CR1_ARPE | TIM_CR1_CEN;
    TIM1->EGR = TIM_EGR_UG;
    GPIOA->AFR[1] |= 2u << 8;  /* PA10 AF2 */
    GPIOB->AFR[0] |= 2u << 4;  /* PB1 AF2 */
    GPIOB->MODER |= 2u << 2;
    GPIOA->BSRR = 1u << 9; /* charger on: R19 and R20 pull the line up, we only pull it down */
    GPIOA->OTYPER |= 1u << 9;
    GPIOA->PUPDR |= 1u << 14; /* button */
    GPIOA->MODER |= 3u | 3u << 2 | 3u << 4 | 1u << 6 | 1u << 8 | 1u << 10 | 1u << 12 | 1u << 18 | 2u << 20;
    GPIOF->PUPDR = 1u | 1u << 2;
    ADC1->CR = ADC_CR_ADCAL;
    while (ADC1->CR & ADC_CR_ADCAL) {}
    ADC1->CFGR2 = ADC_CFGR2_CKMODE_1; /* 12 MHz */
    ADC1->SMPR = 5;                   /* 55.5 clocks: 5.7 us a reading. The reference needs 4 */
    adc_on();
    rtc_on();
}
static uint8_t level(uint32_t cell) { return cell > 4000 ? 4 : cell > 3850 ? 3 : cell > 3720 ? 2 : cell > 3500 ? 1 : 0; }
static void lights(uint8_t bits) { GPIOA->BSRR = (uint32_t)(bits & 15u) << 3 | (uint32_t)(~bits & 15u) << 19; }
int main(void) {
    init();
    static talk_pack_t p;
    talk_pack_init(&p);
    uint32_t next = ms / 5 * 5, cell = 3800, loaded = 3800, show = 3000, held = 0;
    bool usb = false, fill = true, fresh = false;
    int warm = 250;
    for (;;) {
        bool still = p.state == PK_REST || p.state == PK_FULL || p.state == PK_BLOCK || p.state == PK_EMPTY;
        if (still && !p.duty && !usb && !show && !held && p.in_state > 100) {
            lights(0);
            nap();
            IWDG->KR = 0xAAAA;
            talk_pack_slept(&p, 995);
            next = ms / 5 * 5; /* the round numbers below count on steps of 5 */
            fresh = true;
        }
        /* 5 ms of coil current. 16 bits of sum are plenty */
        uint32_t sum = 0, n = 0;
        while ((int32_t)(ms - next) < 0) {
            sum += adc(0);
            n++;
            if (!p.duty) /* nothing to measure: sleep until the next millisecond */
                __WFI();
        }
        next += 5;
        float ma = n ? (float)sum / (float)n * (float)vdd / 4095.0f / 0.5f : 0;
        if (next % 100 == 0 || fresh) { /* also after every nap: awake it is only for 5 ms then */
            fresh = false;
            vdd = (uint16_t)(3300u * *(const uint16_t *)0x1FFFF7BAu / adc(17)); /* factory value of the reference */
            uint32_t c = mv(1) * 2;
            if (!p.duty) /* the lights go by the cell at rest */
                cell = (cell * 3 + c) / 4;
            loaded = p.duty ? (loaded * 7 + c) / 8 : cell;
            usb = mv(2) * 2 > 4300;
            warm += (board_temp() - warm) / 4;
            if (warm > HOT_COIL)
                talk_pack_hot(&p);
            fill = fill ? warm < HOT_CHARGE && warm > COLD_CHARGE : warm < HOT_CHARGE - 50 && warm > COLD_CHARGE + 30;
            GPIOA->BSRR = fill ? 1u << 9 : 1u << 25;
        }
        bool press = !(GPIOA->IDR & 1u << 7);
        held = press ? held + 5 : 0;
        bool poke = held == 30;
        if (poke)
            show = 3000;
        talk_pack_tick(&p, ma, (uint16_t)(p.state == PK_PING ? cell : loaded), poke);
        coil(p.duty, p.step);
        show = show > 5 ? show - 5 : 0;
        uint8_t lv = level(cell), on = 0;
        bool blink = next / 500 & 1;
        if (usb) /* filling from USB: the next light blinks, all four when full */
            on = !(GPIOF->IDR & 2u) ? 15 : (uint8_t)((1u << lv) - 1u) | (blink && lv < 4 ? 1u << lv : 0);
        else if (p.state == PK_RUN) /* one light runs along while the band charges */
            on = (uint8_t)(1u << (next / 250 & 3));
        else if (p.state == PK_EMPTY || p.state == PK_FAULT)
            on = next / 125 & 1 && p.in_state < 5000 ? 1 : 0;
        if (usb && !fill) /* too hot or too cold to fill it: only the last light blinks */
            on = blink ? 8 : 0;
        if (show && !usb)
            on = lv ? (uint8_t)((1u << lv) - 1u) : blink;
        /* a quarter of the time is bright enough */
        lights(next % 20 < 5 || usb ? on : 0);
        IWDG->KR = 0xAAAA;
    }
}
