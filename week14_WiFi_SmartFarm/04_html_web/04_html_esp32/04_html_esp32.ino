#include <WiFi.h>
#include <WebServer.h>
#include "page.h"
#if CONFIG_IDF_TARGET_ESP32S3
const int LED = 11;
#else
const int LED = 14;
#endif
const char* SSID = "YOUR_WIFI";
const char* PASS = "YOUR_PASSWORD";
WebServer server(80);
bool on = false;
void sendState() {
  server.send(200, "application/json", on ? "{\"on\":true}" : "{\"on\":false}");
}
void setup() {
  pinMode(LED, OUTPUT); digitalWrite(LED, LOW);
  Serial.begin(115200);
  WiFi.mode(WIFI_STA); WiFi.begin(SSID, PASS);
  unsigned long start = millis();
  while (WiFi.status() != WL_CONNECTED && millis()-start < 20000) delay(500);
  if(WiFi.status()!=WL_CONNECTED){Serial.println("STA FAILED");return;}
  Serial.println(WiFi.localIP());
  server.on("/", HTTP_GET, [](){ server.send_P(200, "text/html; charset=utf-8", PAGE); });
  server.on("/state", HTTP_GET, sendState);
  server.on("/on", HTTP_POST, [](){on=true;digitalWrite(LED,HIGH);sendState();});
  server.on("/off", HTTP_POST, [](){on=false;digitalWrite(LED,LOW);sendState();});
  server.begin();
}
void loop(){if(WiFi.status()==WL_CONNECTED) server.handleClient();delay(2);}
