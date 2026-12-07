//#include "stm32f10x.h"

//int main (void)
//{
//	RCC_APB2PeriphClockCmd(RCC_APB2Periph_GPIOC,ENABLE);
//	GPIO_InitTypeDef GPIO_InitStructure;
//	GPIO_InitStructure.GPIO_Pin = GPIO_Pin_13;
//	GPIO_InitStructure.GPIO_Speed = GPIO_Speed_50MHz;
//	GPIO_Init(GPIOC,&GPIO_InitStructure);
//	GPIO_SetBits(GPIOC,GPIO_Pin_13);
//	GPIO_ResetBits(GPIOC,GPIO_Pin_13);
//	while(1)
//	{
//		
//	}
//}







//3-1.LED闪烁
//#include "stm32f10x.h"  // Device header
//#include "../System/Delay.h"
//void delay (unsigned int i)
//{
//	while (i--);
//}
//	
//int main (void)
//{
//	GPIO_InitTypeDef GPIO_InitStructure;								//定义结构体
//	RCC_APB2PeriphClockCmd(RCC_APB2Periph_GPIOA,ENABLE);
//	
//	GPIO_InitStructure.GPIO_Mode = GPIO_Mode_Out_OD;	//GPIOA外设的0号引脚自动设置为推挽输出50Mhz的速度  out_pp代表推挽输出
//	GPIO_InitStructure.GPIO_Pin = GPIO_Pin_0;					//GPIOA外设的0号引脚															 out_od开漏输出
//	GPIO_InitStructure.GPIO_Speed = GPIO_Speed_50MHz;	//GPIOA外设的0号引脚自动设置为50Mhz的速度
//	GPIO_Init(GPIOA,&GPIO_InitStructure);							//GPIOA是配置A端口，&GPIO_InitStructure把设置好的参数传给他
//	GPIO_WriteBit(GPIOA,GPIO_Pin_0,Bit_RESET);									//GPIO resetbit->可以把指定的端口设置为低电平 setbit引脚输出高电平
//	while (1)																										//writebit需要写入设置端口值set（高电平）清除端口值reset（低）
//	{
//		GPIO_ResetBits(GPIOA,GPIO_Pin_0);
//		Delay_ms(30);
//		GPIO_SetBits(GPIOA,GPIO_Pin_0);
//		Delay_ms(30);
//		GPIO_WriteBit(GPIOA,GPIO_Pin_0,Bit_SET);
//		Delay_ms(30);
//		GPIO_WriteBit(GPIOA,GPIO_Pin_0,Bit_RESET);
//		Delay_ms(30);
//		
//		GPIO_WriteBit(GPIOA,GPIO_Pin_0,(BitAction)0);//直接写0或1需要用BitAction进行枚举类型转换
//		Delay_ms(30);
//		GPIO_WriteBit(GPIOA,GPIO_Pin_0,(BitAction)1);
//		Delay_ms(30);
//	}
//}










//3-2LED流水灯
//#include "stm32f10x.h"   // Device header
//#include "Delay.h"
//int main (void)
//{
//	unsigned char i;
//	GPIO_InitTypeDef GPIO_InitStructure;
//	RCC_APB2PeriphClockCmd(RCC_APB2Periph_GPIOA,ENABLE);
//	GPIO_InitStructure.GPIO_Mode = GPIO_Mode_Out_OD;
//	GPIO_InitStructure.GPIO_Pin = GPIO_Pin_All;						//也可以用按位或的方式设置特定的端口
//	GPIO_InitStructure.GPIO_Speed = GPIO_Speed_50MHz;
//	GPIO_Init(GPIOA,&GPIO_InitStructure);
//	while (1)
//	{
////		GPIO_Write(GPIOA,~0x0001); //对应的二进制为0000 0000 0000 0001分别对应PA的16个端口
////		Delay_ms(50);
////		GPIO_Write(GPIOA,~0x0002); 
////		Delay_ms(50);
////		GPIO_Write(GPIOA,~0x0004); 
////		Delay_ms(50);
////		GPIO_Write(GPIOA,~0x0008); 
////		Delay_ms(50);
////		GPIO_Write(GPIOA,~0x0010);
////		Delay_ms(50);
////		GPIO_Write(GPIOA,~0x0020);
////		Delay_ms(50);
////		GPIO_Write(GPIOA,~0x0040);
////		Delay_ms(50);
//		或
//		for(i=0;i<7;i++)
//		{
//			GPIO_Write(GPIOA,~(0x0001<<i));
//			Delay_ms(50);
//		}
//	}
//}

////3-3蜂鸣器
//#include "stm32f10x.h"   // Device header
//#include "Delay.h"

//int main (void )
//{
//	GPIO_InitTypeDef GPIO_InitStructure;
//	RCC_APB2PeriphClockCmd(RCC_APB2Periph_GPIOB,ENABLE);
//	GPIO_InitStructure.GPIO_Mode = GPIO_Mode_Out_PP;
//	GPIO_InitStructure.GPIO_Pin = GPIO_Pin_12;	
//	GPIO_InitStructure.GPIO_Speed = GPIO_Speed_50MHz;
//	GPIO_Init(GPIOB,&GPIO_InitStructure);
//	while (1)
//	{
//		GPIO_ResetBits(GPIOB,GPIO_Pin_12);
//		Delay_ms(500);
//		GPIO_SetBits(GPIOB,GPIO_Pin_12);
//		Delay_ms(500);
//	}
//}




//3—4LED按键+电平翻转
//#include "stm32f10x.h"// Device header
//#include "Delay.h"
//#include "LED.h"
//#include "Key.h"
//uint8_t KeyNum;

//int main (void)
//{
//	LED_Init ();
//	Key_Init ();
//	while(1)
//	{
//		KeyNum = Key_GetNum();
//		if(KeyNum == 1)
//		{
//			LED1_turn ();
//		}
//		if(KeyNum == 2)
//		{
//			LED2_turn ();
//		}
//	}
//}


