from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT=Path(__file__).resolve().parent
SRC=ROOT.parent.parent/'upload'/'image(2).webp'
if not SRC.exists():
    SRC=ROOT/'pump_kit_original.webp'
photo=Image.open(SRC).convert('RGB')
W,H=1800,1280
im=Image.new('RGB',(W,H),'#edf3f7'); d=ImageDraw.Draw(im)
font='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
bold='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
INK='#173445'; BLUE='#1265aa'; RED='#c62c35'; BLACK='#202930'; GRAY='#526875'; ORANGE='#a95b11'
def txt(x,y,s,size=27,col=INK,b=False,anchor=None):
    d.text((x,y),s,font=ImageFont.truetype(bold if b else font,size,index=1),fill=col,anchor=anchor)
def box(x,y,x2,y2,fill='white',outline='#b3c8d4'):
    d.rounded_rectangle((x,y,x2,y2),radius=18,fill=fill,outline=outline,width=3)
def wire(points,col=BLUE,width=7):
    d.line(points,fill=col,width=width,joint='curve')
def dot(x,y,col):
    d.ellipse((x-7,y-7,x+7,y+7),fill=col)
def crop(bounds,x,y,w,h):
    a=photo.crop(bounds);a.thumbnail((w,h),Image.Resampling.LANCZOS)
    im.paste(a,(x+(w-a.width)//2,y+(h-a.height)//2))

txt(58,35,'워터펌프 실물 부품 연결도',52,INK,True)
txt(60,105,'제공된 사진의 펌프·릴레이·배터리 홀더·호스 사용 | ESP32 제어부와 펌프 전원을 분리',28,GRAY)

# Control-side photo and terminal mapping. The photo does not establish physical pin order.
box(40,165,1760,525)
txt(65,183,'① ESP32 제어부 연결',33,BLUE,True)
box(72,245,427,465,'#173445','#173445')
txt(250,265,'ESP32',30,'white',True,'mt')
txt(97,323,'GPIO23 (V3/V4)',24,'white',True)
txt(97,354,'GPIO7   (S3)',24,'white',True)
txt(97,413,'GND',27,'white',True)
dot(427,352,BLUE);dot(427,430,BLACK)
box(780,239,1280,490)
crop((697,346,932,474),815,255,429,165)
txt(1030,436,'1채널 릴레이 실물',26,INK,True,'mt')
for yy,lab,col in [(352,'IN',BLUE),(430,'GND',BLACK)]:
    wire([(427,yy),(780,yy)],col);dot(780,yy,col);txt(570,yy-39,lab,27,col,True)
box(1350,250,1700,465,'#fff6e9','#e4bb85')
txt(1525,272,'릴레이 정격 전원',27,ORANGE,True,'mt')
txt(1525,316,'VCC : 모듈 정격',25,INK,True,'mt')
txt(1525,353,'GND : ESP32 GND와 공통',20,INK,False,'mt')
txt(1525,402,'3.3V 입력 호환 확인',23,RED,True,'mt')
wire([(1280,333),(1350,333)],RED);dot(1280,333,RED);dot(1350,333,RED);txt(1315,300,'VCC',19,RED,True,'mt')
wire([(1280,392),(1350,392)],BLACK);dot(1280,392,BLACK);dot(1350,392,BLACK);txt(1315,365,'GND',19,BLACK,True,'mt')
txt(65,488,'※ 사진만으로 IN/VCC/GND 및 COM/NO/NC의 실제 순서는 확인되지 않음. 실물 인쇄 또는 데이터시트를 기준으로 결선.',23,GRAY)

# Power circuit, physical parts and named terminal boxes
box(40,545,1760,1215)
txt(65,562,'② 펌프 전원 회로 (별도 DC 전원)',33,RED,True)
box(74,650,485,970)
crop((687,10,1080,346),100,667,360,233)
txt(279,908,'배터리 홀더 + 호스',26,INK,True,'mt')
txt(279,943,'펌프 정격 전압·전류 확인',21,GRAY,False,'mt')
box(630,650,1050,970)
crop((697,346,932,474),660,666,360,177)
txt(840,842,'ON: COM ↔ NO 연결',25,INK,True,'mt')
for x,name,col in [(690,'COM',RED),(840,'NO',RED),(990,'NC',GRAY)]:
    box(x-53,886,x+53,948,'#fff6ef' if name!='NC' else '#f1f3f5',col)
    txt(x,916,name,24,col,True,'mm')
txt(990,970,'미연결',21,GRAY,True,'mt')
box(1240,650,1728,970)
crop((469,136,686,434),1270,659,425,225)
txt(1484,885,'DC 수중 워터펌프',26,INK,True,'mt')
txt(1484,925,'토출구에 호스를 연결',24,BLUE,True,'mt')
# terminals below each photo panel, logical terminal names
for x,lab,col in [(365,'전원 +',RED),(195,'전원 −',BLACK),(1320,'펌프 +',RED),(1630,'펌프 −',BLACK)]:
    dot(x,985,col);txt(x+14,998,lab,22,col,True)
# Wire paths on dedicated rows; avoid crossing label areas.
wire([(365,985),(365,1068),(690,1068),(690,948)],RED);dot(690,948,RED)
wire([(840,948),(840,1102),(1320,1102),(1320,985)],RED);dot(840,948,RED)
wire([(195,985),(195,1161),(1630,1161),(1630,985)],BLACK)
# diode branch: at bottom near pump, connected to plus and minus separately, cathode toward plus.
wire([(1320,1051),(1400,1051)],RED);dot(1320,1051,RED)
wire([(1630,1051),(1540,1051)],BLACK);dot(1630,1051,BLACK)
d.polygon([(1540,1028),(1540,1074),(1460,1051)],fill='#637c8b',outline=BLACK)
wire([(1460,1024),(1460,1078)],BLACK,5);wire([(1400,1051),(1460,1051)],RED)
txt(1475,1120,'보호 다이오드: 띠(캐소드) = 펌프 +',20,INK,True,'mt')
txt(74,1181,'펌프와 릴레이 정격 확인 전 전원 금지 · USB/UNO 5V 핀으로 펌프 구동 금지 · 물통과 전자부품 분리',23,RED,True)
txt(55,1232,'실물 사진은 제공 자료를 부분 확대하여 사용했습니다. 단자 이름으로 배선하며 사진 속 핀 순서를 추정하지 않습니다.',23,GRAY)
im.quantize(colors=256,method=Image.Quantize.MEDIANCUT).save(ROOT/'detail'/'07_pump_photo_wiring.png',optimize=True)
