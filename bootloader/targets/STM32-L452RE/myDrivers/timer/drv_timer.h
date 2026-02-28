/*
 * drv_timer.h
 *
 *  Created on: Oct 1, 2025
 *      Author: padulab
 */

#ifndef DRV_TIMER_H_
#define DRV_TIMER_H_

#include <stdint.h>

typedef uint32_t Timer_t;             // ms

void ResetTimer(Timer_t* Timer);
uint32_t GetTime(Timer_t Timer);


#endif /* DRV_TIMER_H_ */
