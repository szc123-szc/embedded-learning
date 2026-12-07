#include "stm32f10x.h"                  // Device header

void LightSensor_Init (void)
{
	GPIO_InitTypeDef GPIO_InitStructure;
	RCC_APB2PeriphClockCmd(RCC_APB2Periph_GPIOB,ENABLE);
	
	GPIO_InitStructure.GPIO_Mode = GPIO_Mode_IPU;			//上拉输入
	GPIO_InitStructure.GPIO_Pin = GPIO_Pin_13;
	GPIO_InitStructure.GPIO_Speed = GPIO_Speed_50MHz;  //这是输出速率，按键设置是输入，写上也没有关系
	GPIO_Init (GPIOB,&GPIO_InitStructure);
}
uint8_t LightSensor_Get (void)
{
	return GPIO_ReadInputDataBit(GPIOB,GPIO_Pin_13);
}
