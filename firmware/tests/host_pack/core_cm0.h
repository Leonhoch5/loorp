/* stand-in for Arm's header: enough of a Cortex-M0 for pack/src/main.c on a computer */
#pragma once
#include <stdint.h>
#define __I volatile const
#define __O volatile
#define __IO volatile
typedef struct { __IO uint32_t CTRL, LOAD, VAL, CALIB; } SysTick_Type;
typedef struct { __IO uint32_t SCR; } SCB_Type;
extern SysTick_Type systick_; extern SCB_Type scb_;
#define SysTick (&systick_)
#define SCB (&scb_)
#define SCB_SCR_SLEEPDEEP_Msk 4u
uint32_t SysTick_Config(uint32_t t);
void __WFI(void);
#define NVIC_EnableIRQ(n) (void)(n)
