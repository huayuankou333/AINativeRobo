// Focused regressions on the same GPIO schedules as the earlier project diagnostics.
// The reference hardware adapter sees untagged remote notifications, never model request IDs.
#define main run_board_smoke
#include "board.cpp"
#undef main
int main(int argc,char**argv){
 assert(argc==2);std::string sc=argv[1];const bool diagnostic=sc.find('_')!=std::string::npos;
 const bool stall=sc.find("stall")==0,tapped=sc.find("_tap")!=std::string::npos;
 const bool notifications=sc!="pause_tap_unknown";
 setup();esp_a2d_cb_param_t e{};esp_avrc_ct_cb_param_t a{};
 e.conn_stat.remote_bda[0]=e.audio_stat.remote_bda[0]=e.audio_cfg.remote_bda[0]=a.conn_stat.remote_bda[0]=1;
 auto link=[&](bool on){a.conn_stat.connected=on;rccb(ESP_AVRC_CT_CONNECTION_STATE_EVT,&a);e.conn_stat.state=on?int(ESP_A2D_CONNECTION_STATE_CONNECTED):0;linkcb(ESP_A2D_CONNECTION_STATE_EVT,&e);};
 link(true);e.audio_cfg.mcc.type=ESP_A2D_MCT_SBC;e.audio_cfg.mcc.cie.sbc[0]=0x10;linkcb(ESP_A2D_AUDIO_CFG_EVT,&e);
 bool media=false,target=false;int due=-1;
 auto setMedia=[&](bool on,bool notify){media=on;if(notify){a.change_ntf.event_id=ESP_AVRC_RN_PLAY_STATUS_CHANGE;a.change_ntf.event_parameter.playback=on?ESP_AVRC_PLAYBACK_PLAYING:ESP_AVRC_PLAYBACK_PAUSED;rccb(ESP_AVRC_CT_CHANGE_NOTIFY_EVT,&a);}e.audio_stat.state=on?ESP_A2D_AUDIO_STATE_STARTED:0;linkcb(ESP_A2D_AUDIO_STATE_EVT,&e);};
 puts("ms,key,media,command,green,amp,frames");
 for(now_ms=0;now_ms<=(diagnostic?1200:4000);now_ms++){
  int t=now_ms;adc_mv=(sc=="low"&&t>=300&&t<900)?1720:1950;
  down=(t>=40&&t<80)||(sc=="pause"&&t>=300&&t<340)||((sc=="remote"||sc=="low"||sc=="reconnect")&&t>=1100&&t<1140)||(sc=="retry"&&t>=3200&&t<3240)||(tapped&&t>=450&&t<490);
  if(t==due)setMedia(target,true);
  if(sc=="remote"&&t==300)setMedia(false,true);
  if(sc=="reconnect"&&t==300){setMedia(false,false);link(false);}if(sc=="reconnect"&&t==900)link(true);
  if(diagnostic&&t==300)setMedia(false,!stall&&notifications);
  if(stall&&t==600&&target)setMedia(true,false);
  lastCmd=0;loop();int cmd=lastCmd==ESP_AVRC_PT_CMD_PLAY?1:lastCmd==ESP_AVRC_PT_CMD_PAUSE?-1:0;
  if(cmd&&!(sc=="retry"&&commands==1)){target=cmd==1;due=t+30;}
  out.clear();if(media){int16_t pcm[96];for(int i=0;i<96;i++)pcm[i]=(i/2)%2?12000:-12000;streamcb((uint8_t*)pcm,sizeof(pcm));}
  int n=0;for(size_t i=0;i<out.size();i+=2)n+=out[i]!=0||out[i+1]!=0;
  printf("%d,%d,%d,%d,%d,%d,%d\n",t,down,int(media),cmd,outputs[26],outputs[16],n);
 }
}
