#include "stm32f10x.h"// Device header
#include "Delay.h"
#include "Buzzer.h"
#include "LightSensor.h"
uint8_t GetNum;

int main (void)
{
	LightSensor_Init ();
	Buzzer_Init ();
	while(1)
	{
		GetNum = LightSensor_Get ();
		if (GetNum == 0 )
		{
			Buzzer_ON ();
		}
		else 
		{
			Buzzer_OFF ();
		}
	}
}


