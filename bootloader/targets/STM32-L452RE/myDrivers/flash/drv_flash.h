#ifndef DRV_FLASH_H
#define DRV_FLASH_H

#include <stdint.h>
#include "stm32l4xx_hal.h"

HAL_StatusTypeDef flash_erase(uint32_t start_addr, uint16_t length);
HAL_StatusTypeDef flash_programAndVerify(const uint8_t* buffer, uint32_t addr, uint16_t len);
void flash_read(uint8_t* buffer, uint32_t addr , uint16_t len);
void flash_init();

#endif /*DRV_FLASH_H*/

