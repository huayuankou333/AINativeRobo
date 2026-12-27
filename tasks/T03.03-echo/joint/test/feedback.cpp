#define main board_smoke
#include "board.cpp"
#undef main
// ABI observability: simulated GAP discovery, identity selection, then actual adapter callbacks.
// Neither pairing secrets nor radio traffic are simulated. Human comprehension remains unscored.
int main(){
 adc_mv=1950;setup();assert(running&&visible&&advertised=="ECHO T03.03");
 puts("ms,amp,green,phase,cmdCount");
 for(int i=0;i<1600;i++){run(1);assert(!outputs[16]);printf("%d,%d,%d,%d,%d\n",now_ms,outputs[16],outputs[26],sys.phase(),commands);}
 std::vector<std::string> scan={"Desk",advertised,"Headphones"};int chosen=-1;
 for(int i=0;i<3;i++)if(scan[i]=="ECHO T03.03")chosen=i;
 assert(chosen==1);connectTo(2);assert(prefs.saved[0]==2&&subscribed&&outputs[26]);quiet();
 for(int t=0;t<1600;t++){run(1);assert(outputs[26]&&!outputs[16]);printf("%d,%d,%d,%d,%d\n",now_ms,outputs[16],outputs[26],sys.phase(),commands);}
 key();assert(lastCmd==ESP_AVRC_PT_CMD_PLAY);
 for(int t=0;t<4000;t++){
  if(t==2025){status(ESP_AVRC_PLAYBACK_PAUSED);streaming(false);}
  run(1);assert(!outputs[16]);if(t>=2040)assert(sys.phase()==echo3::Timeout);
  printf("%d,%d,%d,%d,%d\n",now_ms,outputs[16],outputs[26],sys.phase(),commands);
 }
 request();audible(-1000);assert(commands==3);
 fprintf(stderr,"PASS: %s, 3-name simulated GAP list; B accepted; silent until requested; delayed stop ACK retained error; manual retry heard.\n",advertised.c_str());
}
