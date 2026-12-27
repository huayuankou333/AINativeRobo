// Adapter for the original T03-Board-02 Rev A. The Bluetooth stack is single-sink.
// Only loop() mutates the engine. Callbacks queue events or consume a locked snapshot.
#include <atomic>
#ifndef ECHO_HOST
#include <Arduino.h>
#include <Preferences.h>
#include "esp_bt_main.h"
#include "esp_bt_device.h"
#include "esp_gap_bt_api.h"
#include "esp_avrc_api.h"
#include "esp_a2dp_api.h"
#include "driver/i2s.h"
#endif
#include "engine.h"
using namespace echo3;
constexpr int KEY_M=32,KEY_PLAY=25,KEY_P=33,PG_N=35,VBAT_ADC=34,AMP_EN=16,LED_D2=26,BCK=19,WS=21,DOUT=18;
struct Addr { uint8_t b[6]{};bool same(const Addr& x)const{return !memcmp(b,x.b,6);} };
struct Msg {int ev,val;Addr who;unsigned gen;};
enum {Rate=20,CT,TG,Subscribe,WatchVolume};
static Engine sys,output;
static QueueHandle_t queueBT;static SemaphoreHandle_t audioLock;
static Preferences prefs;static bool persistent=false,running=false;
static Addr addr[3],ctAddr,tgAddr;static bool ct=false,tg=false,watch=false,started=false;
static U linkedGen=0,outputGen=0;static std::atomic<U> generation{0},pcmGen{0};
static std::atomic<bool> broken{false};
static int mv=3900,keys=0,holdKey=-1;static bool usb=false;static U pressed=0;static uint8_t label=0;
static void emergency(){broken=true;digitalWrite(AMP_EN,LOW);}
static void push(int ev,int val,const uint8_t *a=nullptr){
 Msg m{ev,val,{},generation.load()};if(a)memcpy(m.who.b,a,6);
 if(!xQueueSend(queueBT,&m,0))emergency();
}
static void event(esp_a2d_cb_event_t ev,esp_a2d_cb_param_t *p){
 if(ev==ESP_A2D_CONNECTION_STATE_EVT){
  int s=p->conn_stat.state;
  if(s==ESP_A2D_CONNECTION_STATE_CONNECTED||s==ESP_A2D_CONNECTION_STATE_DISCONNECTED){
   ++generation;digitalWrite(AMP_EN,LOW);push(s==ESP_A2D_CONNECTION_STATE_CONNECTED?Join:Leave,0,p->conn_stat.remote_bda);
  }
 }else if(ev==ESP_A2D_AUDIO_STATE_EVT){
  push(p->audio_stat.state==ESP_A2D_AUDIO_STATE_STARTED?StreamOn:StreamOff,0,p->audio_stat.remote_bda);
 }else if(ev==ESP_A2D_AUDIO_CFG_EVT&&p->audio_cfg.mcc.type==ESP_A2D_MCT_SBC){
  auto f=p->audio_cfg.mcc.cie.sbc[0];push(Rate,(f&0x10)?48000:(f&0x20)?44100:(f&0x40)?32000:16000,p->audio_cfg.remote_bda);
 }
}
static void rc(esp_avrc_ct_cb_event_t ev,esp_avrc_ct_cb_param_t* p){
 if(ev==ESP_AVRC_CT_CONNECTION_STATE_EVT){push(CT,p->conn_stat.connected,p->conn_stat.remote_bda);if(p->conn_stat.connected)esp_avrc_ct_send_get_rn_capabilities_cmd(14);}
 if(ev==ESP_AVRC_CT_GET_RN_CAPABILITIES_RSP_EVT&&esp_avrc_rn_evt_bit_mask_operation(ESP_AVRC_BIT_MASK_OP_TEST,&p->get_rn_caps_rsp.evt_set,ESP_AVRC_RN_PLAY_STATUS_CHANGE))push(Subscribe,0);
 if(ev==ESP_AVRC_CT_CHANGE_NOTIFY_EVT&&p->change_ntf.event_id==ESP_AVRC_RN_PLAY_STATUS_CHANGE){
  int status=p->change_ntf.event_parameter.playback;
  if(status==ESP_AVRC_PLAYBACK_PLAYING)push(Playing,0);
  if(status==ESP_AVRC_PLAYBACK_PAUSED||status==ESP_AVRC_PLAYBACK_STOPPED)push(Paused,0);
  if(status==ESP_AVRC_PLAYBACK_ERROR)push(Fault,0);
  push(Subscribe,0);
 }
}
static void targetCb(esp_avrc_tg_cb_event_t ev,esp_avrc_tg_cb_param_t* p){
 if(ev==ESP_AVRC_TG_CONNECTION_STATE_EVT)push(TG,p->conn_stat.connected,p->conn_stat.remote_bda);
 if(ev==ESP_AVRC_TG_SET_ABSOLUTE_VOLUME_CMD_EVT)push(Volume,p->set_abs_vol.volume);
 if(ev==ESP_AVRC_TG_REGISTER_NOTIFICATION_EVT&&p->reg_ntf.event_id==ESP_AVRC_RN_VOLUME_CHANGE)push(WatchVolume,0);
}
static void audio(const uint8_t *p,uint32_t len){
 if(len<4||broken)return;
 const U gen=generation.load();pcmGen=gen;
 int16_t buf[256];auto data=reinterpret_cast<const int16_t*>(p);
 while(len>=4&&gen==generation.load()){
  if(!xSemaphoreTake(audioLock,pdMS_TO_TICKS(12)))return;
  if(outputGen!=gen||!output.enabled()||broken||generation.load()!=gen){xSemaphoreGive(audioLock);return;}
  uint32_t frames=min(uint32_t(128),len/4);
  for(unsigned j=0;j<frames;j++){buf[2*j]=buf[2*j+1]=output.pcm(output.owner,output.session,data[0],data[1]);data+=2;}
  size_t written=0;int err=i2s_write(I2S_NUM_0,buf,frames*4,&written,pdMS_TO_TICKS(10));
  xSemaphoreGive(audioLock);if(err||written!=frames*4){emergency();return;}len-=frames*4;
 }
}
static void volumeReply(esp_avrc_rn_rsp_t kind){esp_avrc_rn_param_t v{};v.volume=(sys.level+1)*127/4;esp_avrc_tg_send_rn_rsp(ESP_AVRC_RN_VOLUME_CHANGE,kind,&v);}
static void releaseKey(){if(holdKey>=0&&ct)esp_avrc_ct_send_passthrough_cmd(label,holdKey,ESP_AVRC_PT_CMD_STATE_RELEASED);holdKey=-1;}
static void apply(int ev=Tick,int who=0,int value=0){
 int before=sys.owner,level=sys.level;U now=millis();
 sys.step(now,keys,mv,usb,ev,who,value,sys.session,0); // Real notifications carry no synthetic request ID.
 if(!sys.enabled())digitalWrite(AMP_EN,LOW);
 if(before&&!sys.owner){started=false;pcmGen=0;watch=false;releaseKey();}
 if(sys.cmd==Release||sys.cmd==Forget){if(before)esp_a2d_sink_disconnect(addr[before].b);}
 if(sys.cmd==Forget&&persistent)prefs.remove("last");
 if(sys.cmd==Recall)esp_a2d_sink_connect(addr[sys.target].b);
 if(sys.cmd>=Play&&sys.cmd<=Prev&&ct&&ctAddr.same(addr[sys.target])){
  const int table[]={0,ESP_AVRC_PT_CMD_PLAY,ESP_AVRC_PT_CMD_PAUSE,ESP_AVRC_PT_CMD_FORWARD,ESP_AVRC_PT_CMD_BACKWARD};
  releaseKey();holdKey=table[sys.cmd];pressed=now;label=(label+1)%14;esp_avrc_ct_send_passthrough_cmd(label,holdKey,ESP_AVRC_PT_CMD_STATE_PRESSED);
 }
 if(watch&&level!=sys.level&&tg&&sys.owner&&tgAddr.same(addr[sys.owner])){volumeReply(ESP_AVRC_RN_RSP_CHANGED);watch=false;}
}
static void consume(const Msg &m){
 if(m.ev==CT){ct=m.val;ctAddr=m.who;if(!ct)holdKey=-1;return;}
 if(m.ev==TG){tg=m.val;tgAddr=m.who;watch=false;return;}
 if(m.ev==Subscribe){if(ct)esp_avrc_ct_send_register_notification_cmd(15,ESP_AVRC_RN_PLAY_STATUS_CHANGE,0);return;}
 if(m.ev==Join){
  int remembered=sys.saved;int slot=!remembered?1:addr[remembered].same(m.who)?remembered:3-remembered;
  apply(Join,slot);
  if(sys.owner!=slot){esp_a2d_sink_disconnect(const_cast<uint8_t*>(m.who.b));return;}
  linkedGen=m.gen;started=false;pcmGen=0;addr[slot]=m.who;
  if(persistent&&slot!=remembered)prefs.putBytes("last",m.who.b,6);
  return;
 }
 int p=sys.owner;if(!p)return;
 if(m.ev==Leave){if(addr[p].same(m.who))apply(Leave,p);return;}
 if(m.gen!=linkedGen)return;
 if(m.ev==Volume||m.ev==WatchVolume){
  if(!tg||!addr[p].same(tgAddr))return;
  if(m.ev==WatchVolume){volumeReply(ESP_AVRC_RN_RSP_INTERIM);watch=true;}
  else if(!m.val)apply(Paused,p);else apply(Volume,p,(m.val-1)*4/127);
 }else if(m.ev==Playing||m.ev==Paused||m.ev==Fault){if(ct&&addr[p].same(ctAddr))apply(m.ev,p);}
 else if(addr[p].same(m.who)){
  if(m.ev==Rate){xSemaphoreTake(audioLock,portMAX_DELAY);digitalWrite(AMP_EN,LOW);i2s_zero_dma_buffer(I2S_NUM_0);if(i2s_set_sample_rates(I2S_NUM_0,m.val))emergency();xSemaphoreGive(audioLock);}
  if(m.ev==StreamOn||m.ev==StreamOff){started=m.ev==StreamOn;if(!started)pcmGen=0;apply(m.ev,p);}
 }
}
void setup(){
 Serial.begin(115200);pinMode(AMP_EN,OUTPUT);digitalWrite(AMP_EN,LOW);pinMode(LED_D2,OUTPUT);
 for(int i:{KEY_M,KEY_PLAY,KEY_P,PG_N,VBAT_ADC})pinMode(i,INPUT);
 queueBT=xQueueCreate(64,sizeof(Msg));audioLock=xSemaphoreCreateMutex();if(!queueBT||!audioLock)return;
 persistent=prefs.begin("echo03",false);bool saved=persistent&&prefs.getBytesLength("last")==6&&prefs.getBytes("last",addr[1].b,6)==6;
 sys.boot(saved?1:0,millis());
 i2s_config_t cfg={};cfg.mode=i2s_mode_t(I2S_MODE_MASTER|I2S_MODE_TX);cfg.sample_rate=44100;cfg.bits_per_sample=I2S_BITS_PER_SAMPLE_16BIT;cfg.channel_format=I2S_CHANNEL_FMT_RIGHT_LEFT;cfg.communication_format=I2S_COMM_FORMAT_STAND_I2S;cfg.intr_alloc_flags=ESP_INTR_FLAG_LEVEL1;cfg.dma_buf_count=8;cfg.dma_buf_len=128;cfg.tx_desc_auto_clear=true;
 i2s_pin_config_t pins={};pins.mck_io_num=I2S_PIN_NO_CHANGE;pins.bck_io_num=BCK;pins.ws_io_num=WS;pins.data_out_num=DOUT;pins.data_in_num=I2S_PIN_NO_CHANGE;
 ESP_ERROR_CHECK(i2s_driver_install(I2S_NUM_0,&cfg,0,nullptr));ESP_ERROR_CHECK(i2s_set_pin(I2S_NUM_0,&pins));
 if(!btStart()){Serial.println("BT start failed; output muted");return;}
 ESP_ERROR_CHECK(esp_bluedroid_init());ESP_ERROR_CHECK(esp_bluedroid_enable());ESP_ERROR_CHECK(esp_bt_dev_set_device_name("ECHO T03.03"));
 ESP_ERROR_CHECK(esp_avrc_ct_init());ESP_ERROR_CHECK(esp_avrc_ct_register_callback(rc));ESP_ERROR_CHECK(esp_avrc_tg_init());ESP_ERROR_CHECK(esp_avrc_tg_register_callback(targetCb));
 esp_avrc_rn_evt_cap_mask_t cap{};esp_avrc_rn_evt_bit_mask_operation(ESP_AVRC_BIT_MASK_OP_SET,&cap,ESP_AVRC_RN_VOLUME_CHANGE);ESP_ERROR_CHECK(esp_avrc_tg_set_rn_evt_cap(&cap));
 ESP_ERROR_CHECK(esp_a2d_register_callback(event));ESP_ERROR_CHECK(esp_a2d_sink_register_data_callback(audio));ESP_ERROR_CHECK(esp_a2d_sink_init());
 ESP_ERROR_CHECK(esp_bt_gap_set_scan_mode(ESP_BT_CONNECTABLE,ESP_BT_GENERAL_DISCOVERABLE));running=true;
}
void loop(){
 if(!running){delay(20);return;}
 static U sampled=0;static bool first=true;U now=millis();if(first||now-sampled>=20){sampled=now;mv=2*analogReadMilliVolts(VBAT_ADC);first=false;}
 keys=(!digitalRead(KEY_M))|((!digitalRead(KEY_PLAY))<<1)|((!digitalRead(KEY_P))<<2);usb=!digitalRead(PG_N);
 if(holdKey>=0&&now-pressed>=60)releaseKey();
 Msg m;for(int i=0;i<64&&xQueueReceive(queueBT,&m,0);++i)consume(m);
 if(broken.exchange(false))apply(Fault,sys.owner);
 apply();
 if(started&&sys.owner&&linkedGen==generation.load()&&pcmGen.exchange(0)==linkedGen){
  if(sys.demand&&!sys.stream)apply(StreamOn,sys.owner);
  apply(Packet,sys.owner);
 }
 xSemaphoreTake(audioLock,portMAX_DELAY);
 bool en=sys.enabled()&&!broken&&linkedGen==generation.load();
 if(!en||outputGen!=linkedGen){digitalWrite(AMP_EN,LOW);if(output.enabled())i2s_zero_dma_buffer(I2S_NUM_0);}
 output=sys;outputGen=en?linkedGen:0;digitalWrite(AMP_EN,en);xSemaphoreGive(audioLock);
 digitalWrite(LED_D2,sys.lamp());delay(1);
}
