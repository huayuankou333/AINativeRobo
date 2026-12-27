#include "../firmware/src/engine.h"
using namespace echo3;
static Engine e;
static int samples[2048];
extern "C" {
void reset(int memo,U t){e=Engine();e.boot(memo,t);}
int tick(U t,int key,int mv,int usb,int ev,int src,int arg,U sid,U id){e.step(t,key,mv,usb,ev,src,arg,sid,id);return e.cmd;}
int readout(int i){switch(i){case 0:return e.phase();case 1:return e.owner;case 2:return e.level;case 3:return e.enabled();case 4:return e.lamp();case 5:return e.saved;case 6:return e.session;case 7:return e.serial;case 8:return e.target;default:return -1;}}
int sample(int p,U epoch,int l,int r){return e.pcm(p,epoch,l,r);}
int *block(){return samples;}
void process(int p,U epoch,int count){for(int i=0;i<count&&i<2048;++i)samples[i]=e.pcm(p,epoch,samples[i],samples[i]);}
}
#ifdef NATIVE
#include <cstdio>
int main(){U t,sid,id;int key,mv,usb,ev,src,arg;
while(scanf("%u%d%d%d%d%d%d%u%u",&t,&key,&mv,&usb,&ev,&src,&arg,&sid,&id)==9){
 if(ev<0){reset(arg,t);continue;}
 int c=tick(t,key,mv,usb,ev,src,arg,sid,id);printf("%d",c);for(int j=0;j<9;j++)printf(",%d",readout(j));
 printf(",%d,%d\n",sample(1,sid,14000,6000),sample(2,sid,-12000,-4000));
}}
#endif
