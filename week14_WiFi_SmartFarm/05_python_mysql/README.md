# 05 Python + MySQL 스마트팜 — 선택 심화

한 팀에서 ESP32 한 대를 사용한다. Flask는 PC에서 측정 데이터를 받아 MySQL에 저장하고, 다음 교환 요청의 응답으로 LED 및 멜로디 명령을 전달한다. 브라우저는 PC에서 localhost:5000으로 접속한다. 5초 주기로 DHT22를 읽고 마지막 20행을 조회한다. 물리 펌프 제어는 포함하지 않는다.

## 설치 (Windows PowerShell)
1. MySQL 8.0 서버와 Workbench를 실행하고 root 등 관리자 계정으로 schema.sql 실행.
2. Workbench Users and Privileges에서 farm14 계정을 생성(Host 127.0.0.1 또는 서버의 로컬 계정 규칙에 맞게), smartfarm14 스키마에 SELECT/INSERT/UPDATE만 부여한다.
3. 이 폴더에서 다음 실행. 암호와 토큰은 팀별 실제 값으로 바꾸고 공유하지 않는다.

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:FARM_DB_USER="farm14"
$env:FARM_DB_PASSWORD="YOUR_DB_PASSWORD"
$env:FARM_DEVICE_TOKEN="YOUR_UNIQUE_TEAM_TOKEN_16_OR_MORE"
.\.venv\Scripts\python.exe app.py
```

PC 브라우저에서 http://127.0.0.1:5000 접속. ipconfig로 PC Wi-Fi IPv4 주소를 확인한다. ESP32와 PC가 같은 실습 전용 LAN에 접속했는지 확인. Arduino IDE에서 ArduinoJson 7.x 및 DHT/Unified Sensor 설치. 05_esp32_client.ino의 SSID/PASS/URL/TOKEN 수정: URL은 PC IP:5000/api/exchange, TOKEN은 환경변수와 동일. MySQL 암호는 ESP32에 넣지 않는다.

| 부품 | DevKit V3/V4 | S3 N16R8 |
| --- | --- | --- |
| DHT22 DATA | GPIO19 | GPIO6 |
| LED + 330Ω | GPIO14 | GPIO11 |
| 수동부저 구동 | GPIO27 | GPIO8 |

3.3V DHT22 및 DATA 10kΩ 풀업(모듈 내장 시 생략), LED 짧은 다리 GND. 부저는 정격 및 전류 확인 후 필요 시 구동 트랜지스터. 전원을 뽑고 배선. 펌프 연결하지 않음.

Windows 방화벽은 끄지 않는다. 교수자 허가 하에 해당 실습 전용 네트워크에서만 TCP 5000 접근을 허용하고 종료 후 규칙을 제거한다. 포트포워딩 금지, MySQL은 127.0.0.1만 사용한다. HTTP는 암호화되지 않아 팀별 격리망에서만 사용한다.

## 시험
- Serial Monitor 115200: HTTP 200 및 온습도 확인.
- Workbench: `SELECT * FROM smartfarm14.measurements ORDER BY id DESC LIMIT 20;` 실행하여 행 증가 확인.
- PC 웹페이지: LED ON 후 다음 교환(약 5초)에서 실물 켜짐, 다음 측정 행에 실제 상태 기록. OFF도 동일.
- 멜로디 재생 버튼을 눌러 4음이 들리는지 확인. 최초 1회 연결 이후 명령을 보낸다. 한 번에 하나씩 요청, 여러 번 누르면 최신 번호 하나만 처리한다. 연결 끊김/재부팅에 대비한 교육용 동작으로 산업용 안전 제어가 아니다.
- `SELECT * FROM smartfarm14.control_state;` 실행해 요청 상태 확인. 페이지 새로고침하여 완료 번호와 요청 번호 비교.
- 종료: Ctrl+C, ESP32 USB 분리, 방화벽 실습 규칙 제거.

## 문제 해결
STA 연결 오류: SSID/암호/2.4GHz. HTTP -1: PC IP/5000/동일 LAN/방화벽 확인. HTTP 401: 토큰 일치 확인. HTTP 400: 센서값/JSON 확인. HTTP 503: MySQL 서비스, 사용자 권한, 비밀번호 확인. DHT ERROR: 전원/핀/풀업 점검. 데이터베이스에 직접 접근하는 ESP32 코드는 없음.

검증: Python 문법 및 HTML JavaScript 문법 검토. MySQL 및 ESP32 실물 실행은 학생 PC에서 확인해야 한다.
