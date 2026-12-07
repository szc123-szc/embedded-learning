#include "stm32f10x.h"  // Device header
#include "Delay.h"

void LED_Init(void)
{
	GPIO_InitTypeDef GPIO_InitStructure;
	RCC_APB2PeriphClockCmd(RCC_APB2Periph_GPIOA,ENABLE);//开启时钟
	
	GPIO_InitStructure.GPIO_Mode = GPIO_Mode_Out_PP;
	GPIO_InitStructure.GPIO_Pin = GPIO_Pin_1 | GPIO_Pin_2;
	GPIO_InitStructure.GPIO_Speed = GPIO_Speed_50MHz;
	GPIO_Init(GPIOA,&GPIO_InitStructure);								//上电默认低电平
	
	GPIO_SetBits(GPIOA, GPIO_Pin_1 | GPIO_Pin_2);
	
}
void LED1_ON (void)
{
	GPIO_ResetBits (GPIOA,GPIO_Pin_1);
}
void LED1_OFF (void)
{
	GPIO_SetBits(GPIOA,GPIO_Pin_1);
}
void LED1_turn (void)//LED亮暗转换,电平翻转
{
	if (GPIO_ReadOutputDataBit(GPIOA,GPIO_Pin_1) ==0 )//读取LED（PA1）的引脚
	{
		GPIO_SetBits(GPIOA,GPIO_Pin_1);
	}
	else 
	{
		GPIO_ResetBits (GPIOA,GPIO_Pin_1);
	}
}
void LED2_ON (void)
{
	GPIO_ResetBits (GPIOA,GPIO_Pin_2);
}
void LED2_OFF (void)
{
	GPIO_SetBits(GPIOA,GPIO_Pin_2);
}
void LED2_turn (void)//LED亮暗转换,电平翻转
{
	if (GPIO_ReadOutputDataBit(GPIOA,GPIO_Pin_2) ==0 )
	{
		GPIO_SetBits(GPIOA,GPIO_Pin_2);
	}
	else 
	{
		GPIO_ResetBits (GPIOA,GPIO_Pin_2);
	}
}
