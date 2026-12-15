#include <stdio.h>
#include <string.h>
#include "gold168.h"
int main(void){uint8_t key[32]={0},in[21]={0},enc[21],out[21];
 if(!gold168_block(20,0,key,sizeof key,in,sizeof in,enc,sizeof enc))return 1;
 if(!gold168_block(20,1,key,sizeof key,enc,sizeof enc,out,sizeof out))return 2;
 if(memcmp(in,out,sizeof in))return 3;
 puts("GOLD168 G20 reference roundtrip PASS");return 0;}
