#include "stm32f10x.h"                  // Device header
#include "Delay.h"

void Key_Init (void)
{
	GPIO_InitTypeDef GPIO_InitStructure;
	RCC_APB2PeriphClockCmd(RCC_APB2Periph_GPIOB,ENABLE);
	
	GPIO_InitStructure.GPIO_Mode = GPIO_Mode_IPU;			//上拉输入
	GPIO_InitStructure.GPIO_Pin = GPIO_Pin_1 | GPIO_Pin_11;
	GPIO_InitStructure.GPIO_Speed = GPIO_Speed_50MHz;  //这是输出速率，按键设置是输入，写上也没有关系
	GPIO_Init (GPIOB,&GPIO_InitStructure);
}
uint8_t Key_GetNum (void)//unsigned char 
{
	uint8_t KeyNum=0;
	if(GPIO_ReadInputDataBit(GPIOB,GPIO_Pin_1) ==0 )//GPIO_ReadInputDataBit(GPIOB,GPIO_Pin_1)==0读取端口1的值看看按键是否按下
	{
		Delay_ms (20);//按键按下消抖
		while(GPIO_ReadInputDataBit(GPIOB,GPIO_Pin_1) ==0 );//等待按键松开
		Delay_ms (20);//按键松开消抖
		KeyNum = 1;
	}
	if(GPIO_ReadInputDataBit(GPIOB,GPIO_Pin_11) ==0 )
	{
		Delay_ms (20);
		while(GPIO_ReadInputDataBit(GPIOB,GPIO_Pin_11) ==0 );
		Delay_ms (20);
		KeyNum = 2;
	}
	return KeyNum ;
}
