################################################################################
# Automatically-generated file. Do not edit!
# Toolchain: GNU Tools for STM32 (13.3.rel1)
################################################################################

# Add inputs and outputs from these tool invocations to the build variables 
C_SRCS += \
../myDrivers/commHandler/commHandler.c 

OBJS += \
./myDrivers/commHandler/commHandler.o 

C_DEPS += \
./myDrivers/commHandler/commHandler.d 


# Each subdirectory must supply rules for building sources it contributes
myDrivers/commHandler/%.o myDrivers/commHandler/%.su myDrivers/commHandler/%.cyclo: ../myDrivers/commHandler/%.c myDrivers/commHandler/subdir.mk
	arm-none-eabi-gcc "$<" -mcpu=cortex-m4 -std=gnu11 -g3 -DDEBUG -DUSE_HAL_DRIVER -DSTM32L452xx -c -I../Core/Inc -I"C:/_projects/bootloader/FW/bootloader/myDrivers/timer" -I"C:/_projects/bootloader/FW/bootloader/myDrivers/commHandler" -I"C:/_projects/bootloader/FW/bootloader/myDrivers/flash" -I../Drivers/STM32L4xx_HAL_Driver/Inc -I../Drivers/STM32L4xx_HAL_Driver/Inc/Legacy -I../Drivers/CMSIS/Device/ST/STM32L4xx/Include -I../Drivers/CMSIS/Include -O0 -ffunction-sections -fdata-sections -Wall -fstack-usage -fcyclomatic-complexity -MMD -MP -MF"$(@:%.o=%.d)" -MT"$@" --specs=nano.specs -mfpu=fpv4-sp-d16 -mfloat-abi=hard -mthumb -o "$@"

clean: clean-myDrivers-2f-commHandler

clean-myDrivers-2f-commHandler:
	-$(RM) ./myDrivers/commHandler/commHandler.cyclo ./myDrivers/commHandler/commHandler.d ./myDrivers/commHandler/commHandler.o ./myDrivers/commHandler/commHandler.su

.PHONY: clean-myDrivers-2f-commHandler

