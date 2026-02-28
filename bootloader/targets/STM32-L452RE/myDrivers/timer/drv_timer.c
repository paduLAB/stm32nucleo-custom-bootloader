/*
 * drv_timer.c
 *
 *  Created on: Oct 1, 2025
 *      Author: padulab
 */

#include "drv_timer.h"


static volatile uint32_t SysTime = 0;

// ----------------------------------------------------------------------------
void ResetTimer(Timer_t *Timer)
{
	*Timer = SysTime;
}

// ----------------------------------------------------------------------------
// Returns the time in ms passed since the last reset of Timer

uint32_t GetTime(Timer_t Timer)
{
	return (SysTime - Timer);
}

void HAL_IncTick(void)
{
	SysTime++;
}
