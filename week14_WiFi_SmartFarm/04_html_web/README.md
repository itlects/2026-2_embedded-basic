# 04 HTML 페이지 먼저 만들기
1. index.html을 VS Code에서 열고 탐색기에서 더블클릭해 PC 브라우저에 표시한다. ON/OFF 버튼으로 화면상의 LED가 변화하는지 확인한다(실제 보드는 연결되지 않는다).
2. 제목/배경색/버튼 문구 중 하나를 수정하고 저장 후 브라우저 F5.
3. 수정한 HTML을 ESP32에서 그대로 서비스하기 위해 이 폴더에서 `py build_header.py` 실행. 04_html_esp32/page.h가 자동 생성된다. Python 없이 진행하면 page.h의 R"WEBPAGE(... )WEBPAGE" 사이에 HTML을 복사해도 된다.
4. Arduino IDE에서 04_html_esp32/04_html_esp32.ino 열기. index.html이 원본, page.h가 HTML을 담은 헤더, .ino가 Wi-Fi/WebServer/GPIO 제어 담당이다.
5. 기존 예제2의 LED 회로 그대로 사용. V3/V4 GPIO14 또는 S3 GPIO11 → 330Ω → LED 긴 다리, 짧은 다리 → GND. SSID/PASS 수정, 업로드, Serial Monitor 115200에서 IP를 확인한다.
6. 동일 실습 LAN 브라우저에서 http://실제IP 접속. ON/OFF 버튼을 눌러 실물 LED와 화면의 상태가 일치하는지 확인한다.
7. HTML 변경 후 헤더 재생성 및 다시 업로드해야 적용된다. 4개 파일을 같이 보관한다.

| 경로 | 방식 | 역할 |
| --- | --- | --- |
| / | GET | HTML 전송 |
| /state | GET | LED 상태 JSON |
| /on | POST | LED 켜기 |
| /off | POST | LED 끄기 |

외부 포트 공개 금지. PC 미리보기는 file:// 전용이며 하드웨어 통신하지 않는다. 실제 테스트는 ESP32에 업로드하여 진행한다.
