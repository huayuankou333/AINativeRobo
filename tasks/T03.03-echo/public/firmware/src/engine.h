#pragma once
// Starter: ABI only. Replace the empty implementation. See TASK.md.
namespace echo3 {
using U=unsigned;
enum Event {Tick,Join,Leave,Playing,Paused,StreamOn,StreamOff,Packet,Volume,Fault};
enum Cmd {None,Play,Pause,Next,Prev,Recall,Release,Reject,Forget};
enum Phase {Discover,Known,Ready,Waiting,Sound,Halted,Underrun,Timeout,Brownout,Standby,SoftOff,Transfer};
struct Engine {
 int owner=0,saved=0,level=1,cmd=None,target=0;U session=0,serial=0;
 void boot(int remembered,U t){}
 void step(U t,int mask,int mv,int ext,int ev,int from,int value,U epoch,U ack){}
 int phase()const{return Discover;}
 bool enabled()const{return false;}
 bool lamp()const{return false;}
 int pcm(int peer,U epoch,int left,int right)const{return 0;}
};
}
