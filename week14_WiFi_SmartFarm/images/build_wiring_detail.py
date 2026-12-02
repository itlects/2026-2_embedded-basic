from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent / "detail"
OUT.mkdir(exist_ok=True)
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
BOLD = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
INK="#152d3b"; MUTED="#4c6576"; BLUE="#1262a1"; RED="#c92738"; GND="#20272c"; ORANGE="#c87508"; GREEN="#157a55"
W=1560
def start(n,title,sub,h=880):
    global im,d,H
    H=h
    im=Image.new("RGB",(W,H),"#edf3f7"); d=ImageDraw.Draw(im)
    d.rounded_rectangle((24,24,W-24,H-24),radius=24,fill="white")
    txt(57,46,n,36,BLUE,True);txt(145,44,title,42,INK,True)
    txt(58,111,sub,26,MUTED)
    d.line((58,161,W-58,161),fill="#d8e4ea",width=3)
def txt(x,y,s,size=27,col=INK,b=False,anchor=None):
    d.text((x,y),s,font=ImageFont.truetype(BOLD if b else FONT,size,index=1),fill=col,anchor=anchor)
def line(points,col=BLUE,width=6):
    d.line(points,fill=col,width=width,joint="curve")
def dot(x,y,col=GND):
    d.ellipse((x-6,y-6,x+6,y+6),fill=col)
def box(x,y,x2,y2,label,sub=None,fill="#eef6fb"):
    d.rounded_rectangle((x,y,x2,y2),radius=14,fill=fill,outline="#8ba9bc",width=3)
    txt((x+x2)//2,y+24,label,29,INK,True,"mt")
    if sub: txt((x+x2)//2,y+65,sub,21,MUTED,False,"mt")
def board(x,y,x2,y2):
    d.rounded_rectangle((x,y,x2,y2),radius=16,fill="#1b3a4b")
    txt((x+x2)//2,y+18,"ESP32 GPIO",30,"white",True,"mt")
    txt((x+x2)//2,y+64,"V3/V4 | S3",23,"#cae6f7",False,"mt")
def pin(y,a,b):
    txt(100,y-15,f"{a}  |  {b}",28,"white",True)
    dot(325,y,"white")
def foot(s):
    d.line((58,H-100,W-58,H-100),fill="#d8e4ea",width=3)
    txt(58,H-84,s,23,MUTED)
def save(name):
    im.save(OUT/name,optimize=True)

# LED: resistor, diode polarity, shared return
start("01","LED 4개 연결","보드 종류에 맞는 GPIO 한쪽만 선택 · 330Ω 저항은 LED마다 1개",880)
board(65,190,345,728)
for i,(a,b,role,color) in enumerate(zip([14,13,4,18],[11,12,13,14],["Wi-Fi","건조","펌프","AUTO"],["#e44e4e","#e8b32b","#329a61","#477bd1"])):
    y=322+i*112
    pin(y,a,b); line([(325,y),(480,y)])
    d.rounded_rectangle((480,y-19,650,y+19),radius=7,fill="#f9dfaa",outline="#986227",width=3)
    txt(565,y,"330Ω",25,INK,True,"mm")
    line([(650,y),(765,y)])
    d.polygon([(765,y-25),(765,y+25),(815,y)],fill=color,outline=INK)
    line([(815,y-28),(815,y+28)],GND,5)
    line([(815,y),(1360,y)],GND,5);dot(1360,y)
    txt(695,y-55,"A +",23,BLUE,True);txt(820,y-55,"K −",23,GND,True)
    txt(890,y-46,f"LED{i+1} · {role}",27,INK,True)
line([(1360,294),(1360,710),(325,710)],GND,6);dot(325,710,"white")
txt(110,694,"GND",27,"white",True);txt(1380,340,"GND",25,GND,True)
foot("긴 다리(A) → 저항 쪽 / 짧은 다리(K) → GND. USB를 뽑은 뒤 연결합니다.")
save("01_led4.png")

# Buttons
start("02","푸시버튼 4개 연결","INPUT_PULLUP: 누르지 않으면 HIGH, 누르면 LOW",880)
board(65,190,345,728)
for i,(a,b,role) in enumerate(zip([32,33,25,26],[15,16,17,18],["AUTO","수동 급수","정지","임계값"])):
    y=322+i*112
    pin(y,a,b);line([(325,y),(690,y)],ORANGE)
    dot(690,y);dot(842,y);line([(690,y),(824,y-46)],GND,5)
    line([(842,y),(1360,y)],GND,5);dot(1360,y)
    txt(865,y-48,f"BTN{i+1} · {role}",26,INK,True)
line([(1360,294),(1360,710),(325,710)],GND,6);dot(325,710,"white")
txt(110,694,"GND",27,"white",True);txt(1380,340,"GND",25,GND,True)
foot("택트 버튼 4핀 중 서로 연결되지 않은 접점 쌍을 사용. 외부 풀업 저항은 필요 없습니다.")
save("02_button4.png")

# Sensors explicit terminal mappings, separate rails, pullup
start("03","토양수분 센서 + DHT22","두 모듈 모두 3.3V 공급 · AO는 ADC1 입력 사용",940)
board(65,190,370,790)
box(960,210,1480,496,"토양수분 모듈","AO / DO / VCC / GND")
box(960,535,1480,790,"DHT22","VCC / DATA / GND")
for y,label,a,b,color in [(340,"AO",34,4,BLUE),(414,"DO",35,5,ORANGE),(660,"DATA",19,6,GREEN)]:
    txt(105,y-17,f"{a}  |  {b}",28,"white",True);dot(350,y,"white")
    line([(350,y),(960,y)],color);txt(780,y-43,label,27,color,True);dot(960,y,color)
for y,l,co in [(275,"3V3",RED),(480,"GND",GND),(570,"3V3",RED),(760,"GND",GND)]:
    txt(102,y-15,l,26,"white",True);dot(350,y,"white");line([(350,y),(960,y)],co);dot(960,y,co);txt(795,y-44,l,25,co,True)
line([(648,570),(648,598)],RED);d.rounded_rectangle((631,598,665,634),radius=4,fill="#f9dfaa",outline="#986227",width=3)
line([(648,634),(648,660)],GREEN);dot(648,570,RED);dot(648,660,GREEN)
txt(666,601,"10kΩ",21,INK,True);txt(674,631,"풀업",18,MUTED)
foot("DHT22 모듈에 풀업이 내장되어 있으면 10kΩ 생략. 실제 모듈 실크의 핀명을 기준으로 연결.")
save("03_sensors.png")

# I2C level shifter, separate LV and HV rows
start("04","LCD1602 I2C + 레벨 시프터","5V LCD 백팩을 사용하는 경우 · 3.3V GPIO에 5V 신호 직접 연결 금지",900)
board(65,190,345,710)
box(625,190,930,710,"양방향 I2C","LV 3.3V | HV 5V",fill="#e9f5ec")
box(1215,190,1490,710,"LCD1602","I2C 백팩",fill="#ecf7ee")
for y,a,b,l,co in [(340,21,9,"SDA",BLUE),(430,22,10,"SCL",ORANGE)]:
    pin(y,a,b);line([(325,y),(625,y)],co);line([(930,y),(1215,y)],co)
    txt(480,y-42,l,26,co,True,"mt");txt(1075,y-42,l,26,co,True,"mt")
    txt(657,y-17,"LV",23,GREEN,True);txt(870,y-17,"HV",23,RED,True)
for y,l,co in [(530,"3V3",RED),(650,"GND",GND)]:
    txt(100,y-17,l,27,"white",True);dot(325,y,"white");line([(325,y),(625,y)],co);txt(435,y-40,l,25,co,True)
line([(930,530),(1215,530)],RED);txt(1032,488,"5V 전원",25,RED,True)
line([(1065,530),(1065,590)],RED);dot(1065,530,RED)
txt(1065,595,"정격 5V 공급",22,RED,True,"mt")
line([(930,650),(1215,650)],GND);txt(1000,608,"공통 GND",25,GND,True)
txt(777,530,"LV 3.3V  |  HV 5V",23,INK,True,"mm")
line([(625,650),(930,650)],GND)
foot("SDA/SCL을 각각 같은 채널에 연결. 레벨 시프터 LV·HV 전원과 양쪽 GND를 반드시 연결.")
save("04_lcd_level.png")

# Relay: logic and contact domain separate, diode parallel
start("05","릴레이 + DC 워터펌프 (별도 전원)","릴레이 접점 회로와 ESP32 신호 회로를 구분 · 정격 확인 후 연결",1030)
board(65,190,345,560)
box(540,190,900,560,"릴레이 모듈","3.3V 입력 호환")
pin(340,23,7);line([(325,340),(540,340)],BLUE);txt(430,300,"IN",25,BLUE,True)
txt(83,480,"GND",27,"white",True);line([(325,498),(540,498)],GND);txt(420,457,"GND",25,GND,True)
line([(720,560),(720,635)],RED);txt(745,583,"VCC: 모듈 정격 전원",24,RED,True)
txt(1000,220,"접점측 (절연)",30,INK,True)
box(1000,270,1480,392,"별도 DC 전원","펌프 정격 전압·전류")
txt(1040,403,"+ (+극)",24,RED,True);txt(1342,403,"− (−극)",24,GND,True)
line([(1090,392),(1090,465),(945,465),(945,680),(848,680)],RED)
dot(848,680,RED);txt(764,638,"COM",24,RED,True)
dot(660,680,RED);line([(848,680),(690,635)],GND,5)
txt(625,635,"NO",24,RED,True);line([(660,680),(660,780),(995,780)],RED)
box(995,725,1270,835,"DC 펌프","＋ 왼쪽 / − 오른쪽",fill="#edf7ee")
line([(1270,780),(1390,780),(1390,392)],GND)
dot(995,780,RED);dot(1270,780,GND)
line([(950,780),(950,880),(1070,880)],RED);dot(950,780,RED)
line([(1310,780),(1310,880),(1140,880)],GND);dot(1310,780,GND)
d.polygon([(1140,860),(1140,900),(1090,880)],fill="#73899a",outline=INK)
line([(1090,857),(1090,903)],GND,5);line([(1090,880),(1070,880)],RED)
txt(1000,900,"다이오드: 띠(캐소드)는 + 쪽",22,INK,True)
foot("릴레이 접점 COM·NO 사용. 펌프 전원은 UNO/ESP32 5V 핀에 연결하지 않습니다.")
save("05_relay_pump.png")

# Buzzer connection: qualified component only
start("06","수동 부저 연결","GPIO 27 (V3/V4) 또는 GPIO 8 (S3) · 정격 확인 후 결선",800)
board(65,190,345,650)
box(610,225,960,600,"수동부저 구동부","3.3V 입력 호환 확인",fill="#f0edfa")
box(1170,225,1490,600,"수동 부저","부품별 정격·극성 확인",fill="#f0edfa")
pin(370,27,8);line([(325,370),(610,370)],BLUE);txt(455,325,"IN",25,BLUE,True)
txt(100,525,"GND",27,"white",True);line([(325,543),(610,543)],GND);txt(450,500,"GND",25,GND,True)
line([(960,370),(1170,370)],BLUE);txt(1060,325,"OUT",25,BLUE,True,"mt")
line([(960,543),(1170,543)],GND);txt(1060,500,"반환선",25,GND,True,"mt")
line([(785,600),(785,660)],RED);txt(800,625,"VCC: 구동부 정격",24,RED,True)
foot("직접 GPIO 구동은 3.3V 저전류 피에조 사양을 확인한 경우에만. 불명확하면 구동부 사용.")
save("06_buzzer.png")

# Lecture example: one LED only, not the workbook's four-LED assignment.
start("A","기초 예제 · LED 1개 연결","LED 1개 + 330Ω 저항 1개 · 두 보드 중 하나만 연결",650)
board(65,190,345,500)
pin(320,14,11); line([(325,320),(470,320)])
d.rounded_rectangle((470,294,680,346),radius=9,fill="#f9dfaa",outline="#986227",width=3)
txt(575,320,"330Ω",30,INK,True,"mm")
line([(680,320),(840,320)]);d.polygon([(840,280),(840,360),(915,320)],fill="#37a961",outline=INK)
line([(915,275),(915,365)],GND,6);line([(915,320),(1325,320),(1325,460),(325,460)],GND)
dot(325,460,"white");txt(105,443,"GND",28,"white",True)
txt(740,247,"긴 다리 A (+)",26,BLUE,True);txt(970,247,"짧은 다리 K (−)",26,GND,True)
txt(1040,405,"GND 공통",27,GND,True)
foot("USB 전원 분리 상태에서 연결. LED 다리를 서로 다른 브레드보드 연결 열에 꽂으세요.")
save("00_basic_led.png")

# Lecture mini controller: 3 LEDs and 3 buttons, no smart-farm role labels.
start("B","미니 제어기 · LED 3개 + 버튼 3개","LED는 각각 330Ω · 버튼은 INPUT_PULLUP · 부저는 별도 그림 참조",1120)
board(65,190,345,946)
for i,(a,b) in enumerate(zip([14,13,4],[11,12,13])):
    y=320+i*104
    pin(y,a,b);line([(325,y),(470,y)])
    d.rounded_rectangle((470,y-19,650,y+19),radius=7,fill="#f9dfaa",outline="#986227",width=3)
    txt(560,y,"330Ω",25,INK,True,"mm");line([(650,y),(760,y)])
    d.polygon([(760,y-25),(760,y+25),(810,y)],fill="#37a961",outline=INK);line([(810,y-28),(810,y+28)],GND,5)
    line([(810,y),(1360,y)],GND);dot(1360,y);txt(850,y-45,f"LED{i+1} · A+ → K−",28,INK,True)
for i,(a,b) in enumerate(zip([32,33,25],[15,16,17])):
    y=650+i*104
    pin(y,a,b);line([(325,y),(680,y)],ORANGE);dot(680,y);dot(850,y);line([(680,y),(830,y-42)],GND,5)
    line([(850,y),(1360,y)],GND);dot(1360,y);txt(880,y-45,f"BTN{i+1} · LED{i+1} 반전",28,INK,True)
line([(1360,290),(1360,930),(325,930)],GND);dot(325,930,"white");txt(105,913,"GND",28,"white",True);txt(1380,340,"GND",25,GND,True)
foot("부저는 GPIO27(V3/V4) 또는 GPIO8(S3). USB 분리 후 결선하고 부품 정격을 확인하세요.")
save("00_mini_led_button.png")
