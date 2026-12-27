// Uses the board adapter, GPIO callbacks and mocked SDK, NOT engine.step from a fixture.
#define main smoke_test
#include "board.cpp"
#undef main
#include <map>
static bool media=false;static int linked=0;
static void connectPhone(int p,bool on){
 esp_a2d_cb_param_t e{};esp_avrc_ct_cb_param_t a{};e.conn_stat.remote_bda[0]=a.conn_stat.remote_bda[0]=e.audio_cfg.remote_bda[0]=p;
 e.conn_stat.state=on?int(ESP_A2D_CONNECTION_STATE_CONNECTED):0;a.conn_stat.connected=on;
 linkcb(ESP_A2D_CONNECTION_STATE_EVT,&e);rccb(ESP_AVRC_CT_CONNECTION_STATE_EVT,&a);tgcb(ESP_AVRC_TG_CONNECTION_STATE_EVT,&a);
 if(on){rccb(ESP_AVRC_CT_GET_RN_CAPABILITIES_RSP_EVT,&a);e.audio_cfg.mcc.type=ESP_A2D_MCT_SBC;e.audio_cfg.mcc.cie.sbc[0]=0x10;linkcb(ESP_A2D_AUDIO_CFG_EVT,&e);}
 linked=on?p:0;media=false;
}
static void flow(bool on,bool notify){
 if(!linked)return;
 esp_avrc_ct_cb_param_t a{};esp_a2d_cb_param_t e{};e.audio_stat.remote_bda[0]=linked;
 if(notify){a.change_ntf.event_id=ESP_AVRC_RN_PLAY_STATUS_CHANGE;a.change_ntf.event_parameter.playback=on?ESP_AVRC_PLAYBACK_PLAYING:ESP_AVRC_PLAYBACK_PAUSED;rccb(ESP_AVRC_CT_CHANGE_NOTIFY_EVT,&a);}
 e.audio_stat.state=on?int(ESP_A2D_AUDIO_STATE_STARTED):0;linkcb(ESP_A2D_AUDIO_STATE_EVT,&e);media=on;
}
int main(int argc,char**argv){
 assert(argc==2);std::string name=argv[1];bool drop=name=="retry";int due=-1,response=0,phone=0,rejoin=0,relink=-1,start=-1;
 setup();assert(running&&linkcb&&tgcb&&streamcb);int mask,ev,usbIn;
 while(scanf("%d%d%d%d%d",&now_ms,&adc_mv,&mask,&usbIn,&ev)==5){
  down=mask&2;minusHeld=mask&1;up=mask&4;has_usb=usbIn;lastCmd=recall=disconnect=0;
  if(ev==1||ev==2){assert(!linked);connectPhone(ev,true);}
  if(ev==3)flow(false,true);if(ev==4)flow(false,false);if(ev==5)flow(true,false);
  if(ev==6){assert(linked);connectPhone(linked,false);}
  if(now_ms==relink&&!linked)connectPhone(rejoin,true);
  if(now_ms==due&&linked&&linked==phone)flow(response==1,true);
  loop();int cmd=lastCmd==ESP_AVRC_PT_CMD_PLAY?1:lastCmd==ESP_AVRC_PT_CMD_PAUSE?-1:0;
  if(cmd){if(drop&&cmd==1)drop=false;else{due=now_ms+30;response=cmd;phone=linked;}}
  if(disconnect&&linked==disconnect)connectPhone(linked,false);
  if(recall&&!linked){rejoin=recall;relink=now_ms+60;}
  out.clear();if(media){assert(fs==48000);if(start<0)start=now_ms;
   int16_t pcm[96];const int tones[]={125,250,500,800};int t=now_ms-start;
   int hz=name=="rated"?tones[((t>0?t-1:0)/40)%4]:linked==1?500:750;
   for(int j=0;j<48;j++){int idx=name=="rated"?((t-1)%40)*48+j:now_ms*48+j;pcm[2*j]=pcm[2*j+1]=std::lround((name=="rated"||name=="sag"?32767:24000)*std::sin(2*M_PI*hz*idx/48000.));}
   streamcb((const uint8_t*)pcm,sizeof(pcm));}
  assert(out.empty()||out.size()==96);
  printf("%d %d %d %d %d %d %d %d %d %d %d",now_ms,cmd,outputs[16],outputs[26],linked,int(media),sys.level,sys.phase(),sys.owner,recall,disconnect);
  for(int i=0;i<48;i++){assert(out.empty()||out[i*2]==out[i*2+1]);printf(" %d",out.empty()?0:out[i*2]);}puts("");
 }
}
