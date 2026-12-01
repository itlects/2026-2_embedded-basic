#include <WiFi.h>
#include <WebServer.h>
#if CONFIG_IDF_TARGET_ESP32S3
const int LED=11;
#else
const int LED=14;
#endif
const char* SSID="YOUR_WIFI";
const char* PASS="YOUR_PASSWORD";
WebServer server(80);
bool on=false;
void page(){
  String h="<meta name='viewport' content='width=device-width'><h1>LED control</h1><p>State: ";
  h+=(on?"ON":"OFF");
  h+="</p><form method='post' action='/on'><button>ON</button></form><form method='post' action='/off'><button>OFF</button></form>";
  server.send(200,"text/html",h);
}
void setup(){
  pinMode(LED,OUTPUT);digitalWrite(LED,LOW);
  Serial.begin(115200);WiFi.mode(WIFI_STA);WiFi.begin(SSID,PASS);
  unsigned long t=millis();
  while(WiFi.status()!=WL_CONNECTED && millis()-t<20000) delay(500);
  if(WiFi.status()!=WL_CONNECTED){Serial.println("STA FAILED");return;}
  Serial.println(WiFi.localIP());
  server.on("/",HTTP_GET,page);
  server.on("/on",HTTP_POST,[]{on=true;digitalWrite(LED,HIGH);page();});
  server.on("/off",HTTP_POST,[]{on=false;digitalWrite(LED,LOW);page();});
  server.begin();
}
void loop(){if(WiFi.status()==WL_CONNECTED)server.handleClient();delay(2);}
