#include "stm32f10x.h"                  // Device header
void Buzzer_Init(void)
{
	GPIO_InitTypeDef GPIO_InitStructure;
	RCC_APB2PeriphClockCmd(RCC_APB2Periph_GPIOB,ENABLE);//开启时钟
	
	GPIO_InitStructure.GPIO_Mode = GPIO_Mode_Out_PP;
	GPIO_InitStructure.GPIO_Pin = GPIO_Pin_12;
	GPIO_InitStructure.GPIO_Speed = GPIO_Speed_50MHz;
	GPIO_Init(GPIOB,&GPIO_InitStructure);								//上电默认低电平
	
	GPIO_ResetBits(GPIOB, GPIO_Pin_12);
	
}
void Buzzer_ON (void)
{
	GPIO_SetBits (GPIOB,GPIO_Pin_12);
}
void Buzzer_OFF (void)
{
	GPIO_ResetBits(GPIOB,GPIO_Pin_12);
}
void Buzzer_turn (void)//电平转化
{
	if (GPIO_ReadOutputDataBit(GPIOB,GPIO_Pin_12) ==0 )//读取（PA1）的引脚
	{
		GPIO_SetBits(GPIOB,GPIO_Pin_12);
	}
	else 
	{
		GPIO_ResetBits (GPIOB,GPIO_Pin_12);
	}
}
