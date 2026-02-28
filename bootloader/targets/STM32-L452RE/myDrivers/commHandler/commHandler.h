/*
 * commHandler.h
 *
 *  Created on: Sep 20, 2025
 *      Author: padulab
 */

#ifndef COMMHANDLER_H_
#define COMMHANDLER_H_

#include <stdint.h>
#include <stdbool.h>

#include "main.h"

#define RXBUFFERSIZE 512


 typedef enum
{
    ERR_OK,
    ERR_GEN,
    ERR_BUSY,
    ERR_TIMEOUT
}retval_t;


extern uint8_t aRxBuffer[RXBUFFERSIZE];
extern UART_HandleTypeDef huart2;
extern uint8_t isHook;
extern uint8_t isReadyToLaunch;


void isr_uart2(UART_HandleTypeDef *huart);
void enableUart2Isr();
retval_t parseUART(void);


#endif /* COMMHANDLER_H_ */
