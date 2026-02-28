#include "drv_flash.h"

#include <string.h>

#define FLASH_BASE_ADDR		0x08000000U
#define FLASH_WRITE_UNIT	8U

HAL_StatusTypeDef flash_erase(uint32_t start_addr, uint16_t length)
{
	FLASH_EraseInitTypeDef EraseInitStruct;
	uint32_t PAGEError = 0;

	uint32_t start_page	= (start_addr - FLASH_BASE_ADDR)/FLASH_PAGE_SIZE;
	uint32_t num_of_pages = (length + FLASH_PAGE_SIZE - 1) / FLASH_PAGE_SIZE;


    if (HAL_FLASH_Unlock() != HAL_OK)
    {
        return HAL_ERROR;
    }

	/* Clear OPTVERR bit set on virgin samples */
	__HAL_FLASH_CLEAR_FLAG(FLASH_FLAG_OPTVERR);

	EraseInitStruct.TypeErase	= FLASH_TYPEERASE_PAGES;
	EraseInitStruct.Banks		= FLASH_BANK_1;
	EraseInitStruct.Page		= start_page;
	EraseInitStruct.NbPages		= num_of_pages;

	if (HAL_FLASHEx_Erase(&EraseInitStruct, &PAGEError) != HAL_OK)
	{
	    HAL_FLASH_Lock();
	    return HAL_ERROR;
	}

    if (HAL_FLASH_Lock() != HAL_OK) {
        return HAL_ERROR;
    }

	return HAL_OK;
}

HAL_StatusTypeDef flash_programAndVerify(const uint8_t* buffer, uint32_t addr, uint16_t len)
{
	HAL_StatusTypeDef status = HAL_OK;
	uint32_t buffer_address = buffer;
    uint32_t address_to_write = addr;
    uint16_t full_blocks = len / FLASH_WRITE_UNIT;
    uint16_t remaining_bytes = len % FLASH_WRITE_UNIT;


    if (addr % FLASH_WRITE_UNIT != 0)
    {
        return HAL_ERROR;
    }


     if (addr < FLASH_BASE_ADDR || (addr + len) > (FLASH_BASE_ADDR + FLASH_BANK_SIZE))
     {
         return HAL_ERROR;
     }

     if (HAL_FLASH_Unlock() != HAL_OK) {
         return HAL_ERROR;
     }


     for (uint16_t i = 0; i < full_blocks && status == HAL_OK; i++)
     {
         uint64_t data;
         memcpy(&data, buffer, sizeof(data));
         status = HAL_FLASH_Program(FLASH_TYPEPROGRAM_DOUBLEWORD, address_to_write, data);
         buffer += FLASH_WRITE_UNIT;
         address_to_write += FLASH_WRITE_UNIT;
     }

    if (remaining_bytes > 0 && status == HAL_OK)
    {
        uint64_t last_block = 0;
        memcpy(&last_block, buffer, remaining_bytes);
        status = HAL_FLASH_Program(FLASH_TYPEPROGRAM_DOUBLEWORD, address_to_write, last_block);
    }

    if (HAL_FLASH_Lock() != HAL_OK) {
        status = HAL_ERROR;
    }

    if(status == HAL_OK)
    {
    	if(memcmp((uint8_t*)buffer_address, (uint8_t*)addr, len))
    	{
    		status = HAL_ERROR;
    	}
    }

    return status;
}

void flash_read(uint8_t* buffer, uint32_t addr , uint16_t len)
{
    if (buffer == NULL || len == 0) {
        return;
    }

	memcpy(buffer, (void*)addr, len);

	return;
}
