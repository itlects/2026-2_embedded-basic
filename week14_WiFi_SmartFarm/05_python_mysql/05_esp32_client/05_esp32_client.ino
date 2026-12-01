#include <WiFi.h>
#include <HTTPClient.h>
#include <ArduinoJson.h>
#include <DHT.h>
#if CONFIG_IDF_TARGET_ESP32S3
const int LED=11, DHT_PIN=6, BUZZER=8;
#else
const int LED=14, DHT_PIN=19, BUZZER=27;
#endif
const char* SSID="YOUR_WIFI";
const char* PASS="YOUR_PASSWORD";
const char* URL="http://YOUR_PC_IP:5000/api/exchange";
const char* TOKEN="YOUR_TEAM_DEVICE_TOKEN";
DHT dht(DHT_PIN,DHT22);
bool led=false, synced=false;
uint64_t melodyAck=0, melodyPending=0;
const int NOTES[]={262,330,392,523};
int note=-1;
unsigned long noteAt=0, lastExchange=0, lastWifiRetry=0;

void startMelody(uint64_t seq){
  melodyPending=seq; note=0; noteAt=millis();
  tone(BUZZER,NOTES[0],180);
}
void serviceMelody(){
  if(note<0 || millis()-noteAt<250) return;
  if(++note >= 4){noTone(BUZZER); note=-1; melodyAck=melodyPending; return;}
  tone(BUZZER, NOTES[note], 180); noteAt=millis();
}
void exchange(){
  float t=dht.readTemperature(), h=dht.readHumidity();
  if(isnan(t)||isnan(h)){Serial.println("DHT ERROR");return;}
  JsonDocument body;
  body["temperature"]=t;body["humidity"]=h;
  body["led_actual"]=led;body["melody_ack"]=melodyAck;
  String payload;serializeJson(body,payload);
  HTTPClient http;
  http.setConnectTimeout(1000);http.setTimeout(1500);
  if(!http.begin(URL)) return;
  http.addHeader("Content-Type","application/json");
  http.addHeader("X-Device-Token",TOKEN);
  int status=http.POST(payload);
  if(status==200){
    JsonDocument reply;
    if(!deserializeJson(reply,http.getString()) && reply["led"].is<bool>() && reply["melody_seq"].is<uint64_t>()){
      led=reply["led"].as<bool>();digitalWrite(LED,led?HIGH:LOW);
      uint64_t seq=reply["melody_seq"].as<uint64_t>();
      if(!synced){melodyAck=seq;synced=true;} // skip old requests on reboot
      else if(note<0 && seq>melodyAck) startMelody(seq);
      Serial.printf("HTTP 200 T=%.1f H=%.1f LED=%d\n",t,h,led);
    }
  }else Serial.printf("HTTP %d\n",status);
  http.end();
}
void setup(){
  Serial.begin(115200);
  pinMode(LED,OUTPUT);digitalWrite(LED,LOW);
  pinMode(BUZZER,OUTPUT);digitalWrite(BUZZER,LOW);
  dht.begin();WiFi.mode(WIFI_STA);WiFi.begin(SSID,PASS);
}
void loop(){
  serviceMelody();
  if(WiFi.status()!=WL_CONNECTED){
    if(millis()-lastWifiRetry>=15000){lastWifiRetry=millis();WiFi.reconnect();}
    delay(2);return;
  }
  if(note<0 && millis()-lastExchange>=5000){lastExchange=millis();exchange();}
  delay(2);
}
