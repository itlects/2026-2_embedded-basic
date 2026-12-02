from pathlib import Path
import os
from PIL import Image, ImageDraw, ImageFont

P=Path(__file__).resolve().parent
src=P.parent.parent/'upload'/'image(2).webp'
if not src.exists(): src=P/'pump_kit_original.webp'
photo=Image.open(src).convert('RGB')
W,H=2400,1600
im=Image.new('RGB',(W,H),'#f0f4f6'); d=ImageDraw.Draw(im)
FC='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'; FB='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
INK='#173445'; GRAY='#506774'; RED='#c52c36'; BLACK='#263238'; BLUE='#1767b0'; GREEN='#17834c'; ORANGE='#be6a13'; VIOLET='#7951a4'; TEAL='#168b99'
def t(x,y,s,n=25,c=INK,b=False,a=None): d.text((x,y),s,font=ImageFont.truetype(FB if b else FC,n,index=1),fill=c,anchor=a)
def box(x,y,X,Y,fill='white',edge='#adc0cb',r=16): d.rounded_rectangle((x,y,X,Y),r,fill=fill,outline=edge,width=3)
def line(pts,c,w=6): d.line(pts,fill=c,width=w,joint='curve')
def wire(pts,c,w=7): line(pts,'#ffffff',w+5);line(pts,c,w)
def dot(x,y,c=BLACK,r=6): d.ellipse((x-r,y-r,x+r,y+r),fill=c)
def crop(bounds,x,y,w,h):
    a=photo.crop(bounds);a.thumbnail((w,h),Image.Resampling.LANCZOS);im.paste(a,(x+(w-a.width)//2,y+(h-a.height)//2))
def flag(x,y,s,c,side='right'):
    # Matching net labels are used where a long jumper would obscure other components.
    if side=='right':
        line([(x,y),(x+25,y)],c,5);dot(x,y,c);box(x+25,y-15,x+122,y+15,'white',c,6);t(x+73,y,s,17,c,True,'mm')
    else:
        line([(x,y),(x-25,y)],c,5);dot(x,y,c);box(x-122,y-15,x-25,y+15,'white',c,6);t(x-73,y,s,17,c,True,'mm')

t(45,27,'14주차 스마트팜 · 전체 실물 조립 연결도',48,INK,True)
t(49,93,'ESP32 DevKitC V4 기준 | 실제 키트 펌프·릴레이·토양센서 사진 + 브레드보드의 LED·버튼 배치',28,GRAY)
t(49,133,'같은 이름의 단자표는 점퍼선으로 연결 · 3V3: ESP32 · 5V: 별도 정격 제어 전원(공통 GND) · 전원 OFF 배선',23,GRAY)

# ESP32 physical outline with official 19-pin header order. Unused pins are muted.
box(230,244,487,856,'#26363b','#15282d',12)
t(358,218,'ESP32 DevKitC V4',27,INK,True,'mm')
box(270,269,445,452,'#7b8184','#9a9e9f',5)
line([(284,297),(284,281),(310,281),(310,313),(337,313),(337,281),(364,281),(364,313),(391,313),(391,281),(427,281)],'#c6a95f',8)
t(358,365,'ESP32',38,'#f5f5f5',True,'mm');t(358,411,'WROOM',23,'#e3e5e7',False,'mm')
box(313,812,405,882,'#b6bcc2','#7f8a90',4);t(359,846,'USB',19,INK,True,'mm')
left=['3V3','EN','VP','VN','34','35','32','33','25','26','27','14','12','GND','13','D2','D3','CMD','5V']
right=['GND','23','22','TX','RX','21','GND','19','18','5','17','16','4','0','2','15','D1','D0','CLK']
pins={}
for k,ls,x in [('L',left,244),('R',right,473)]:
    for i,s in enumerate(ls):
        y=283+i*29;dot(x,y,'#f0c85a',6);active=s in ['3V3','34','35','32','33','25','26','27','14','13','GND','23','22','21','19','18','4'];t(x+(13 if k=='L' else -13),y,s,16,'white' if active else '#a0aaac',active,'lm' if k=='L' else 'rm')
        pins[(k,s,i)]=(x,y)
def pin(k,s): return next(v for (kk,ss,i),v in pins.items() if kk==k and ss==s)

# Top peripherals with physical forms and explicit named nets
box(620,176,1085,386);t(852,186,'토양 수분 모듈 + 탐침',24,INK,True,'mt')
crop((362,115,469,338),640,218,120,147);crop((250,363,466,448),772,216,277,98)
t(905,309,'탐침 2핀 ↔ 모듈 2핀',17,GRAY,True,'mt')
for x,s,c in [(780,'3V3',RED),(862,'GND',BLACK),(943,'AO34',BLUE),(1028,'DO35',TEAL)]:
    dot(x,335,c);t(x,352,s,19,c,True,'mt')
box(1110,176,1405,386);t(1257,186,'DHT22 (3.3V)',24,INK,True,'mt')
box(1195,224,1320,316,'#f7f7f1','#969b99',12)
for y in (240,258,276,294):
    for x in (1210,1236,1262,1288): box(x,y,x+12,y+9,'#d3d9d8','#d3d9d8',3)
for x,s,c in [(1148,'3V3',RED),(1257,'DATA19',GREEN),(1365,'GND',BLACK)]:
    dot(x,335,c);t(x,352,s,18,c,True,'mt')
t(1257,320,'DATA ↔ 3V3: 10kΩ 필요 시',16,GRAY,False,'mt')
box(1430,176,1735,386);t(1582,186,'I2C 레벨 시프터',24,INK,True,'mt')
box(1470,235,1695,306,'#3a8555','#2a6741',4)
for x in [1484,1516,1548,1580,1612,1644,1676]:dot(x,250,'#e7c676',5);dot(x,292,'#e7c676',5)
t(1582,268,'LV 3V3 | HV 5V',19,'white',True,'mm')
t(1582,320,'LV: SDA21 / SCL22',19,BLUE,True,'mt');t(1582,349,'HV: LCD SDA / SCL · GND',18,VIOLET,True,'mt')
box(1760,176,2350,386);t(2055,186,'LCD1602 I2C (5V)',24,INK,True,'mt')
box(1800,222,2310,337,'#197447','#155235',5);box(1830,238,2280,321,'#9bc021','#415b14',6);t(2055,279,'M: 35%  T: 24.5C',28,'#2f4d12',True,'mm')
t(2055,350,'VCC 5V  ·  GND  ·  SDA  ·  SCL',20,INK,True,'mt')
wire([(1735,266),(1760,266)],VIOLET,6);wire([(1735,292),(1760,292)],GREEN,6)

# Named board jumpers for top peripherals. Same label at other endpoint.
if not os.environ.get('FULL_PIN_DRAWING'):
    for k,s,lab,c,side in [('L','3V3','3V3',RED,'left'),('L','34','AO34',BLUE,'left'),('L','35','DO35',TEAL,'left'),('R','19','DATA19',GREEN,'right'),('R','21','SDA21',BLUE,'right'),('R','22','SCL22',VIOLET,'right'),('R','GND','GND',BLACK,'right'),('R','23','RELAY23',VIOLET,'right'),('L','27','BUZZ27',ORANGE,'left')]:
        x,y=pin(k,s);flag(x,y,lab,c,side)

# Breadboard, 48 columns, 5-hole strips each side of center trench.
bx,by=650,420; pitch=34; cols=48; x0=706
box(620,407,2350,822,'#fdfbf5','#c5bcaa',14)
t(645,404,'브레드보드 · LED 4개 + 버튼 4개',19,INK,True,'lb')
ys=[480,510,540,570,600,645,675,705,735,765]
def hole(c,r):return(x0+(c-1)*pitch,ys[r])
for i,y in enumerate(ys):
    t(653,y,'abcdefghij'[i],17,GRAY,True,'mm')
    for c in range(1,cols+1):
        x,_=hole(c,i);d.rounded_rectangle((x-4,y-4,x+4,y+4),2,fill='#555c60')
for c in range(1,cols+1):
    x,_=hole(c,0);t(x,458,str(c),13,GRAY,False,'mm');dot(x,441,'#343a3c',3);dot(x,797,'#343a3c',3)
line([(680,429),(2325,429)],BLACK,3);line([(680,808),(2325,808)],BLACK,3)
t(651,439,'−',23,BLACK,True,'mm');t(651,798,'−',23,BLACK,True,'mm')
d.rectangle((674,617,2327,632),fill='#dfd7c8');t(2335,625,'홈',16,GRAY,True,'rm')
wire([(2320,441),(2340,441),(2340,797),(2320,797)],BLACK,5)
if not os.environ.get('FULL_PIN_DRAWING'): flag(706,797,'GND',BLACK,'left')

# LED pair lies in upper half; resistor spans trench and connects lower signal strip.
signals=[]
for i,(cc,name,lcol,gpio,side,wcol) in enumerate(zip([2,8,14,20],['Wi-Fi','건조','펌프','AUTO'],['#e04848','#e0af23','#31a05d','#3e78cc'],[14,13,4,18],['L','L','R','R'],[ORANGE,'#bd8b12','#925e3e','#757d83'])):
    x,y=hole(cc,1);k,_=hole(cc+2,1)
    line([(x,y),(x,y-25),(x+34,y-25)],'#92999a',5);line([(k,y),(k,y-25),(x+34,y-25)],'#92999a',5)
    d.rounded_rectangle((x+11,y-70,x+57,y-25),22,fill=lcol,outline='#33434c',width=3);d.rectangle((x+7,y-34,x+61,y-26),fill=lcol)
    t(x+34,550,'LED'+str(i+1)+' '+name,18,INK,True,'mm');t(x-8,y+5,'+',17,RED,True);t(k+6,y+5,'−',17,BLACK,True)
    wire([hole(cc+2,0),(k,441)],BLACK,5);dot(k,441,BLACK,4)
    rx,ry=hole(cc,4);_,ry2=hole(cc,5);line([(rx,ry),(rx,ry2)],'#a19b8f',5)
    box(rx-14,ry-7,rx+14,ry2+7,'#ebcf8a','#9b7748',5)
    for off,co in [(4,'#a85b27'),(12,'#a85b27'),(24,'#a15f32'),(38,'#d7b855')]:d.rectangle((rx-13,ry+off,rx+13,ry+off+4),fill=co)
    t(rx+22,623,'330Ω',17,INK,True,'lm')
    signals.append((gpio,side,hole(cc,9),wcol))

# Four switches: choose opposite contact groups across the center gap.
for i,(cc,n,col,gpio,wcol) in enumerate(zip([26,32,38,44],['AUTO','급수','정지','임계값'],['#2a9955','#e3b025','#d74848','#3f7bc6'],[32,33,25,26],[GREEN,TEAL,VIOLET,BLUE])):
    x,_=hole(cc,4);x2,_=hole(cc+2,4)
    for xx in (x,x2):line([(xx,600),(xx,645)],'#999996',5)
    box(x-12,585,x2+12,660,'#d3d5d5','#676d72',7);d.ellipse((x+9,597,x2-9,648),fill=col,outline='#333b3e',width=3)
    t((x+x2)//2,566,'BTN'+str(i+1)+' '+n,19,INK,True,'mm')
    wire([hole(cc,0),(x,441)],BLACK,5);dot(x,441,BLACK,4)
    signals.append((gpio,'L',hole(cc,9),wcol))

# Individual GPIO jumper paths go under the breadboard, avoid crossing within terminal strips.
for i,(gpio,side,(tx,ty),col) in enumerate(signals):
    sx,sy=pin(side,str(gpio));lane=865+i*23
    escape=190-i*15 if side=='L' else 505+i*13
    wire([(sx,sy),(escape,sy),(escape,lane),(tx,lane),(tx,ty)],col,5)
    dot(sx,sy,col,5);dot(tx,ty,col,5);t(tx+7,lane-17,str(gpio),16,col,True)
t(70,1056,'각 GPIO 와 색상은 배선 확인용 · 점퍼선의 실제 색은 달라도 됨',20,GRAY)

# Pump section, photo components + named connector blocks with explicit separated supply.
box(45,1090,2350,1550,'white','#a8bdc9',20)
t(67,1104,'실제 워터펌프 전원 회로 · 별도 배터리 홀더 사용',32,INK,True)
box(70,1170,465,1384);crop((687,10,1080,346),90,1182,350,148);t(267,1337,'배터리 홀더 / 호스',23,INK,True,'mt');t(267,1366,'펌프 정격 확인',18,RED,True,'mt')
box(620,1170,1110,1384);crop((697,346,932,474),690,1184,266,118);t(860,1311,'릴레이 모듈 · 3.3V 입력 호환',22,INK,True,'mt')
for x,s,c in [(685,'COM',RED),(830,'NO',RED),(980,'NC',GRAY)]:box(x-52,1343,x+52,1376,'#f8f9f9',c,6);t(x,1359,s,20,c,True,'mm')
box(1260,1170,1700,1384);crop((469,136,686,434),1330,1181,290,142);t(1480,1335,'DC 수중 워터펌프',24,INK,True,'mt');t(1480,1364,'토출구 → 호스',20,BLUE,True,'mt')
box(1840,1170,2320,1384,'#f8fbfc');t(2080,1180,'제어 신호 / 전원',24,INK,True,'mt')
for y,s,c in [(1220,'RELAY23 → IN',VIOLET),(1255,'GND → 릴레이 GND',BLACK),(1290,'정격 전원 → VCC',RED),(1328,'BUZZ27 → 부저 구동부',ORANGE)]:t(1870,y,s,20,c,True)
d.ellipse((2190,1240,2290,1340),fill='#20292d',outline='#0f1518',width=5);d.ellipse((2206,1256,2274,1324),outline='#79878d',width=3);dot(2240,1290,'#a6adae',7)
t(2240,1344,'수동 부저',17,INK,True,'mt')
t(1870,1354,'제어 전원 GND 공통',18,GRAY)
for x,s,c in [(140,'−',BLACK),(390,'+',RED),(1325,'+',RED),(1635,'−',BLACK)]:dot(x,1396,c);t(x+15,1394,s,20,c,True)
wire([(390,1396),(390,1430),(685,1430),(685,1376)],RED);wire([(830,1376),(830,1450),(1325,1450),(1325,1396)],RED)
wire([(140,1396),(140,1502),(1635,1502),(1635,1396)],BLACK)
# Diode reverse bias across pump leads.
wire([(1325,1415),(1430,1415)],RED,5);wire([(1635,1415),(1530,1415)],BLACK,5);dot(1325,1415,RED);dot(1635,1415,BLACK)
d.polygon([(1530,1399),(1530,1431),(1460,1415)],fill='#697c88',outline=BLACK);line([(1460,1397),(1460,1433)],BLACK,5);line([(1430,1415),(1460,1415)],RED,5)
t(1480,1472,'보호 다이오드: 띠는 +',19,INK,True,'mt');t(1780,1413,'NC 미연결 · 펌프 전원 별도',21,RED,True);t(1780,1450,'릴레이 실제 핀 순서 확인',20,GRAY)
t(1780,1483,'USB / UNO 5V로 펌프 구동 금지',19,RED,True)
t(53,1560,'※ 5V LCD는 레벨 시프터 사용. 표시된 단자표와 실제 모듈 인쇄를 대조하고, 전원 투입 전 교수자 점검을 받으세요.',22,GRAY)
if not os.environ.get('FULL_PIN_DRAWING'): im.quantize(colors=256).save(P/'detail'/'08_smartfarm_full_breadboard.png',optimize=True)
