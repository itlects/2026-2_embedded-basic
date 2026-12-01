#include <WiFi.h>
#include <WebServer.h>
#include "page.h"

#if CONFIG_IDF_TARGET_ESP32S3
const int LED[3]={11,12,13}, BTN[3]={15,16,17}, BUZZ=8;
#else
const int LED[3]={14,13,4}, BTN[3]={32,33,25}, BUZZ=27;
#endif
const char* SSID="YOUR_WIFI";
const char* PASS="YOUR_PASSWORD";
WebServer server(80);
bool ledOn[3]={false,false,false};
bool raw[3]={HIGH,HIGH,HIGH}, stable[3]={HIGH,HIGH,HIGH};
unsigned long changed[3]={0,0,0};
const unsigned long DEBOUNCE=40;

const int notes[]={262,294,330,349,392,440,494,523};
const int noteCount=sizeof(notes)/sizeof(notes[0]);
const unsigned long NOTE_MS=300, SOUND_MS=240;
bool playing=false,serverReady=false;
int noteIndex=0;
unsigned long noteAt=0;

void setLED(int i,bool on){
  ledOn[i]=on;
  digitalWrite(LED[i],on?HIGH:LOW);
}
void stopMusic(){
  playing=false;
  noTone(BUZZ);
}
void startMusic(){
  if(playing)return;
  playing=true;noteIndex=0;noteAt=millis();
  tone(BUZZ,notes[noteIndex],SOUND_MS);
}
void updateMusic(){
  if(!playing || millis()-noteAt<NOTE_MS)return;
  noteAt=millis();
  noteIndex=(noteIndex+1)%noteCount;
  tone(BUZZ,notes[noteIndex],SOUND_MS);
}
void updateButtons(){
  unsigned long now=millis();
  for(int i=0;i<3;i++){
    bool v=digitalRead(BTN[i]);
    if(v!=raw[i]){raw[i]=v;changed[i]=now;}
    if(now-changed[i]>=DEBOUNCE && stable[i]!=raw[i]){
      stable[i]=raw[i];
      if(stable[i]==LOW)setLED(i,!ledOn[i]);
    }
  }
}
void sendState(){
  String s="{\"led\":[";
  for(int i=0;i<3;i++){
    if(i)s+=",";
    s+=(ledOn[i]?"true":"false");
  }
  s+="],\"playing\":";
  s+=(playing?"true":"false");
  s+="}";
  server.sendHeader("Cache-Control","no-store");
  server.send(200,"application/json",s);
}
void setup(){
  Serial.begin(115200);
  for(int i=0;i<3;i++){pinMode(LED[i],OUTPUT);setLED(i,false);pinMode(BTN[i],INPUT_PULLUP);}
  pinMode(BUZZ,OUTPUT);digitalWrite(BUZZ,LOW);
  WiFi.mode(WIFI_STA);
  WiFi.begin(SSID,PASS);
  unsigned long start=millis();
  while(WiFi.status()!=WL_CONNECTED && millis()-start<20000){delay(250);Serial.print(".");}
  if(WiFi.status()!=WL_CONNECTED){Serial.println("\nSTA FAILED");return;}
  Serial.print("\nOpen http://");Serial.println(WiFi.localIP());
  server.on("/",HTTP_GET,[]{server.send_P(200,"text/html; charset=utf-8",PAGE);});
  server.on("/api/state",HTTP_GET,sendState);
  server.on("/api/led",HTTP_POST,[]{
    String n=server.arg("n"), on=server.arg("on");
    if((n!="1" && n!="2" && n!="3") || (on!="0" && on!="1")){
      server.send(400,"text/plain","Invalid LED command");return;
    }
    setLED(n.toInt()-1,on=="1");sendState();
  });
  server.on("/api/music",HTTP_POST,[]{
    String on=server.arg("on");
    if(on=="1")startMusic();
    else if(on=="0")stopMusic();
    else{server.send(400,"text/plain","Invalid music command");return;}
    sendState();
  });
  server.begin();serverReady=true;
}
void loop(){
  updateButtons();
  if(serverReady && WiFi.status()==WL_CONNECTED){
    server.handleClient();
    updateMusic();
  }else if(playing)stopMusic();
  delay(2);
}
