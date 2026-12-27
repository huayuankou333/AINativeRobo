// Run unmodified firmware application with a host boundary at ESP-IDF & Arduino.
// No radio, SBC codec, FreeRTOS scheduling or physical I2S timing is emulated.
#include <algorithm>
#include <atomic>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cmath>
#include <vector>
#include <string>
using std::min;
#define ESP_ERROR_CHECK(e) assert((e)==0)
enum {LOW=0,HIGH=1,INPUT,OUTPUT,ESP_A2D_CONNECTION_STATE_EVT,ESP_A2D_CONNECTION_STATE_CONNECTED,ESP_A2D_AUDIO_STATE_EVT,ESP_A2D_AUDIO_STATE_STARTED,ESP_A2D_AUDIO_CFG_EVT,ESP_A2D_MCT_SBC,ESP_AVRC_CT_CONNECTION_STATE_EVT,ESP_AVRC_PT_CMD_STATE_RELEASED,ESP_AVRC_PT_CMD_STATE_PRESSED,ESP_AVRC_PT_CMD_PLAY,ESP_AVRC_PT_CMD_PAUSE,ESP_BT_CONNECTABLE,ESP_BT_GENERAL_DISCOVERABLE,I2S_MODE_MASTER=1,I2S_MODE_TX=2,I2S_BITS_PER_SAMPLE_16BIT=16,I2S_CHANNEL_FMT_RIGHT_LEFT,I2S_COMM_FORMAT_STAND_I2S,ESP_INTR_FLAG_LEVEL1,I2S_NUM_0=0,I2S_PIN_NO_CHANGE=-1};
using esp_a2d_cb_event_t=int;using esp_avrc_ct_cb_event_t=int;using i2s_mode_t=int;

struct esp_a2d_cb_param_t{struct{int state;uint8_t remote_bda[6];}conn_stat,audio_stat;struct{uint8_t remote_bda[6];struct{int type;struct{int sbc[1];}cie;}mcc;}audio_cfg;};
struct i2s_config_t{int mode,sample_rate,bits_per_sample,channel_format,communication_format,intr_alloc_flags,dma_buf_count,dma_buf_len,tx_desc_auto_clear;};
struct i2s_pin_config_t{int mck_io_num,bck_io_num,ws_io_num,data_out_num,data_in_num;};
struct {void begin(int){}void println(const char*){}}Serial;
static int now_ms,adc_mv,down,outputs[40],fs,commands,clears;static bool has_usb,up,minusHeld;
struct esp_avrc_ct_cb_param_t;static void (*linkcb)(int,esp_a2d_cb_param_t*);static void (*streamcb)(const uint8_t*,uint32_t);static void (*rccb)(int,esp_avrc_ct_cb_param_t*);
static std::vector<int16_t> out;
void pinMode(int,int){}void digitalWrite(int pin,int v){outputs[pin]=v;}int digitalRead(int pin){return pin==32?!minusHeld:pin==25?!down:pin==35?!has_usb:pin==33?!up:1;}
int analogReadMilliVolts(int pin){assert(pin==34);return adc_mv;}int millis(){return now_ms;}void delay(int){}int pdMS_TO_TICKS(int n){return n;}
int i2s_driver_install(int,i2s_config_t*c,int,void*){assert(c->bits_per_sample==16 && c->communication_format==I2S_COMM_FORMAT_STAND_I2S);fs=c->sample_rate;return 0;}
int i2s_set_pin(int,i2s_pin_config_t*p){assert(p->bck_io_num==19&&p->ws_io_num==21&&p->data_out_num==18);return 0;}
int i2s_set_sample_rates(int,int r){fs=r;return 0;}void i2s_zero_dma_buffer(int){clears++;}
int i2s_write(int,int16_t*buf,size_t n,size_t*w,int){assert(outputs[16]&&n%4==0);out.insert(out.end(),buf,buf+n/2);*w=n;return 0;}
static std::string advertised; static bool visible=false;
bool btStart(){return true;}int esp_bluedroid_init(){return 0;}int esp_bluedroid_enable(){return 0;}int esp_bt_dev_set_device_name(const char* name){advertised=name;return 0;}int esp_avrc_ct_init(){return 0;}int esp_a2d_sink_init(){return 0;}int esp_bt_gap_set_scan_mode(int a,int b){visible=a==ESP_BT_CONNECTABLE&&b==ESP_BT_GENERAL_DISCOVERABLE;return 0;}
int esp_avrc_ct_register_callback(decltype(rccb) f){rccb=f;return 0;}int esp_a2d_register_callback(decltype(linkcb) f){linkcb=f;return 0;}int esp_a2d_sink_register_data_callback(decltype(streamcb) f){streamcb=f;return 0;}
#include <cstring>
#include <deque>
#include <array>
#define ECHO_HOST 1
enum { ESP_A2D_CONNECTION_STATE_DISCONNECTED=0,ESP_AVRC_CT_GET_RN_CAPABILITIES_RSP_EVT=300,ESP_AVRC_CT_CHANGE_NOTIFY_EVT,ESP_AVRC_BIT_MASK_OP_TEST,ESP_AVRC_BIT_MASK_OP_SET,ESP_AVRC_RN_PLAY_STATUS_CHANGE,ESP_AVRC_PLAYBACK_PLAYING,ESP_AVRC_PLAYBACK_PAUSED,ESP_AVRC_PLAYBACK_STOPPED,ESP_AVRC_PLAYBACK_ERROR,ESP_AVRC_TG_CONNECTION_STATE_EVT,ESP_AVRC_TG_SET_ABSOLUTE_VOLUME_CMD_EVT,ESP_AVRC_TG_REGISTER_NOTIFICATION_EVT,ESP_AVRC_RN_VOLUME_CHANGE,ESP_AVRC_RN_RSP_CHANGED,ESP_AVRC_RN_RSP_INTERIM,ESP_AVRC_PT_CMD_FORWARD,ESP_AVRC_PT_CMD_BACKWARD,portMAX_DELAY };
using esp_avrc_tg_cb_event_t=int;using esp_avrc_rn_evt_cap_mask_t=int;using esp_avrc_rn_rsp_t=int;
struct esp_avrc_rn_param_t {int volume,playback;};
struct esp_avrc_ct_cb_param_t{struct{bool connected;uint8_t remote_bda[6];}conn_stat;struct{int evt_set;}get_rn_caps_rsp;struct{int event_id;esp_avrc_rn_param_t event_parameter;}change_ntf;struct{int event_id;}reg_ntf;struct{int volume;}set_abs_vol;};
using esp_avrc_tg_cb_param_t=esp_avrc_ct_cb_param_t;
struct Preferences{uint8_t saved[6]={};int n=0;bool begin(const char*,bool){return true;}int getBytesLength(const char*){return n;}int getBytes(const char*,void *d,int l){memcpy(d,saved,n);return n;}void putBytes(const char*,const void*d,int l){memcpy(saved,d,l);n=l;}void remove(const char*){n=0;}};
using QueueHandle_t=int;using SemaphoreHandle_t=int;
static int bytes;static bool locked;std::deque<std::vector<uint8_t>> fifo;
int xQueueCreate(int,int sz){bytes=sz;return 1;}int xQueueSend(int,void *data,int){auto p=(uint8_t*)data;fifo.emplace_back(p,p+bytes);return 1;}
int xQueueReceive(int,void *data,int){if(fifo.empty())return 0;memcpy(data,fifo.front().data(),bytes);fifo.pop_front();return 1;}
int xSemaphoreCreateMutex(){return 1;}int xSemaphoreTake(int,int){assert(!locked);locked=true;return 1;}void xSemaphoreGive(int){assert(locked);locked=false;}
static int lastCmd,recall,disconnect,lastVol,subscribed;static decltype(rccb) tgcb;
int esp_avrc_ct_send_get_rn_capabilities_cmd(int){return 0;}int esp_avrc_tg_init(){return 0;}int esp_avrc_tg_register_callback(decltype(rccb) f){tgcb=f;return 0;}
int esp_avrc_tg_set_rn_evt_cap(int*){return 0;}int esp_avrc_rn_evt_bit_mask_operation(int,int*,int){return 1;}
int esp_avrc_ct_send_register_notification_cmd(int,int,int){subscribed++;return 0;}int esp_avrc_tg_send_rn_rsp(int,int,esp_avrc_rn_param_t*p){lastVol=p->volume;return 0;}
int esp_avrc_ct_send_passthrough_cmd(int,int cmd,int state){if(state==ESP_AVRC_PT_CMD_STATE_PRESSED){commands++;lastCmd=cmd;}return 0;}
int esp_a2d_sink_connect(uint8_t*a){recall=a[0];return 0;}int esp_a2d_sink_disconnect(uint8_t*a){disconnect=a[0];return 0;}
#include "../firmware/src/main.cpp"
static int peer=1;static bool packets;static int16_t buffer[96];static int frames=0;
void run(int n){for(int i=0;i<n;i++){
 ++now_ms;loop();out.clear();if(packets){for(int j=0;j<96;j++)buffer[j]=peer==1?10000:-8000;streamcb((uint8_t*)buffer,sizeof(buffer));}
 if(!out.empty()){assert(out.size()==96&&outputs[16]);frames+=48;}
}}
void key(int duration=52){down=1;run(duration);down=0;run(20);}
void connectTo(int p,bool connected=true){peer=p;packets=false;esp_a2d_cb_param_t e{};esp_avrc_ct_cb_param_t a{};
 e.conn_stat.remote_bda[0]=p;e.conn_stat.state=connected?int(ESP_A2D_CONNECTION_STATE_CONNECTED):0;linkcb(ESP_A2D_CONNECTION_STATE_EVT,&e);
 a.conn_stat.remote_bda[0]=p;a.conn_stat.connected=connected;rccb(ESP_AVRC_CT_CONNECTION_STATE_EVT,&a);tgcb(ESP_AVRC_TG_CONNECTION_STATE_EVT,&a);
 if(connected){rccb(ESP_AVRC_CT_GET_RN_CAPABILITIES_RSP_EVT,&a);e.audio_cfg.remote_bda[0]=p;e.audio_cfg.mcc.type=ESP_A2D_MCT_SBC;e.audio_cfg.mcc.cie.sbc[0]=0x10;linkcb(ESP_A2D_AUDIO_CFG_EVT,&e);}run(5);}
void status(int s){esp_avrc_ct_cb_param_t a{};a.change_ntf.event_id=ESP_AVRC_RN_PLAY_STATUS_CHANGE;a.change_ntf.event_parameter.playback=s;rccb(ESP_AVRC_CT_CHANGE_NOTIFY_EVT,&a);run(2);}
void streaming(bool yes){esp_a2d_cb_param_t e{};e.audio_stat.remote_bda[0]=peer;e.audio_stat.state=yes?ESP_A2D_AUDIO_STATE_STARTED:0;linkcb(ESP_A2D_AUDIO_STATE_EVT,&e);packets=yes;run(4);}
void quiet(){assert(!outputs[16]&&out.empty());}void audible(int sample){assert(outputs[16]&&out.size()==96);for(auto s:out)assert(s==sample);}
void request(){key();assert(lastCmd==ESP_AVRC_PT_CMD_PLAY);status(ESP_AVRC_PLAYBACK_PLAYING);streaming(true);}
void record(const char *name){printf("%s,%d,%d,%d,%d,%d,%d,%d\n",name,now_ms,peer,outputs[16],outputs[26],out.empty()?0:out.front(),frames,clears);}
int main(){
 puts("check,ms,phone,gpio16,gpio26,sample,frames_cumulative,dma_clears");adc_mv=1950;setup();assert(running&&linkcb&&streamcb&&tgcb&&rccb);connectTo(1);quiet();assert(fs==48000&&subscribed&&prefs.saved[0]==1);record("pair");
 request();audible(1250);record("play");
 status(ESP_AVRC_PLAYBACK_PAUSED);streaming(false);quiet();record("remote_pause");request();audible(1250);record("resume_by_key");
 streaming(false);quiet();run(500);streaming(true);audible(1250);record("stall_recovery");
 streaming(false);key();assert(lastCmd==ESP_AVRC_PT_CMD_PAUSE);streaming(true);quiet();record("stall_cancel");
 key();run(2200);quiet();assert(lastCmd==ESP_AVRC_PT_CMD_PAUSE);record("timeout");request();audible(1250);record("retry");
 esp_avrc_tg_cb_param_t t{};t.set_abs_vol.volume=127;tgcb(ESP_AVRC_TG_SET_ABSOLUTE_VOLUME_CMD_EVT,&t);run(5);audible(3356);record("remote_volume");
 t.reg_ntf.event_id=ESP_AVRC_RN_VOLUME_CHANGE;tgcb(ESP_AVRC_TG_REGISTER_NOTIFICATION_EVT,&t);minusHeld=true;run(60);minusHeld=false;run(40);assert(lastVol==95);audible(2136);record("local_volume");
 adc_mv=1720;run(40);quiet();record("low");has_usb=true;run(20);quiet();request();audible(2136);record("external_power");
 adc_mv=1950;run(25);key(950);quiet();assert(disconnect==1);connectTo(1,false);connectTo(2);quiet();assert(prefs.saved[0]==2);request();audible(-1000);record("transfer_B");
 connectTo(2,false);quiet();run(1100);assert(recall==2);connectTo(2);quiet();record("recall_B");
 request();audible(-1000);packets=false;run(190);quiet();record("starved");packets=true;run(10);audible(-1000);record("refill");
 minusHeld=true;run(28);up=true;run(1350);minusHeld=false;run(25);up=false;run(30);quiet();assert(prefs.n==0);record("forget");return 0;
}


