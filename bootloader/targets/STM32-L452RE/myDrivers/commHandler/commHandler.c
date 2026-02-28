/*
 * commHandler.c
 *
 *  Created on: Sep 20, 2025
 *      Author: padulab
 */

#include "commHandler.h"
#include "drv_flash.h"


#define PACKET_MAX_SIZE 2100
#define TX_BUFFER_SIZE	128

#define HEADER_01		0xAAU
#define HEADER_02		0x55U

#define HEADER_POS		0U
#define HEADER_LEN		2U
#define LENGTH_POS		(HEADER_POS + HEADER_LEN)
#define LENGTH_LEN		2U
#define REQ_ID_POS		(LENGTH_POS + LENGTH_LEN)
#define REQ_ID_LEN		1U
#define REQ_CMD_POS		(REQ_ID_POS + REQ_ID_LEN)
#define REQ_CMD_LEN		1U
#define PAYLOAD_POS		(REQ_CMD_POS + REQ_CMD_LEN)

#define CHECKSUM_LEN	2U


typedef enum
{
	INIT_ST,
	IDLE_ST,
	CHECK_HEADER_1_ST,
	CHECK_HEADER_2_ST,
	CHECK_LENGTH_ST,
	CHECK_CHECKSUM_ST,
	COMMAND_PROCESS_ST,
	RESPOND_ST,
	DISCARD_PACKET_ST
}comm_handler_status_t;

typedef enum
{
	ID_BOOTLOADER = 0xB0,
	ID_APP = 0xA0,
}request_id_code_t;

typedef enum
{
	CMD_BOOTLOADER_INFO				= 0x14,
	CMD_BOOTLOADER_LAUNCH_APP		= 0xBE,
	CMD_BOOTLOADER_ERASE			= 0xEA,
	CMD_BOOTLOADER_INIT_UPDATE		= 0xF0,
	CMD_BOOTLOADER_WRITE_DATA		= 0xF1,
	CMD_BOOTLOADER_CHECK_APP		= 0xF2,
}request_cmd_code_t;

__IO ITStatus UartReady = RESET;
uint8_t rxByte;
uint8_t packet[PACKET_MAX_SIZE] = {0x00};
uint8_t tx_packet[TX_BUFFER_SIZE] = {0x00};
uint16_t tx_len = 0;

uint8_t aRxBuffer[RXBUFFERSIZE];
uint16_t uartHead = 0;
uint16_t uartTail = 0;

extern CRC_HandleTypeDef hcrc;
extern fw_header_t* app_header;

void enableUart2Isr()
{
	HAL_UART_Receive_IT(&huart2, &rxByte, 1);
}

void isr_uart2(UART_HandleTypeDef *huart)
{
    uint16_t next = (uartHead + 1) % RXBUFFERSIZE;

  if (next != uartTail)
  {  // evita overflow
      aRxBuffer[uartHead] = rxByte;
      uartHead = next;
  }
  else
  {
      // Buffer pieno: gestisci overflow (scarta, segnala, ecc.)
  }

  enableUart2Isr();
}

void UART_send(uint8_t* buffer, uint16_t size)
{
	HAL_UART_Transmit(&huart2, buffer, size, 100);
	return;
}


uint16_t UART_bytesAvailable()
{

    if (uartHead >= uartTail)
        return uartHead - uartTail;
    else
        return (RXBUFFERSIZE - uartTail) + uartHead;
}

bool UART_GetByte(uint8_t *byte)
{
    if (uartHead == uartTail)
    	return false;

    *byte = aRxBuffer[uartTail];
    uartTail = (uartTail + 1) % RXBUFFERSIZE;


    return true;
}

void executeCommand(uint8_t* payload_tx, uint16_t* len_tx, request_id_code_t id, request_cmd_code_t cmd, uint8_t* rx_payload)
{
    switch(id)
    {
        case ID_BOOTLOADER:
            switch(cmd)
            {
                case CMD_BOOTLOADER_INFO:
                	isHook = true;
                	payload_tx[0] = VERSION_MAJOR;
                	payload_tx[1] = VERSION_MINOR;
                	payload_tx[2] = (uint8_t)(VERSION_PATCH >> 8);
                	payload_tx[3] = (uint8_t)(VERSION_PATCH);
                	payload_tx[4] = app_header->version_major;
                	payload_tx[5] = app_header->version_minor;
                	payload_tx[6] = app_header->version_patch >> 8;
                	payload_tx[7] = app_header->version_patch;
                	payload_tx[8] = (app_header->magic == FW_MAGIC);
                	*len_tx += 9;
                	break;
                case CMD_BOOTLOADER_LAUNCH_APP:
                    isReadyToLaunch = true;
                    payload_tx[0] = 1;
                	*len_tx += 1;
                	break;
                case CMD_BOOTLOADER_ERASE:
                {
                	uint32_t addr = ((uint32_t)rx_payload[0] << 24) |
                	                ((uint32_t)rx_payload[1] << 16) |
                	                ((uint32_t)rx_payload[2] << 8)  |
                	                ((uint32_t)rx_payload[3]);
                	uint16_t len =  ((uint16_t)rx_payload[4] << 8)  |
                					((uint16_t)rx_payload[5]);
                	payload_tx[0] = (flash_erase(addr, len) == HAL_OK) ? 1 : 0;
                	*len_tx += 1;
                }
                	break;
                case CMD_BOOTLOADER_INIT_UPDATE:
                	break;
                case CMD_BOOTLOADER_WRITE_DATA:
                {
                	uint16_t chunk_max_size = ((uint16_t)rx_payload[0] << 8) + (uint16_t)rx_payload[1];
                	uint16_t chunk_num = ((uint16_t)rx_payload[2] << 8) + (uint16_t)rx_payload[3];
                	uint16_t chunk_size = ((uint16_t)rx_payload[4] << 8) + (uint16_t)rx_payload[5];
                	uint32_t addr = chunk_num * chunk_max_size + USER_APPLICATION_HEADER;
                	payload_tx[0] = (flash_programAndVerify(&rx_payload[6], addr, chunk_size) == HAL_OK) ? 1 : 0;
                	*len_tx += 1;
                }
                	break;
                case CMD_BOOTLOADER_CHECK_APP:
        			uint16_t crc_computed = (uint16_t)HAL_CRC_Calculate(&hcrc, (uint32_t*)USER_APPLICATION_START_ADDRESS, app_header->fw_size);
                	payload_tx[0] = (app_header->crc16 == crc_computed);

                	*len_tx += 1;
                	break;
                default:
                	break;
            }
            break;

        default:
            break;
    }
    return;
}


uint8_t isPacketValid(uint8_t* buffer, uint16_t size)
{
	uint16_t dataSize = size - HEADER_LEN + LENGTH_LEN + CHECKSUM_LEN;
	uint16_t crc_computed = (uint16_t)HAL_CRC_Calculate(&hcrc, (uint32_t*)buffer, dataSize);
    uint16_t crc_received = (buffer[dataSize] << 8) + buffer[dataSize + 1];

    return (crc_computed == crc_received);
}



retval_t parseUART(void)
{
	retval_t retval = ERR_OK;
    static comm_handler_status_t status = INIT_ST;

    static uint16_t index = 0;
    static uint16_t packet_length = 0;

    uint16_t byteToRead = UART_bytesAvailable();

    switch(status)
    {
    	case INIT_ST:
    		status = IDLE_ST;
		    break;

    	case IDLE_ST:
    		if (byteToRead)
    		{
    			(void)UART_GetByte(&packet[index++]);
    			status = CHECK_HEADER_1_ST;
    		}
	    	break;

    	case CHECK_HEADER_1_ST:
    		if(packet[HEADER_POS] == HEADER_01)
    		{
        		if (byteToRead)
        		{
        			(void)UART_GetByte(&packet[index++]);
                	tx_packet[HEADER_POS] = HEADER_01;
                	tx_len++;
        			status = CHECK_HEADER_2_ST;
        		}
    		}
    		else
    		{
    			status = DISCARD_PACKET_ST;
    		}
		    break;

    	case CHECK_HEADER_2_ST:
    		if((packet[HEADER_POS+1] == HEADER_02))
    		{
        		if (byteToRead >= LENGTH_LEN)
        		{
        			(void)UART_GetByte(&packet[index++]);
        			(void)UART_GetByte(&packet[index++]);
                	tx_packet[HEADER_POS+1] = HEADER_02;
                	tx_len++;
        			status = CHECK_LENGTH_ST;
        		}
    		}
    		else
    		{
    			status = DISCARD_PACKET_ST;
    		}
		    break;


    	case CHECK_LENGTH_ST:
    	    {
        		packet_length = (packet[LENGTH_POS] << 8) + packet[LENGTH_POS + 1];

        		if(!packet_length)
        		{
        			status = DISCARD_PACKET_ST;
        		}
        		else if (byteToRead >= packet_length)
        		{
        			for(uint16_t i = 0; i < packet_length; i++)
        			{
        				(void)UART_GetByte(&packet[index++]);
        			}

        			status = CHECK_CHECKSUM_ST;
        		}
    	    }
		    break;

		 case CHECK_CHECKSUM_ST:
		    {
    		    if (isPacketValid(packet, packet_length))
        		{
        			status = COMMAND_PROCESS_ST;
        		}
    		    else
    		    {
    	        	status = DISCARD_PACKET_ST;
    		    }
		    }
		    break;


    	case COMMAND_PROCESS_ST:
    	    uint8_t id = packet[REQ_ID_POS];
    		uint8_t cmd = packet[REQ_CMD_POS];
        	tx_packet[REQ_ID_POS] = id;
        	tx_packet[REQ_CMD_POS] = cmd;
        	tx_len += 2;

    		executeCommand(&tx_packet[PAYLOAD_POS], &tx_len, id, cmd, &packet[PAYLOAD_POS]);
        	tx_packet[LENGTH_POS] = (uint8_t)(tx_len >> 8);
        	tx_packet[LENGTH_POS+1] = (uint8_t)(tx_len);
        	tx_len += 2;

    		status = RESPOND_ST;
		    break;

        case RESPOND_ST:
			uint16_t uwCRCValue = (uint16_t)HAL_CRC_Calculate(&hcrc, (uint32_t*)&tx_packet, tx_len);

        	tx_packet[tx_len] = (uint8_t)(uwCRCValue >> 8);
        	tx_packet[tx_len + 1 ] = (uint8_t)(uwCRCValue);
        	tx_len += 2;
        	UART_send(tx_packet, tx_len);

        	status = DISCARD_PACKET_ST;
            break;


    	case DISCARD_PACKET_ST:
    		index = 0;
    		packet_length = 0;
    		tx_len = 0;
    		status = IDLE_ST;
		    break;

    	default:
    	    break;
    }
    return retval;
}
