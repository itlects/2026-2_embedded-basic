> 
오늘의 학습 질문: 인터넷이 없는 공유기에 연결해도 스마트팜을 조작할 수 있을까? 휴대폰의 웹 버튼이 어떤 과정을 거쳐 실제 펌프를 켤까?


# 14주차 · Wi-Fi 스마트팜 완성

13주차 통합 워크북을 완성하는 3시간 실습입니다. 최종 결과: 휴대폰/PC 브라우저에 토양수분, 온습도, AUTO, 펌프 상태가 표시되고 버튼으로 제어하며 CSV를 내려받습니다.

- [13주차 통합 워크북](https://app.notion.com/p/422b2e6bf80781e6b9c1f437dab6c494)
- [14주차 소스 및 그림 — GitHub](https://github.com/itlects/2026-2_embedded-basic/tree/main/week14_WiFi_SmartFarm)
- [14주차 다운로드 — Google Drive](https://drive.google.com/drive/folders/1GC_RTzf-G40Aaa3dEuPAA2xbP_P--pZp)
- [14주차 결과보고 안내](https://app.notion.com/p/429b2e6bf807804dafa3c714187b9d4c)

## 학습 목표 및 시간표

| 시간 | 단계 | 학생 확인 |
| --- | --- | --- |
| 0~25분 | 이론/보드·부품·안전 확인 | 3.3V, GPIO, STA, IP 설명 |
| 25~55분 | 예제1 핫스팟 STA | Serial IP / 웹 화면 |
| 55~85분 | 예제1 오프라인 ipTIME | WAN 없이 HTTP 접속 |
| 85~110분 | 예제2 LED 웹 제어 | ON/OFF 및 실물 LED |
| 110~160분 | 워크북 통합 스마트팜 | 센서/버튼/릴레이/CSV |
| 160~180분 | 시험표 작성 및 제출 준비 | PDF와 프로젝트 ZIP |

## 1. 이론: Wi-Fi와 웹 서비스

Wi-Fi는 무선 LAN 연결 기술이다. STA(Station)는 공유기/핫스팟에 접속하는 단말, AP는 접속 지점이다. DHCP는 접속한 장치에 IP 주소를 배정한다. 같은 LAN 안에서는 WAN 인터넷이 없어도 ESP32 웹 서버(HTTP 80번 포트)와 통신할 수 있다. IP는 예시가 아니라 Serial Monitor에 표시된 값을 사용한다.

| 기술 | 실제 작동 |
| --- | --- |
| SSID | 연결할 무선 네트워크 이름 |
| DHCP | ESP32와 PC/휴대폰에 사설 IP 배정 |
| GET / | 브라우저가 HTML 요청 |
| GET /api/state | JavaScript가 센서 JSON 요청 |
| POST /api/cmd?c=water | 웹 버튼 → 펌프 명령 |
| GET /data.csv | LittleFS의 기록 읽기 |

HTML은 화면 구조, CSS는 꾸미기, JavaScript는 센서 갱신과 명령 전달을 담당한다. 서버는 ESP32 안에서 실행되므로 웹 호스팅, 인터넷, 외부 CDN이 필요 없다. 인터넷 없는 환경에서는 NTP 시간 동기화가 실패할 수 있어 CSV에 boot+초가 기록된다. 실습용 격리망에서만 사용하고 공유기 포트 포워딩은 설정하지 않는다.

## 2. 보드 및 부품

| 부품 | 수량 | 동작 |
| --- | --- | --- |
| ESP32 DevKit V3 또는 DevKitC V4 | 1 | 2.4 GHz Wi-Fi, 3.3V 로직 |
| ESP32-S3-WROOM-1 N16R8 개발보드 | 1(대체) | 16MB Flash, 8MB PSRAM, GPIO 배치 상이 |
| 토양수분 모듈 AO/DO | 1 | AO: ADC 값, DO: 비교기 출력 |
| DHT22 | 1 | 온도 °C / 상대습도 % |
| LCD1602 I2C | 1 | 16문자×2줄 |
| 양방향 I2C 레벨 시프터 | 1 | 3.3V↔5V 변환 |
| LED / 330Ω / 버튼 | 각 4 | 상태 표시 / INPUT_PULLUP |
| 수동 부저 | 1 | 주파수에 따른 소리, 필요 시 트랜지스터 |
| 3.3V 입력 호환 릴레이, DC 펌프 | 각 1 | 접점 NO/COM으로 별도 전원 제어 |
| 브레드보드, 점퍼선, 10kΩ | 각 필요수량 | 연결 및 DHT 풀업 |
| Arduino UNO R3 | 선택 | 별도 학습용, 펌프 전원 공급원으로 가정하지 않음 |

참고 사진 및 핀맵: [DevKitC V4 공식 사진·핀 헤더](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32/esp32-devkitc/user_guide.html), [ESP32-S3 DevKitC-1](https://docs.espressif.com/projects/esp-idf/en/v4.4.7/esp32s3/hw-reference/esp32s3/user-guide-devkitc-1.html), [Freenove N16R8 사진·부품 튜토리얼](https://docs.freenove.com/projects/fnk0083/en/latest/fnk0083/codes/C/Preface.html).

V3 보드는 제조사에 따라 헤더 위치/핀 개수가 다르므로 실물 실크스크린 GPIO 번호를 기준으로 연결한다. S3 N16R8은 모듈 명칭이므로 개발보드 헤더에 해당 핀이 노출되는지 확인한다. ESP32는 GPIO34/35가 입력 전용이고 ADC2는 Wi-Fi 사용 중 충돌 가능성이 있어 토양 AO는 ADC1 GPIO34를 사용한다. S3에서는 ADC1 GPIO4를 사용한다. S3의 Flash/PSRAM 관련 GPIO 및 USB GPIO19/20, 부트 스트랩 핀은 이번 배선에서 피한다.

| 기능 | V3/V4 GPIO | S3 GPIO |
| --- | --- | --- |
| Soil AO / DO | 34 / 35 | 4 / 5 |
| DHT22 DATA | 19 | 6 |
| LCD SDA/SCL | 21 / 22 | 9 / 10 |
| Relay / buzzer | 23 / 27 | 7 / 8 |
| LED1~4 | 14 / 13 / 4 / 18 | 11 / 12 / 13 / 14 |
| BTN1~4 | 32 / 33 / 25 / 26 | 15 / 16 / 17 / 18 |

> 
전원 OFF 상태에서 배선한다. 3.3V GPIO에 5V 신호를 직접 연결하지 않는다. 5V LCD 백팩은 양방향 I2C 시프터 LV=3.3V/HV=5V로 연결한다. 시프터나 3.3V 호환 릴레이가 없으면 해당 부품은 생략하거나 교수자 확인 후 실습한다. 펌프는 정격 전압·기동 전류가 충분한 별도 DC 전원 및 역기전력 보호를 사용한다. USB/UNO의 5V 핀에 펌프를 직접 연결하지 않는다. 물·전선을 분리하고 펌프 연결 전 LED로 먼저 검사한다.


## 3. 환경 준비

Arduino IDE 2.x → Boards Manager에서 esp32 by Espressif Systems 설치. V3/V4: ESP32 Dev Module, S3: ESP32S3 Dev Module 선택. S3 N16R8의 Flash 16MB, OPI PSRAM 8MB 설정은 실제 보드 사양에 맞추고 LittleFS를 포함한 partition scheme을 선택한다. Tools → Port에서 USB COM 선택. Serial Monitor 115200 baud. 라이브러리 관리자에서 DHT sensor library(Adafruit), Adafruit Unified Sensor, LiquidCrystal I2C(Frank de Brabander) 설치. WiFi/WebServer/Wire/LittleFS는 ESP32 코어에 포함된다.

## 4. 예제 1 — Wi-Fi 연결과 웹 응답

![USB 연결](https://raw.githubusercontent.com/itlects/2026-2_embedded-basic/main/week14_WiFi_SmartFarm/images/01_sta.svg)

[01_sta_test.ino](https://github.com/itlects/2026-2_embedded-basic/tree/main/week14_WiFi_SmartFarm/01_sta_test)

### A. 휴대폰 핫스팟

1. Android: 설정 → 연결/네트워크 → 모바일 핫스팟. 2.4GHz, WPA2 호환 설정. iPhone: 설정 → 개인용 핫스팟 → 다른 사람의 연결 허용, 필요 시 호환성 최대화. 팀별 고유 SSID·암호 지정.
2. PC/두 번째 휴대폰을 핫스팟에 연결한다. 핫스팟 제공 휴대폰 자체는 기종에 따라 클라이언트 접근을 제한하므로 두 번째 단말로 시험한다.
3. 코드의 SSID/PASS를 실제 값으로 수정하고 USB 업로드. Serial Monitor 115200에서 Open http://...와 Subnet 출력 확인.
4. 같은 핫스팟에 연결된 PC 브라우저 주소창에 http://실제IP 입력. ESP32 Wi-Fi OK 표시를 캡처한다.
5. IP가 없으면 SSID, 암호, 2.4GHz, WPA2, 신호 확인. IP가 있어도 접속 안 되면 핫스팟의 단말 간 통신 차단 여부를 확인하고 ipTIME 또는 다른 핫스팟으로 전환. 핫스팟은 모바일 데이터가 소비될 수 있다.

### B. 인터넷 미연결 ipTIME 공유기

1. 공유기 전원만 연결하고 WAN 포트에는 인터넷선을 꽂지 않는다. 교수자가 허용한 관리 계정으로만 설정한다.
2. PC를 공유기 LAN 포트 또는 기존 Wi-Fi에 연결. Windows 명령 프롬프트 ipconfig의 기본 게이트웨이를 확인한다(예: 192.168.0.1). 브라우저로 게이트웨이 주소를 입력한다.
3. 관리도구 → 무선 설정(모델별 이름 상이)에서 2.4GHz SSID/암호, WPA2-AES 호환 설정. LAN DHCP 서버가 켜져 있는지 확인한다. 게스트망/무선 단말 격리는 사용하지 않는다.
4. PC/휴대폰을 해당 SSID에 접속한다. '인터넷 없음' 메시지는 정상이며 연결 유지 선택. 필요 시 모바일 데이터 자동 전환을 잠시 끈다.
5. 같은 예제1 코드의 SSID/PASS만 변경하고 업로드. Serial IP 확인. 예: ESP32 192.168.0.23, PC 192.168.0.15, 마스크 255.255.255.0인 경우 같은 서브넷이다.
6. PC/휴대폰에서 http://192.168.0.23 (실제 출력 주소 사용). 화면이 보이면 성공. WAN 연결 없이 웹 화면이 열린 증거를 캡처한다.

```cpp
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

```

## 5. 예제 2 — 웹 버튼 → LED

![LED 연결](https://raw.githubusercontent.com/itlects/2026-2_embedded-basic/main/week14_WiFi_SmartFarm/images/02_led.svg)

[02_web_led.ino](https://github.com/itlects/2026-2_embedded-basic/tree/main/week14_WiFi_SmartFarm/02_web_led)

1. USB를 뽑고 브레드보드의 서로 다른 열에 LED 두 다리를 놓는다. GPIO14(V3/V4) 또는 GPIO11(S3) → 330Ω → 긴 다리 Anode, 짧은 다리 Cathode → GND 전원줄. GND 전원줄은 보드 GND와 연결한다.
2. 예제2에 실제 SSID/PASS 설정, 업로드. Serial에 IP 출력. 브라우저로 접속.
3. ON을 누르면 LED가 켜지고 State: ON, OFF는 반대. 개발자 도구 Network에서 POST /on, /off 요청을 관찰한다.

```cpp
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

```

## 6. 워크북 — 13주차 스마트팜 통합

[03_smartfarm.ino 전체 코드](https://github.com/itlects/2026-2_embedded-basic/tree/main/week14_WiFi_SmartFarm/03_smartfarm) · [13주차 Wokwi 회로(가변저항 및 LED 모사)](https://wokwi.com/projects/481621513673382913). Wokwi는 시뮬레이션으로 실제 핫스팟/공유기 접속과 다르다. 기존 그림의 5V I2C 직접 연결 및 UNO 5V 펌프 전원 방식은 사용하지 않는다.

![전체 신호 연결 지도](https://raw.githubusercontent.com/itlects/2026-2_embedded-basic/main/week14_WiFi_SmartFarm/images/03_signal_map.svg)

![별도 펌프 전원 연결](https://raw.githubusercontent.com/itlects/2026-2_embedded-basic/main/week14_WiFi_SmartFarm/images/04_pump.svg)

### 따라하기

1. 전원 OFF. 브레드보드에 3.3V 전원줄과 GND 전원줄 지정. 전원줄이 중간에 끊긴 보드는 점퍼로 연결. 토양센서 3.3V/GND/AO/DO 배선. 토양센서는 탐침만 흙에 넣고 모듈은 젖지 않게 한다.
2. DHT22 VCC/GND/DATA 연결. DATA와 3.3V 사이 10kΩ(모듈에 이미 있을 수 있음). 예제1의 마른 흙/젖은 흙 ADC 측정값을 DRY_RAW/WET_RAW에 기록한다. 두 값이 달라야 한다.
3. LED4개 각각 330Ω 직렬, 버튼4개는 GPIO-GND(INPUT_PULLUP, 눌렀을 때 LOW). 버튼의 내부 연결된 다리 확인 후 브레드보드 중앙 홈을 가로지르게 꽂는다.
4. LCD는 5V 백팩 SDA/SCL을 HV측, ESP32 GPIO를 LV측에 연결한다. 시프터 양쪽 전원 및 GND 연결. 주소 0x27(안 되면 I2C 스캔으로 확인). 부저는 정격/전류 확인 후 필요 시 구동 회로 사용.
5. 릴레이 입력에 3.3V 호환 구동 회로 연결. 펌프는 연결하지 않고 릴레이 동작과 RELAY_ON(HIGH/LOW) 확인. 전원 OFF 후 별도 DC 전원 + → COM, NO → 펌프 +, 펌프 − → 전원 −. DC 모터 역기전력 다이오드는 펌프 양단에 역방향(띠 쪽 +).
6. 03_smartfarm 코드에서 Wi-Fi, 보정 값, RELAY_ON 변경. 보드 타깃에 따라 핀 자동 선택. STA 실패 시 AP로 자동 전환하지 않으므로 Serial 메시지를 확인한다.
7. 펌프 미연결 상태에서 LCD/웹, BTN1~4, LED 1~4, 릴레이 ON/OFF를 확인한다. 작동이 정확할 때만 교수자 확인 후 펌프 연결. 절대 무인 운전하지 않고 이상 시 즉시 전원 분리.
8. 핫스팟 및 ipTIME 환경 각각에서 실제 IP 접속, 센서 표시/명령/CSV 다운로드를 확인한다. 3초 급수 및 20초 휴지시간은 소프트웨어 목표이며 하드웨어 안전장치를 대체하지 않는다.

### 결과 확인

| 시험 | 기대 결과 |
| --- | --- |
| W1 핫스팟 | IP와 웹 화면 표시 |
| W2 ipTIME WAN 미연결 | 브라우저 접속 가능 |
| W3 건조+AUTO | 수분 임계값 미만, 릴레이/펌프 작동 후 3초 정지 |
| W4 수동 급수 | 물리 BTN2 또는 웹 급수 버튼 |
| W5 정지 | BTN3/웹 정지, AUTO 해제 |
| W6 휴지시간 | 정지 후 20초 이내 재급수 차단 |
| W7 CSV | periodic, water_btn/web/auto, stop/time_up 등 기록 |
| W8 LCD/LED | 웹과 상태가 일치 |

### 문제 해결

- STA FAILED: SSID/암호, 2.4GHz, WPA2 확인. AP 접속으로 STA 시험을 대신하지 않는다.
- 브라우저 접속 실패: 같은 SSID인지, 사설 IP 및 마스크, http://, 단말 격리 확인.
- 센서 0 또는 100% 고정: 3.3V 전원, ADC1, 보정 값 확인.
- LCD 오류: 5V 직접 신호 연결 금지, 레벨 시프터, 주소, 명암 확인.
- CSV 실패: LittleFS 파티션/마운트 로그 확인. 재포맷은 데이터 삭제이므로 교수자 안내 후 실시.
- 펌프 작동 이상: 연결 즉시 해제, 독립 전원/NO 접점/트리거 점검.

## 7. 마무리

오늘의 질문: 로컬 HTTP에는 WAN 인터넷이 필요하지 않다. ESP32와 브라우저가 서로 통신 가능한 LAN에 있어야 한다. 웹 버튼은 POST 요청으로 ESP32에 명령을 전달한다. 실제 실행 결과를 표로 기록하고 [과제 제출 안내](https://app.notion.com/p/429b2e6bf807804dafa3c714187b9d4c)를 따른다.

참고: [ESP-IDF S3 Get Started](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/get-started/index.html), [Freenove 튜토리얼](https://docs.freenove.com/projects/fnk0083/en/latest/fnk0083/codes/C/Preface.html). 본 실습은 Arduino 환경이며 ESP-IDF 설치는 필요하지 않다. 코드와 배선은 문서 기반 정적 검토본이며 실물 검증은 수업에서 수행한다.