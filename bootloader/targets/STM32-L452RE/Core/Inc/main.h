/* USER CODE BEGIN Header */
/**
  ******************************************************************************
  * @file           : main.h
  * @brief          : Header for main.c file.
  *                   This file contains the common defines of the application.
  ******************************************************************************
  * @attention
  *
  * Copyright (c) 2025 STMicroelectronics.
  * All rights reserved.
  *
  * This software is licensed under terms that can be found in the LICENSE file
  * in the root directory of this software component.
  * If no LICENSE file comes with this software, it is provided AS-IS.
  *
  ******************************************************************************
  */
/* USER CODE END Header */

/* Define to prevent recursive inclusion -------------------------------------*/
#ifndef __MAIN_H
#define __MAIN_H

#ifdef __cplusplus
extern "C" {
#endif

/* Includes ------------------------------------------------------------------*/
#include "stm32l4xx_hal.h"

/* Private includes ----------------------------------------------------------*/
/* USER CODE BEGIN Includes */
#define USER_APPLICATION_HEADER			(uint32_t)0x08010000
#define USER_APPLICATION_START_ADDRESS	(uint32_t)(USER_APPLICATION_HEADER + 32)

#define FW_MAGIC        0xDEADBEEF
#define FW_HEADER_SIZE  32
#define SIG_RESERVED_SIZE 128 // spazio futuro per firma ECDSA
#define MAX_FW_SIZE 0x4000 //TODO verificare
/* USER CODE END Includes */

/* Exported types ------------------------------------------------------------*/
/* USER CODE BEGIN ET */
typedef struct __attribute__((packed, aligned(4)))
{
    uint32_t magic;        	 // 0x00
    uint8_t  version_major;  // 0x04
    uint8_t  version_minor;  // 0x05
    uint16_t version_patch;  // 0x06
    uint32_t fw_size;        // 0x08
    uint16_t crc16;          // 0x0C
    uint16_t crc32_pad;      // 0x0E (placeholder futuro)
    uint32_t flags;          // 0x10
    uint32_t reserved;       // 0x14
    uint32_t sig_offset;     // 0x18
    uint32_t sig_size;       // 0x1C
} fw_header_t;

/* USER CODE END ET */

/* Exported constants --------------------------------------------------------*/
/* USER CODE BEGIN EC */

/* USER CODE END EC */

/* Exported macro ------------------------------------------------------------*/
/* USER CODE BEGIN EM */

/* USER CODE END EM */

/* Exported functions prototypes ---------------------------------------------*/
void Error_Handler(void);

/* USER CODE BEGIN EFP */

/* USER CODE END EFP */

/* Private defines -----------------------------------------------------------*/

/* USER CODE BEGIN Private defines */
#define VERSION_MAJOR	0U
#define VERSION_MINOR	1U
#define VERSION_PATCH	500U
/* USER CODE END Private defines */

#ifdef __cplusplus
}
#endif

#endif /* __MAIN_H */
