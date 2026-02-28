################################################################################
# Automatically-generated file. Do not edit!
# Toolchain: GNU Tools for STM32 (13.3.rel1)
################################################################################

# Add inputs and outputs from these tool invocations to the build variables 
C_SRCS += \
../myDrivers/flash/drv_flash.c 

OBJS += \
./myDrivers/flash/drv_flash.o 

C_DEPS += \
./myDrivers/flash/drv_flash.d 


# Each subdirectory must supply rules for building sources it contributes
myDrivers/flash/%.o myDrivers/flash/%.su myDrivers/flash/%.cyclo: ../myDrivers/flash/%.c myDrivers/flash/subdir.mk
	arm-none-eabi-gcc "$<" -mcpu=cortex-m4 -std=gnu11 -g3 -DDEBUG -DUSE_HAL_DRIVER -DSTM32L452xx -c -I../Core/Inc -I"C:/_projects/bootloader/FW/bootloader/myDrivers/timer" -I"C:/_projects/bootloader/FW/bootloader/myDrivers/commHandler" -I"C:/_projects/bootloader/FW/bootloader/myDrivers/flash" -I../Drivers/STM32L4xx_HAL_Driver/Inc -I../Drivers/STM32L4xx_HAL_Driver/Inc/Legacy -I../Drivers/CMSIS/Device/ST/STM32L4xx/Include -I../Drivers/CMSIS/Include -O0 -ffunction-sections -fdata-sections -Wall -fstack-usage -fcyclomatic-complexity -MMD -MP -MF"$(@:%.o=%.d)" -MT"$@" --specs=nano.specs -mfpu=fpv4-sp-d16 -mfloat-abi=hard -mthumb -o "$@"

clean: clean-myDrivers-2f-flash

clean-myDrivers-2f-flash:
	-$(RM) ./myDrivers/flash/drv_flash.cyclo ./myDrivers/flash/drv_flash.d ./myDrivers/flash/drv_flash.o ./myDrivers/flash/drv_flash.su

.PHONY: clean-myDrivers-2f-flash

