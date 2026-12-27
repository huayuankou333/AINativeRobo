#pragma once
// Freestanding logic: same source on ESP32, native trace runner and browser WASM.
// Inputs are debounced here, not by the simulated phone or page.
namespace echo3 {
using U=unsigned;
enum Event {Tick,Join,Leave,Playing,Paused,StreamOn,StreamOff,Packet,Volume,Fault};
enum Cmd {None,Play,Pause,Next,Prev,Recall,Release,Reject,Forget};
enum Phase {Discover,Known,Ready,Waiting,Sound,Halted,Underrun,Timeout,Brownout,Standby,SoftOff,Transfer};
struct Engine {
 U now=0,activity=0,heartbeat=0,asked=0,switched=0,retry=0,serial=0,session=0;
 U rawAt=0,downAt=0; int raw=0,stable=0;bool invalid=false;
 int saved=0,owner=0,old=0,level=1,power=0,cmd=0,target=0;
 bool low=false,usb=false,transfer=false,demand=false,confirmed=false,stream=false,packet=false,
      waiting=false,error=false,allowRemote=false,used=false;
 bool available()const{return !power&&owner&&(!low||usb);}
 void send(int what,int to=0){cmd=what;target=to?to:owner;}
 void mute(){demand=confirmed=waiting=stream=packet=allowRemote=error=false;++serial;}
 void detach(){if(owner)send(Release);owner=0;mute();++session;used=false;retry=now;invalid=true;}
 void boot(int remembered,U t){now=activity=retry=t;saved=remembered;}
 bool enabled()const{return available()&&demand&&confirmed&&stream&&packet&&now-heartbeat<=180;}
 int phase()const{
  if(power)return power==2?SoftOff:Standby;
  if(low&&!usb)return Brownout;
  if(transfer)return Transfer;
  if(!owner)return saved?Known:Discover;
  if(error)return Timeout;
  if(waiting)return Waiting;
  if(enabled())return Sound;
  if(demand)return Underrun;
  return used?Halted:Ready;
 }
 bool lamp()const{
  U p=now%1600;
  switch(phase()){
   case SoftOff:case Standby:return false;
   case Discover:case Known:return p<550;
   case Transfer:return p%400<200;
   case Brownout:return p<90||(p>=180&&p<270)||(p>=360&&p<450);
   case Waiting:case Underrun:return p%200<100;
   case Timeout:return p<120||(p>=240&&p<360);
   case Sound:return p>70;
   default:return true;
  }
 }
 void gesture(int b,U held){
  activity=now;
  if(power){if(b==2){power=0;level=1;retry=now;}return;}
  if(b==5&&held>=1200){detach();saved=old=0;transfer=false;send(Forget);return;}
  if(b==2&&held>=2300){detach();power=2;transfer=false;return;}
  if(b==2&&held>=800){old=saved;detach();transfer=true;switched=now;level=1;return;}
  if(!available())return;
  if(b==2){
   if(demand){mute();used=true;send(Pause);return;}
   mute();used=true;waiting=demand=true;asked=now;send(Play);
  }else if(b==1||b==4){
   if(held>=650){send(b==4?Next:Prev);return;}
   if(b==4&&level<3)++level;
   if(b==1&&level>0)--level;
  }
 }
 // epoch identifies the current phone session; a nonzero request id denotes a correlated reply.
 void step(U t,int mask,int mv,int ext,int ev=0,int from=0,int value=0,U epoch=0,U ack=0){
  now=t;cmd=None;target=0;bool was=low&&!usb;usb=ext;
  if(mv<3520)low=true;else if(mv>=3650)low=false;
  if(low&&!usb&&!was){if(demand)send(Pause);mute();invalid=true;}
  if(transfer&&now-switched>=15000){transfer=false;retry=now;}
  if(ev==Join){
   if(!power&&!owner&&from&&((transfer&&from!=old)||(!transfer&&(!saved||from==saved)))){
    mute();++session;owner=saved=from;transfer=false;activity=now;used=false;level=1;invalid=true;
   }else if(from!=owner)send(Reject,from);
  }else if(from==owner&&owner&&epoch==session&&(!ack||ack==serial)){
   if(ev==Leave){detach();cmd=None;}
   else if(ev==Fault){mute();error=true;}
   else if(available()){
    if(ev==Playing&&(demand||allowRemote)){
     if(!demand){asked=now;waiting=true;}
     demand=confirmed=true;activity=now;
    }else if(ev==Paused&&!error){ // Stop acknowledgements must not erase a latched timeout.
     bool resumeOK=allowRemote;mute();used=true;allowRemote=resumeOK;activity=now;
    }else if(ev==StreamOn&&demand){stream=true;}
    else if(ev==StreamOff){stream=packet=false;}
    else if(ev==Packet&&demand&&stream){packet=true;heartbeat=now;}
    else if(ev==Volume&&value>=0&&value<=3){level=value;activity=now;}
   }
  }
  if(mask!=raw){
   if(mask&&!stable&&!raw)invalid=(low&&!usb&&!power)||(mask!=2&&!available()&&mask!=5);
   raw=mask;rawAt=now;
  }
  if(stable!=raw&&now-rawAt>=12){
   int before=stable;stable=raw;
   if(!before){downAt=now;invalid=invalid||(low&&!usb&&!power)||(stable!=2&&!available()&&stable!=5);}
   else if(stable){
    // Treat slightly staggered +/- as one chord. Never replay its trailing key.
    if(stable==5&&(before==1||before==4)&&!power&&(!low||usb)){downAt=now;invalid=false;}
    else {if(before==5&&!invalid&&now-downAt>=1200)gesture(5,now-downAt);invalid=true;}
   }
   else{if(!invalid)gesture(before,now-downAt);invalid=false;}
  }
  if(enabled()){waiting=false;allowRemote=true;activity=now;}
  if((waiting&&now-asked>=2000)||(demand&&!waiting&&!enabled()&&now-heartbeat>3500)){
   mute();error=true;send(Pause);
  }
  if(!power&&!owner&&saved&&!transfer&&!cmd&&now-retry>=980){send(Recall,saved);retry=now;}
  if(!power&&!stable&&now-activity>=300000){detach();power=1;transfer=false;}
 }
 static int mix(int left,int right,int level){const int g[]={2048,4096,7000,11000};return ((left+right)*g[level])/65536;}
 int pcm(int peer,U epoch,int l,int r)const{return enabled()&&owner==peer&&epoch==session?mix(l,r,level):0;}
};
}
