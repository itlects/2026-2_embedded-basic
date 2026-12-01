#include <WiFi.h>
#include <WebServer.h>
const char* SSID="YOUR_WIFI";
const char* PASS="YOUR_PASSWORD";
WebServer server(80);
void setup(){
  Serial.begin(115200);
  WiFi.mode(WIFI_STA);
  WiFi.begin(SSID,PASS);
  unsigned long start=millis();
  while(WiFi.status()!=WL_CONNECTED && millis()-start<20000){delay(500);Serial.print(".");}
  if(WiFi.status()!=WL_CONNECTED){Serial.println("STA FAILED");return;}
  Serial.print("\nOpen http://");Serial.println(WiFi.localIP());
  Serial.print("Subnet: ");Serial.println(WiFi.subnetMask());
  server.on("/",HTTP_GET,[]{server.send(200,"text/html; charset=utf-8","<h1>ESP32 Wi-Fi OK</h1><p>Local web server</p>");});
  server.begin();
}
void loop(){if(WiFi.status()==WL_CONNECTED) server.handleClient();delay(2);}
