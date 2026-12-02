from pathlib import Path
import os, runpy
from PIL import Image, ImageDraw, ImageFont

P=Path(__file__).resolve().parent
os.environ['FULL_PIN_DRAWING']='1'
base=runpy.run_path(str(P/'build_full_breadboard.py'))
original=base['im']; photo=base['photo']
W,H=2520,1980; shift=310
im=Image.new('RGB',(W,H),'#f0f4f6');d=ImageDraw.Draw(im)
FC=base['FC']; FB=base['FB']; INK=base['INK']; GRAY=base['GRAY']; RED=base['RED']; BLACK=base['BLACK']; BLUE=base['BLUE']; GREEN=base['GREEN']; ORANGE=base['ORANGE']; VIOLET=base['VIOLET']; TEAL=base['TEAL']
def t(x,y,s,n=25,c=INK,b=False,a=None):d.text((x,y),s,font=ImageFont.truetype(FB if b else FC,n,index=1),fill=c,anchor=a)
def box(x,y,X,Y,fill='white',edge='#adc0cb',r=12):d.rounded_rectangle((x,y,X,Y),r,fill=fill,outline=edge,width=3)
def line(p,c,w=6):d.line(p,fill=c,width=w,joint='curve')
def wire(p,c,w=6):line(p,'white',w+5);line(p,c,w)
def dot(x,y,c,r=6):d.ellipse((x-r,y-r,x+r,y+r),fill=c)
def crop(bounds,x,y,w,h):
    a=photo.crop(bounds);a.thumbnail((w,h),Image.Resampling.LANCZOS);im.paste(a,(x+(w-a.width)//2,y+(h-a.height)//2))
def port(x,y,label,c=INK,offset=0):
    dot(x,y,c,7);t(x+offset,y-13,label,19,c,True,'mb')
def pin(k,s):
    x,y=base['pin'](k,s);return (x,y+shift)

# Reuse the exact physical header and validated breadboard strip placement, without net flags.
im.paste(original.crop((0,400,2400,1090)),(0,400+shift))
im.paste(original.crop((0,200,620,400)),(0,200+shift))
# Re-label the board and breadboard in places clear of the new wiring paths.
d.rectangle((220,515,500,547),fill='#f0f4f6')
d.rectangle((620,704,1150,716),fill='#f0f4f6')
t(650,692,'브레드보드 · LED 4개 + 버튼 4개',23,INK,True)
t(44,25,'14주차 스마트팜 | 전체 핀 직접 연결도',48,INK,True)
t(46,90,'ESP32 DevKitC V4 · USB 전원 사용 · 모든 신호와 전원선을 실제 연결 대상 단자까지 표시',27,GRAY)
t(46,132,'교차선은 연결되지 않음(흰색 간격). 같은 회로에서 분기는 ● 표시. 실제 모듈 단자 배열은 실크스크린 확인.',23,GRAY)

# Upper cards: physical appearance and labeled connector dots at the edge.
box(40,175,548,367);t(294,188,'별도 5V 제어 전원',26,INK,True,'mt');t(294,232,'정격 5V LCD / 릴레이·구동부',20,GRAY,False,'mt');t(294,265,'ESP32에는 USB만 연결',20,RED,True,'mt')
port(395,367,'5V',RED);port(475,367,'GND',BLACK)
box(620,175,1065,367);t(842,188,'토양수분 모듈 (3.3V)',25,INK,True,'mt')
crop((362,115,469,338),634,223,110,110);crop((250,363,466,448),800,218,245,103)
wire([(746,258),(765,258),(765,244),(800,244)],GRAY,4);wire([(746,279),(780,279),(780,263),(800,263)],BLACK,4);t(772,319,'탐침 2핀',17,GRAY,True,'mm')
for x,label,c in [(675,'VCC',RED),(773,'GND',BLACK),(872,'AO',BLUE),(970,'DO',TEAL)]:port(x,367,label,c)
box(1090,175,1380,367);t(1235,188,'DHT22 (3.3V)',25,INK,True,'mt');box(1185,226,1285,308,'#f4f5f2','#8b9698',9)
for y in range(239,298,16):
    for x in range(1198,1270,16): box(x,y,x+9,y+7,'#cdd5d3','#cdd5d3',2)
for x,label,c in [(1127,'VCC',RED),(1200,'DATA',GREEN),(1272,'NC',GRAY),(1343,'GND',BLACK)]:port(x,367,label,c)
box(1405,175,1770,367);t(1587,188,'양방향 레벨 시프터',24,INK,True,'mt');box(1450,226,1720,303,'#3a8555','#2a6741',6);t(1585,263,'LV 3.3V  →  HV 5V',22,'white',True,'mm')
for x,label,c in [(1435,'LV',RED),(1496,'LV1',BLUE),(1562,'LV2',VIOLET),(1629,'GND',BLACK),(1710,'HV',RED)]:port(x,367,label,c)
# Two distinct HV output connector dots on the right, matched to LCD SDA/SCL.
dot(1770,254,BLUE);dot(1770,292,VIOLET);t(1758,254,'HV1',17,BLUE,True,'rm');t(1758,292,'HV2',17,VIOLET,True,'rm')
box(1900,175,2478,367);t(2189,188,'LCD1602 I2C (5V)',24,INK,True,'mt');box(1945,224,2440,310,'#1b7549','#0e5431',7);box(1980,240,2405,294,'#a8c739','#446617',4);t(2193,267,'M:35%  T:24.5C',26,'#345616',True,'mm')
dot(1900,254,BLUE);dot(1900,292,VIOLET);t(1912,254,'SDA',17,BLUE,True,'lm');t(1912,292,'SCL',17,VIOLET,True,'lm');port(2110,367,'VCC',RED);port(2300,367,'GND',BLACK)
wire([(1770,254),(1900,254)],BLUE);wire([(1770,292),(1900,292)],VIOLET)

# Sensor signal jumpers: uninterrupted from real header pins to labeled module terminals.
def route(k,s,escape,lane,target,col):
    x,y=pin(k,s);tx,ty=target;wire([(x,y),(escape,y),(escape,lane),(tx,lane),(tx,ty)],col);dot(x,y,col);dot(tx,ty,col)
route('L','34',46,395,(872,367),BLUE)
route('L','35',25,415,(970,367),TEAL)
route('R','19',522,435,(1200,367),GREEN)
route('R','21',548,455,(1496,367),BLUE)
route('R','22',574,475,(1562,367),VIOLET)

# Create visible power distribution trunks. Each branch terminates on a named connector.
vx,vy=pin('L','3V3');wire([(vx,vy),(208,vy),(208,495),(1435,495)],RED)
for x in (675,1127,1435):wire([(x,495),(x,367)],RED);dot(x,495,RED);dot(x,367,RED)
dot(vx,vy,RED);t(615,484,'3.3V',19,RED,True,'mb')
# 5V external goes only to HV / LCD and rated drivers, never the ESP32 power header.
wire([(395,367),(395,521),(2490,521),(2490,1430)],RED)
for x in (1710,2110):wire([(x,521),(x,367)],RED);dot(x,521,RED);dot(x,367,RED)
t(1750,510,'5V (별도)',19,RED,True,'mb')
# Common logic ground, including external supply, sensor, display, shifter and breadboard GND rails.
gx,gy=pin('R','GND');wire([(gx,gy),(600,gy),(600,550),(2445,550),(2445,1458)],BLACK);dot(gx,gy,BLACK)
wire([(475,367),(475,550),(600,550)],BLACK);dot(600,550,BLACK)
for x in (773,1343,1629,2300):wire([(x,550),(x,367)],BLACK);dot(x,550,BLACK);dot(x,367,BLACK)
t(1800,539,'공통 GND',19,BLACK,True,'mb')
# GND rail pin: use a second board GND, physically connected to upper and lower rails.
gx2,gy2=(473,283+6*29+shift);wire([(gx2,gy2),(589,gy2),(589,797+shift),(706,797+shift)],BLACK);dot(gx2,gy2,BLACK);dot(706,797+shift,BLACK)

# DHT data pull-up visible as a separate branch. Branch endpoints lie on data and 3.3V lines.
wire([(1127,383),(1155,383)],RED,4);box(1155,373,1178,393,'#e9d29c','#9f7846',4);wire([(1178,383),(1200,383)],GREEN,4);dot(1127,383,RED,4);dot(1200,383,GREEN,4);t(1159,370,'10kΩ*',14,INK,True,'mb')

# Lower integrated hardware: explicit relay control connector, logically arranged terminal block, and real pump.
box(42,1400,2475,1930);t(76,1470,'워터펌프 + 수동부저',20,INK,True)
box(76,1500,468,1735);crop((687,10,1080,346),100,1514,344,152);t(272,1675,'펌프 배터리 홀더 / 호스',22,INK,True,'mt');t(272,1706,'펌프 정격 확인',19,RED,True,'mt')
box(620,1500,1090,1735);crop((697,346,932,474),668,1510,340,126);t(855,1640,'3.3V 입력 호환 릴레이',23,INK,True,'mt')
for x,lab,c in [(682,'COM',RED),(815,'NO',RED),(950,'NC',GRAY)]:port(x,1735,lab,c)
# Control terminals on top, separate from contacts.
for x,lab,c in [(690,'IN',VIOLET),(850,'GND',BLACK),(1010,'VCC',RED)]:dot(x,1500,c);t(x,1510,lab,18,c,True,'mt')
box(1205,1500,1670,1735);crop((469,136,686,434),1300,1506,290,157);t(1437,1672,'DC 수중 워터펌프',24,INK,True,'mt');t(1437,1705,'토출구에 호스 연결',19,BLUE,True,'mt')
box(1800,1500,2050,1735);t(1925,1515,'부저 구동부',23,INK,True,'mt');t(1925,1560,'3.3V 입력 호환',18,GRAY,False,'mt');t(1925,1600,'전원 정격 확인',18,GRAY,False,'mt')
for x,lab,c in [(1835,'IN',ORANGE),(1925,'GND',BLACK),(2015,'VCC',RED)]:dot(x,1500,c);t(x,1489,lab,17,c,True,'mb')
for y,lab,c in [(1644,'OUT+',ORANGE),(1695,'OUT−',BLACK)]:dot(2050,y,c);t(2038,y,lab,17,c,True,'rm')
box(2170,1500,2440,1735);t(2305,1514,'수동 부저',23,INK,True,'mt');d.ellipse((2240,1551,2370,1681),fill='#20292d',outline='#0f1518',width=5);d.ellipse((2260,1571,2350,1661),outline='#87949a',width=3);dot(2305,1616,'#a6adae',8)
dot(2170,1644,ORANGE);dot(2170,1695,BLACK);t(2183,1644,'+',18,ORANGE,True,'lm');t(2183,1695,'−',18,BLACK,True,'lm');wire([(2050,1644),(2170,1644)],ORANGE);wire([(2050,1695),(2170,1695)],BLACK)

# Control signal lines from actual board pins to actual relay / driver terminals.
rx,ry=pin('R','23');wire([(rx,ry),(505,ry),(505,1425),(690,1425),(690,1500)],VIOLET);dot(rx,ry,VIOLET);dot(690,1500,VIOLET)
bx,by=pin('L','27');wire([(bx,by),(65,by),(65,1440),(1835,1440),(1835,1500)],ORANGE);dot(bx,by,ORANGE);dot(1835,1500,ORANGE)
wire([(2490,1430),(1010,1430),(1010,1500)],RED);wire([(2015,1430),(2015,1500)],RED);dot(2015,1430,RED);dot(1010,1500,RED);dot(2015,1500,RED)
wire([(2445,1399),(2445,1458),(850,1458),(850,1500)],BLACK);wire([(1925,1458),(1925,1500)],BLACK);dot(1925,1458,BLACK);dot(850,1500,BLACK);dot(1925,1500,BLACK)

# Pump isolated contact side, no connection to logic ground.
for x,lab,c in [(150,'−',BLACK),(390,'+',RED),(1290,'+',RED),(1600,'−',BLACK)]:dot(x,1735,c);t(x+12,1748,lab,22,c,True)
wire([(390,1735),(390,1780),(682,1780),(682,1735)],RED);wire([(815,1735),(815,1810),(1290,1810),(1290,1735)],RED);wire([(150,1735),(150,1880),(1600,1880),(1600,1735)],BLACK)
wire([(1290,1760),(1410,1760)],RED,5);wire([(1600,1760),(1500,1760)],BLACK,5);dot(1290,1760,RED);dot(1600,1760,BLACK);d.polygon([(1500,1745),(1500,1775),(1430,1760)],fill='#687f8c',outline=BLACK);line([(1430,1742),(1430,1778)],BLACK,5);line([(1410,1760),(1430,1760)],RED,5)
t(1445,1830,'보호 다이오드 띠 = 펌프 +',20,INK,True,'mt');t(1790,1780,'NC 미연결 · 펌프 전원은 별도',23,RED,True);t(1790,1825,'릴레이·부저 전원은 모듈 정격 확인',20,GRAY);t(1790,1860,'펌프를 ESP32/UNO 전원 핀에 연결 금지',20,RED,True)
t(53,1943,'* DHT22 모듈에 풀업이 이미 있으면 10kΩ 생략. 표시된 실제 모듈 단자 순서가 다를 수 있으니 전원 인가 전 실물 인쇄 확인.',21,GRAY)
im.quantize(colors=256).save(P/'detail'/'09_smartfarm_pin_to_pin.png',optimize=True)
