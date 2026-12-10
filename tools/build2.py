import os, shutil, zipfile, struct, io
src = '/tmp/rm2'
out = '/tmp/rm2/out'
shutil.rmtree(out, ignore_errors=True)
base = f'{out}/DersDefteri'
R = '@Resources'
os.makedirs(f'{base}/{R}/Images'); os.makedirs(f'{base}/{R}/Fonts')
for f in ['defter.png', 'kurdele.png']:
    shutil.copy(f'/tmp/rm/DersDefteri/{R}/Images/{f}', f'{base}/{R}/Images/{f}')
for a, b in [('f1.ttf', 'CormorantGaramond-BoldItalic.ttf'), ('f2.ttf', 'Nunito-Bold.ttf'), ('f3.ttf', 'Nunito-ExtraBold.ttf'), ('f4.ttf', 'Nunito-Black.ttf')]:
    shutil.copy(f'/tmp/fonts/{a}', f'{base}/{R}/Fonts/{b}')
open(f'{base}/{R}/Fonts/LISENS.txt', 'w', encoding='utf-8').write(
    'Nunito (Vernon Adams, Cyreal) ve Cormorant Garamond (Christian Thalmann) fontlari\r\n'
    'SIL Open Font License 1.1 ile dagitilir: https://openfontlicense.org\r\n')
GENERIC = os.environ.get('GENERIC', '1') == '1'
url = '' if GENERIC else os.environ.get('MOODLE_URL', '')
open(f'{base}/{R}/Variables.inc', 'w', encoding='utf-16').write(
    f"[Variables]\r\n; Moodle takvim bağlantın (kimseyle paylaşma)\r\nMoodleURL={url}\r\n; Moodle anahtarın (isteğe bağlı: teslim ettiğin ödevleri gizler, kimseyle paylaşma)\r\nMoodleKey=\r\nBob=1\r\n"
    # ç/ğ/ş gibi harfli Windows kullanıcı adlarında Lua dosya açamaz; kayıtlar burada durur, güncellemede korunur
    "DD_DersDefteri_dersler_txt=\r\nDD_DersDefteri_yapildi_txt=\r\nDD_DersDefteri_moodle_txt=\r\nDD_DersDefteri_tema_txt=\r\nDD_DersDefteri_dil_txt=\r\n")

# ---------- colour themes ----------
PALETTE_KEYS = ['Ink','HeadInk','Pink','Pink2','Berry','Red','Mute','Line','Soft','Paper','Desk','PLine','Margin','Hole'] + [f'Dot{i}' for i in range(1, 9)]
def P(*v): return dict(zip(PALETTE_KEYS, v))
PALETTES = {
 'pembe': P('90,42,62','58,16,39','247,198,217','229,143,177','185,85,127','194,24,91','160,113,134','246,220,231','255,241,246','255,250,252','253,238,244','251,227,236','243,166,195','242,195,213',
            '229,143,177','185,85,127','244,167,195','211,107,152','201,127,163','235,159,191','194,24,91','242,184,207'),
 'mavi':  P('40,58,88','22,38,66','196,220,245','140,182,228','74,120,178','200,62,82','112,132,160','220,232,246','239,246,255','250,252,255','236,243,252','225,236,250','160,196,236','196,216,240',
            '140,182,228','74,120,178','166,200,238','106,152,206','128,170,214','156,192,232','58,96,160','184,212,242'),
 'yesil': P('44,72,52','24,48,32','200,232,208','142,198,158','74,140,96','196,72,72','112,144,120','222,240,226','240,250,242','250,254,251','236,248,239','226,242,230','162,212,176','198,228,206',
            '142,198,158','74,140,96','170,214,182','108,170,128','128,186,146','156,206,170','58,120,80','186,224,196'),
 'sari':  P('84,66,28','60,44,10','250,230,170','236,200,110','176,132,30','200,72,48','150,130,90','246,236,206','255,250,232','255,253,246','253,246,224','248,238,210','238,206,130','240,222,170',
            '236,200,110','176,132,30','242,214,140','210,168,64','224,186,90','240,208,124','150,110,20','246,222,160'),
 'lila':  P('70,48,92','46,26,68','224,208,244','184,156,224','128,92,180','196,40,110','136,118,160','236,228,248','247,242,255','252,250,255','243,238,252','238,230,250','200,176,236','222,208,242',
            '184,156,224','128,92,180','204,184,236','156,124,204','170,140,214','196,170,232','108,72,160','216,200,242'),
}
THEMES = ['pembe', 'mavi', 'yesil', 'sari', 'lila']
THEME_HUE = {'pembe': None, 'mavi': 212, 'yesil': 138, 'sari': 44, 'lila': 268}

# tinted copies of the pink images, one per theme
from PIL import Image
import colorsys
def tint(src, dst, hue):
    im = Image.open(src).convert('RGBA'); px = im.load()
    for yy in range(im.height):
        for xx in range(im.width):
            r, g, b, a = px[xx, yy]
            if a == 0: continue
            h, l, sat = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
            if sat > 0.12:
                rr, gg, bb = colorsys.hls_to_rgb(hue / 360, l, sat)
                px[xx, yy] = (round(rr * 255), round(gg * 255), round(bb * 255), a)
    im.save(dst)
for t, hue in THEME_HUE.items():
    if hue is None: continue
    for f in ['defter', 'kurdele']:
        tint(f'{base}/{R}/Images/{f}.png', f'{base}/{R}/Images/{f}-{t}.png', hue)

def theme_inc(name):
    return '[Variables]\nTheme=' + name + '\nImgSfx=' + ('' if name == 'pembe' else '-' + name) + '\n' + ''.join(f'{k}={PALETTES[name][k]}\n' for k in PALETTE_KEYS)
open(f'{base}/{R}/Tema.inc', 'w', encoding='utf-8', newline='\r\n').write(theme_inc('pembe'))
lua = open(f'{src}/DersDefteri.lua', encoding='utf-8').read()
if GENERIC:
    import re as _re
    lua = _re.sub(r"local names = \{.*?\n\}", "local names = {}", lua, flags=_re.S)
    lua = _re.sub(r"local order = \{[^\n]*\}", "local order = {}", lua)
def lstr(x): return "'" + x + "'"
gen = 'PALETTE_KEYS = {' + ','.join(map(lstr, PALETTE_KEYS)) + '}\nTHEMES = {' + ','.join(map(lstr, THEMES)) + '}\nPALETTES = {\n'
for t in THEMES:
    gen += '  ' + t + ' = {' + ', '.join(f"{k}='{PALETTES[t][k]}'" for k in PALETTE_KEYS) + '},\n'
gen += '}\n'
lua = lua.replace('local function V(name)', gen + '\nlocal function V(name)', 1)
lua = lua.replace('\n', '\r\n')
open(f'{base}/{R}/DersDefteri.lua', 'w', encoding='utf-16').write(lua)

S = []  # ini sections
def sec(name, **kv):
    S.append(f'[{name}]\n' + '\n'.join(f'{k}={v}' for k, v in kv.items()) + '\n')

def pill(name, group, x, y, w, text, action, fill='255,255,255,140', hover='255,255,255,255', color='#HeadInk#'):
    sec(name + 'Bg', Meter='Shape', X=x, Y=y, Shape=f'Rectangle 0,0,{w},28,14 | Fill Color {fill} | StrokeWidth 0',
        MouseOverAction=f'[!SetOption {name}Bg Shape "Rectangle 0,0,{w},28,14 | Fill Color {hover} | StrokeWidth 0"][!UpdateMeter {name}Bg][!Redraw]',
        MouseLeaveAction=f'[!SetOption {name}Bg Shape "Rectangle 0,0,{w},28,14 | Fill Color {fill} | StrokeWidth 0"][!UpdateMeter {name}Bg][!Redraw]',
        LeftMouseUpAction=action, Group=group, Hidden=1)
    sec(name, Meter='String', MeterStyle='StyTxt', X=x + w // 2, Y=y + 5, StringAlign='Center', FontWeight=800, FontSize=9,
        FontColor=color, Text=text, Group=group)

def script(label, x, y, text, group, size=14, color='#Berry#'):
    sec(label, Meter='String', MeterStyle='StyScript', X=x, Y=y, FontSize=size, FontColor=color, Text=text, Group=group)

head = """[Rainmeter]
Update=100
AccurateText=1
DynamicWindowSize=1

[Metadata]
Name=Ders Defteri
Information=Sağ üstte duran minik pembe defter. Tıkla: yaklaşan Moodle teslimleri, derslerin, notların.
Version=2.0

[Variables]
Bob=1
@Include=#@#Variables.inc
@Include2=#@#Tema.inc
TxtDone=yapıldı ✓
TxtSent=teslim edildi ✓
TxtKeyHow=Teslim ettiklerin kendiliğinden kalksın: Moodle › Tercihler › Güvenlik anahtarları'ndaki mobil servis anahtarını Anahtar'a yapıştır.
TxtKeyOn=Anahtar takılı: Moodle'da teslim ettiğin ödevler defterden kendiliğinden kalkar.
TxtKeyBad=Moodle bu anahtarı kabul etmedi. Güvenlik anahtarları sayfasından yeniden kopyala.
TxtAddFirst=+ Ders ekle  (ödevi olmayan derslerin de burada dursun)
TxtDoneInfo=Aferin! ✓ Geri almak için dersin sayfasındaki ♥ işaretine dokun.
TxtDay=gün
TxtHour=sa
TxtMin=dk
TxtLeft=kaldı
TxtLate=gecikti
TxtLateN=gecikmiş
TxtErr=Moodle'a ulaşılamadı. İnternetini kontrol et, sonra Yenile'ye bas.
TxtBadLink=Bu bağlantı Moodle takvim bağlantısı değil. Ayarlar'dan export_execute.php içeren bağlantıyı yapıştır.
TxtOldLink=Moodle takvim yerine giriş sayfası döndü: bağlantı eski ya da eksik. Moodle'dan yeni takvim bağlantısı al.
TxtNoAnswer=Moodle cevap vermiyor. Biraz sonra Yenile'ye bas.
TxtLoad=Moodle yükleniyor… (ilk seferde 1 dakika sürebilir)\nTxtSlow=Moodle yavaş yanıt veriyor, tekrar deniyorum…
TxtSync=Moodle güncellendi:
TxtNone=Yaklaşan teslim yok
TxtNoHw=Bu ders için yaklaşan ödev yok
TxtNoNotes=Henüz not yok. Yukarıya yaz, Enter'a bas.
TxtMore=not daha · hepsini aç
TxtNoSave=Not kaydedilemedi\nTxtNoUrl=Moodle takvim bağlantını eklemek için Ayarlar'a dokun.
TxtLast=Son eşitleme:
TxtEvents=etkinlik
TxtOn=Açık
TxtOff=Kapalı
TipNear={T} ({C}) için {L} kaldı. Bugün 25 dakika ayır ve ilk adımı yaz.
TipLate={T} ({C}) gecikti. Hemen 15 dakika ayır ya da hocana kısa bir mesaj yaz.
Tip1=En zor dersinle başla: 25 dakika çalış, 5 dakika mola ver.
Tip2=İspanyolca için her gün 10 yeni kelime yaz ve yüksek sesle oku.
Tip3=Çeviri ödevinde önce metni baştan sona bir kez oku, sonra çevirmeye başla.
Tip4=Bugün öğrendiğin üç şeyi ders notlarına tek cümleyle yaz.
Tip5=Telefonu başka odaya koy, sadece bir sekme açık kalsın.
Tip6=Büyük ödevi üç küçük parçaya böl ve ilkini bugün bitir.
Status=Moodle yükleniyor…
Idea=
UpInfo=
Badge=
BadgeA=0
PanelH=600
FootY=570
NewNote=
CurC=
CurN=
CurDot=229,143,177
MdN=
NPage=
NewCourse=
TxtNoCourses=Henüz ders yok. + Ders ekle ile ekleyebilirsin.
TxtAddHint=Örnek: MATH 101 - Calculus
NPrev=
NNext=
EditText=
NoteEmpty=
SetSync=
LgTr=Türkçe
LgEn=English
Lang=tr
@Include3=#@#Dil.inc
@Include4=#@#Dil-#Lang#.inc
Sw1A=0
Sw2A=0
Sw3A=0
Sw4A=0
Sw5A=0
BobTxt=Açık
KeyInfo=
NoCourse=
"""
for i in range(1, 4):
    head += f'K{i}A=0\nK{i}B=\nK{i}T=\nK{i}M=\nK{i}Col=185,85,127\nK{i}Line=246,220,231\nK{i}Fill=255,255,255\nK{i}Go=0\nK{i}Tk=\n'
for i in range(1, 9):
    head += f'C{i}C=\nC{i}N=\nC{i}Ct=\nC{i}Dot=229,143,177\nC{i}A=0\nN{i}T=\nN{i}Box=\nN{i}Col=90,42,62\nN{i}Pat=(?!)\nN{i}X=\nS{i}=\nS{i}X=\n'
for i in range(1, 5):
    head += f'P{i}T=\nP{i}L=\nP{i}Col=185,85,127\nP{i}Box=\nP{i}Pat=(?!)\nP{i}TCol=90,42,62\n'

from lang_en import EN_VARS, UI, TR_FIX
TR_VARS = {}
keep = []
for line in head.split('\n'):
    k = line.split('=', 1)[0]
    if k in EN_VARS:
        TR_VARS[k] = line.split('=', 1)[1]
    else:
        keep.append(line)
head = '\n'.join(keep)
assert set(TR_VARS) == set(EN_VARS), set(EN_VARS) ^ set(TR_VARS)
S.append(head)
sec('MeasureCal', Measure='WebParser', URL='#MoodleURL#', RegExp='(?s)^(.*)$', StringIndex=1, UpdateRate=9000, CodePage=65001,
    FinishAction='[!CommandMeasure MeasureScript "Refresh()"]',
    OnConnectErrorAction='[!CommandMeasure MeasureScript "Fail(\'conn\')"]',
    OnDownloadErrorAction='[!CommandMeasure MeasureScript "Fail(\'conn\')"]',
    OnRegExpErrorAction='[!CommandMeasure MeasureScript "Refresh()"]')
sec('MeasureAct', Measure='WebParser', URL='', RegExp='(?s)^(.*)$', StringIndex=1, UpdateRate=9000, CodePage=65001, Disabled=1,
    FinishAction='[!CommandMeasure MeasureScript "ActRefresh()"]',
    OnConnectErrorAction='[!CommandMeasure MeasureScript "ActFail()"]',
    OnDownloadErrorAction='[!CommandMeasure MeasureScript "ActFail()"]',
    OnRegExpErrorAction='[!CommandMeasure MeasureScript "ActRefresh()"]')
sec('MeasureScript', Measure='Script', ScriptFile='#@#DersDefteri.lua', UpdateDivider=100)
sec('MeasureBob', Measure='Calc', Formula='(MeasureBob+1)%40')
sec('MeasureInput', Measure='Plugin', Plugin='InputText', X=66, Y=552, W=316, H=24, FontFace='Nunito', FontSize=10,
    FontColor='#Ink#', SolidColor='255,255,255', FocusDismiss=1, DefaultValue='',
    **{f'Command{n}': '[!SetVariable NewNote "$UserInput$"][!CommandMeasure MeasureScript "AddNote()"]' for n in range(1, 31)})
sec('MeasureEdit', Measure='Plugin', Plugin='InputText', X=66, Y=322, W=300, H=24, FontFace='Nunito', FontSize=10,
    FontColor='#Ink#', SolidColor='255,255,255', FocusDismiss=1, DefaultValue='',
    Command1='[!SetVariable EditText "$UserInput$"][!CommandMeasure MeasureScript "EditNote()"]')
sec('MeasureCourse', Measure='Plugin', Plugin='InputText', X=20, Y=298, W=360, H=26, FontFace='Nunito', FontSize=10,
    FontColor='#Ink#', SolidColor='255,255,255', FocusDismiss=1, DefaultValue='',
    Command1='[!SetVariable NewCourse "$UserInput$"][!CommandMeasure MeasureScript "AddCourse()"]')
sec('MeasureUrl', Measure='Plugin', Plugin='InputText', X=20, Y=232, W=360, H=24, FontFace='Nunito', FontSize=9,
    FontColor='#Ink#', SolidColor='255,255,255', FocusDismiss=1, DefaultValue='',
    Command1='[!WriteKeyValue Variables MoodleURL "$UserInput$" "#@#Variables.inc"][!Refresh]')
sec('MeasureKey', Measure='Plugin', Plugin='InputText', X=20, Y=232, W=360, H=24, FontFace='Nunito', FontSize=9,
    FontColor='#Ink#', SolidColor='255,255,255', FocusDismiss=1, DefaultValue='',
    Command1='[!WriteKeyValue Variables MoodleKey "$UserInput$" "#@#Variables.inc"][!Refresh]')

# styles
sec('StyTxt', FontFace='Nunito', FontWeight=700, FontSize=10, FontColor='#Ink#', AntiAlias=1, DynamicVariables=1, Hidden=1)
sec('StyScript', FontFace='Cormorant Garamond', FontWeight=700, StringStyle='Italic', FontSize=14, FontColor='#Berry#', AntiAlias=1, DynamicVariables=1, Hidden=1)

# ---------- mini notebook ----------
sec('MeterMini', Meter='Image', ImageName='#@#Images\\defter#ImgSfx#.png', X=340, Y='(7+3*#Bob#*Sin([MeasureBob]*PI/20))', W=52, H=62,
    ImageRotate='(4*#Bob#*Sin([MeasureBob]*PI/20))', AntiAlias=1, DynamicVariables=1, Group='Mini', ToolTipText='Ders Defteri',
    LeftMouseUpAction='[!CommandMeasure MeasureScript "Show(\'home\')"]')
sec('MeterBadgeBg', Meter='Shape', X=380, Y=0, Shape='Ellipse 10,10,9 | Fill Color #Red#,#BadgeA# | Stroke Color 255,255,255,#BadgeA# | StrokeWidth 2',
    DynamicVariables=1, Group='Mini')
sec('MeterBadge', Meter='String', MeterStyle='StyTxt', X=390, Y=2, StringAlign='Center', FontWeight=900, FontSize=8, FontColor='255,255,255',
    Text='#Badge#', Group='Mini', Hidden=0)

# ---------- panel frame + header ----------
scallops = ' '.join([])
shp = {'Shape': 'Rectangle 1.5,1.5,397,(#PanelH#-3),20 | Fill Color #Paper# | Stroke Color #Pink# | StrokeWidth 3',
       'Shape2': 'Rectangle 1.5,1.5,397,58,19 | Fill Color #Pink# | StrokeWidth 0',
       'Shape3': 'Rectangle 1.5,30,397,30 | Fill Color #Pink# | StrokeWidth 0'}
for n in range(29):
    shp[f'Shape{n+4}'] = f'Ellipse {7+n*14},60,7,6 | Fill Color #Pink# | StrokeWidth 0'
sec('MeterBg', Meter='Shape', X=0, Y=0, DynamicVariables=1, Group='Panel', Hidden=1, **shp)
sec('MeterBow', Meter='Image', ImageName='#@#Images\\kurdele#ImgSfx#.png', X=14, Y=20, W=30, H=20, AntiAlias=1, Group='Panel', Hidden=1)
script('MeterTitle', 50, 12, 'Defterim', 'Panel', size=19, color='#HeadInk#')
pill('BtnIdea', 'Panel', 176, 16, 72, 'Fikir ver', '[!CommandMeasure MeasureScript "Show(\'home\')"][!CommandMeasure MeasureScript "NextTip()"]')
pill('BtnSet', 'Panel', 254, 16, 66, 'Ayarlar', '[!CommandMeasure MeasureScript "Show(\'settings\')"]')
pill('BtnClose', 'Panel', 326, 16, 62, 'Küçült', '[!CommandMeasure MeasureScript "Show(\'mini\')"]')

# ---------- HOME ----------
sec('MeterIdeaBg', Meter='Shape', X=14, Y=76, Shape='Rectangle 0,0,372,56,14 | Fill Color #Soft# | StrokeWidth 0', DynamicVariables=1, Group='Home', Hidden=1)
sec('MeterIdea', Meter='String', MeterStyle='StyTxt', X=26, Y=84, W=348, H=42, ClipString=2, FontSize=9, Text='#Idea#', Group='Home')
script('MeterLblUp', 16, 140, 'Yaklaşan', 'Home', size=15)
sec('MeterUpInfo', Meter='String', MeterStyle='StyTxt', X=110, Y=148, FontSize=8, FontWeight=800, FontColor='#Red#', Text='#UpInfo#', Group='Home')
for nm, x, d, t in [('MeterPrev', 342, -1, '‹'), ('MeterNext', 370, 1, '›')]:
    sec(nm, Meter='String', MeterStyle='StyTxt', X=x, Y=139, W=20, StringAlign='Left', FontSize=15, FontWeight=900, FontColor='#Berry#', Text=t,
        SolidColor='0,0,0,1', LeftMouseUpAction=f'[!CommandMeasure MeasureScript "Shift({d})"]', Group='Home')
for i in range(1, 4):
    x = 14 + (i - 1) * 127
    y = 172
    sec(f'MeterK{i}Bg', Meter='Shape', X=x, Y=y,
        Shape=f'Rectangle 0.5,0.5,117,103,16 | Fill Color #K{i}Fill#,#K{i}A# | Stroke Color #K{i}Line#,#K{i}A# | StrokeWidth 1.5',
        DynamicVariables=1, Group='Home', Hidden=1, LeftMouseUpAction=f'[!CommandMeasure MeasureScript "OpenCard({i})"]')
    sec(f'MeterK{i}Big', Meter='String', MeterStyle='StyTxt', X=x + 12, Y=y + 8, FontWeight=900, FontSize=19, FontColor=f'#K{i}Col#',
        InlineSetting='Size | 10', InlinePattern='[^0-9]+$', Text=f'#K{i}B#', Group='Home')
    sec(f'MeterK{i}T', Meter='String', MeterStyle='StyTxt', X=x + 12, Y=y + 42, W=96 if i > 1 else 96, H=34, ClipString=2, FontWeight=800, FontSize=9,
        Text=f'#K{i}T#', Group='Home')
    sec(f'MeterK{i}TkBg', Meter='Shape', X=x + 90, Y=y + 8, Shape=f'Ellipse 10,10,10 | Fill Color #Soft#,#K{i}A# | Stroke Color #Pink2#,#K{i}A# | StrokeWidth 1.2',
        DynamicVariables=1, Group='Home', Hidden=1, ToolTipText='Yaptım', LeftMouseUpAction=f'[!CommandMeasure MeasureScript "DoneCard({i})"]')
    sec(f'MeterK{i}Tk', Meter='String', MeterStyle='StyTxt', X=x + 100, Y=y + 10, StringAlign='Center', FontFace='Segoe UI Symbol', FontWeight=700,
        FontSize=9, FontColor='#Berry#', Text=f'#K{i}Tk#', Group='Home', ToolTipText='Yaptım',
        LeftMouseUpAction=f'[!CommandMeasure MeasureScript "DoneCard({i})"]')
    sec(f'MeterK{i}M', Meter='String', MeterStyle='StyTxt', X=x + 12, Y=y + 82, W=96, H=14, ClipString=1, FontSize=8, FontColor='#Mute#',
        Text=f'#K{i}M#', Group='Home')
script('MeterLblCourses', 16, 290, 'Derslerim', 'Home', size=15)
sec('MeterHomeAdd', Meter='String', MeterStyle='StyTxt', X=384, Y=298, StringAlign='Right', FontSize=9, FontWeight=800, FontColor='#Berry#',
    Text='+ Ders ekle', SolidColor='0,0,0,1', Group='Home',
    LeftMouseUpAction='[!CommandMeasure MeasureScript "Show(\'settings\')"][!CommandMeasure MeasureCourse "ExecuteBatch 1"]')
sec('MeterNoCourse', Meter='String', MeterStyle='StyTxt', X=20, Y=340, W=360, ClipString=1, FontSize=9.5, FontWeight=800, FontColor='#Berry#',
    Text='#NoCourse#', SolidColor='0,0,0,1', Group='Home',
    LeftMouseUpAction='[!CommandMeasure MeasureScript "Show(\'settings\')"][!CommandMeasure MeasureCourse "ExecuteBatch 1"]')
sec('MeterListTop', Meter='Shape', X=14, Y=328, Shape='Line 0,0,372,0 | StrokeWidth 1 | Stroke Color #Line#', DynamicVariables=1, Group='Home', Hidden=1)
for i in range(1, 9):
    y = 330 + (i - 1) * 38
    g = f'Home | Row{i}'
    act = f'[!CommandMeasure MeasureScript "Open({i})"]'
    base_shape = f'Rectangle 0,0,372,37 | Fill Color #Soft#,{{a}} | StrokeWidth 0'
    sec(f'MeterC{i}Bg', Meter='Shape', X=14, Y=y, Shape=base_shape.format(a=1), Shape2='Line 0,37.5,372,37.5 | StrokeWidth 1 | Stroke Color #Line#',
        MouseOverAction=f'[!SetOption MeterC{i}Bg Shape "{base_shape.format(a=255)}"][!UpdateMeter MeterC{i}Bg][!Redraw]',
        MouseLeaveAction=f'[!SetOption MeterC{i}Bg Shape "{base_shape.format(a=1)}"][!UpdateMeter MeterC{i}Bg][!Redraw]',
        LeftMouseUpAction=act, DynamicVariables=1, Group=g, Hidden=1)
    sec(f'MeterC{i}Dot', Meter='Shape', X=20, Y=y + 14, Shape=f'Ellipse 5,5,5 | Fill Color #C{i}Dot#,#C{i}A# | StrokeWidth 0', DynamicVariables=1, Group=g, Hidden=1)
    sec(f'MeterC{i}Code', Meter='String', MeterStyle='StyTxt', X=36, Y=y + 11, FontWeight=800, FontSize=9, FontColor='#Berry#', Text=f'#C{i}C#', Group=g)
    sec(f'MeterC{i}Name', Meter='String', MeterStyle='StyTxt', X=124, Y=y + 10, W=226, H=18, ClipString=1, FontSize=10, Text=f'#C{i}N#', Group=g)
    sec(f'MeterC{i}Ct', Meter='String', MeterStyle='StyTxt', X=380, Y=y + 11, StringAlign='Right', FontSize=9, FontColor='#Mute#', Text=f'#C{i}Ct#', Group=g)
sec('MeterStatus', Meter='String', MeterStyle='StyTxt', X=18, Y='#FootY#', FontSize=8, FontColor='#Mute#', Text='#Status#', Group='Home')
sec('MeterSync', Meter='String', MeterStyle='StyTxt', X=382, Y='(#FootY#-2)', StringAlign='Right', FontSize=9, FontWeight=800, FontColor='#Berry#',
    Text='Yenile', SolidColor='0,0,0,1',
    LeftMouseUpAction='[!CommandMeasure MeasureScript "SyncNow()"]', Group='Home')

# ---------- COURSE (lined paper) ----------
paper = {'Shape': 'Rectangle 3,64,394,566 | Fill Color 255,255,255 | StrokeWidth 0'}
k = 2
for y in range(96, 630, 28):
    paper[f'Shape{k}'] = f'Line 3,{y},397,{y} | StrokeWidth 1 | Stroke Color #PLine#'; k += 1
paper[f'Shape{k}'] = 'Line 38,64,38,630 | StrokeWidth 1 | Stroke Color #Margin#'; k += 1
for y in range(96, 620, 56):
    paper[f'Shape{k}'] = f'Ellipse 18,{y},6,6 | Fill Color #Desk# | Stroke Color #Hole# | StrokeWidth 1'; k += 1
sec('MeterPaper', Meter='Shape', X=0, Y=0, DynamicVariables=1, Group='Course', Hidden=1, **paper)
sec('MeterBack', Meter='String', MeterStyle='StyTxt', X=48, Y=72, FontSize=9, FontWeight=800, FontColor='#Berry#', Text='‹ Geri',
    SolidColor='0,0,0,1', LeftMouseUpAction='[!CommandMeasure MeasureScript "Show(\'home\')"]', Group='Course')
sec('MeterCurCode', Meter='String', MeterStyle='StyTxt', X=58, Y=100, FontSize=8, FontWeight=800, FontColor='#Berry#', Text='#CurC#', Group='Course')
sec('MeterCurCodeBg', Meter='Shape', X=48, Y=97, Shape='Rectangle 0,0,([MeterCurCode:W]+20),19,9.5 | Fill Color #Soft# | Stroke Color #Line# | StrokeWidth 1',
    DynamicVariables=1, Group='Course', Hidden=1)
# draw code text again on top of its pill
sec('MeterCurCode2', Meter='String', MeterStyle='StyTxt', X=58, Y=100, FontSize=8, FontWeight=800, FontColor='#Berry#', Text='#CurC#', Group='Course')
script('MeterCurName', 48, 118, '#CurN#', 'Course', size=19)
script('MeterLblMd', 48, 152, '♡ Moodle ödevleri', 'Course', size=14)
sec('MeterMdN', Meter='String', MeterStyle='StyTxt', X=380, Y=160, StringAlign='Right', FontSize=8, FontColor='#Mute#', Text='#MdN#', Group='Course')
for i in range(1, 5):
    y = 184 + (i - 1) * 28
    sec(f'MeterP{i}Box', Meter='String', MeterStyle='StyTxt', X=46, Y=y - 2, W=20, FontFace='Segoe UI Symbol', FontWeight=400, FontSize=11, FontColor='#Pink2#',
        Text=f'#P{i}Box#', SolidColor='0,0,0,1', ToolTipText='Yaptım', LeftMouseUpAction=f'[!CommandMeasure MeasureScript "ToggleHw({i})"]', Group='Course')
    sec(f'MeterP{i}T', Meter='String', MeterStyle='StyTxt', X=68, Y=y, W=200, H=18, ClipString=1, FontSize=9.5, FontColor=f'#P{i}TCol#', Text=f'#P{i}T#',
        InlineSetting='Strikethrough', InlinePattern=f'#P{i}Pat#', SolidColor='0,0,0,1', ToolTipText='Yaptım',
        LeftMouseUpAction=f'[!CommandMeasure MeasureScript "ToggleHw({i})"]', Group='Course')
    sec(f'MeterP{i}L', Meter='String', MeterStyle='StyTxt', X=384, Y=y, StringAlign='Right', FontSize=9, FontWeight=800, FontColor=f'#P{i}Col#',
        Text=f'#P{i}L#', Group='Course')
script('MeterLblNotes', 48, 292, '♡ Notlarım', 'Course', size=14)
for i in range(1, 9):
    y = 322 + (i - 1) * 28
    sec(f'MeterN{i}Box', Meter='String', MeterStyle='StyTxt', X=46, Y=y - 1, W=20, FontFace='Segoe UI Symbol', FontWeight=400, FontSize=11, FontColor='#Pink2#',
        Text=f'#N{i}Box#', SolidColor='0,0,0,1', ToolTipText='Bitti', LeftMouseUpAction=f'[!CommandMeasure MeasureScript "ToggleNote({i})"]', Group='Course')
    sec(f'MeterN{i}T', Meter='String', MeterStyle='StyTxt', X=68, Y=y + 1, W=292, H=20, ClipString=1, FontSize=10, FontColor=f'#N{i}Col#',
        Text=f'#N{i}T#', InlineSetting='Strikethrough', InlinePattern=f'#N{i}Pat#', SolidColor='0,0,0,1', ToolTipText='Düzenle',
        LeftMouseUpAction=f'[!CommandMeasure MeasureScript "StartEdit({i})"]', Group='Course')
    sec(f'MeterN{i}X', Meter='String', MeterStyle='StyTxt', X=384, Y=y, StringAlign='Right', FontSize=10, FontColor='#Mute#', Text=f'#N{i}X#',
        SolidColor='0,0,0,1', ToolTipText='Sil', LeftMouseUpAction=f'[!CommandMeasure MeasureScript "DeleteNote({i})"]', Group='Course')
sec('MeterNoteEmpty', Meter='String', MeterStyle='StyTxt', X=48, Y=326, FontSize=9, FontColor='#Mute#', Text='#NoteEmpty#', Group='Course')
sec('MeterAddBg', Meter='Shape', X=44, Y=550, Shape='Rectangle 0,0,344,28,14 | Fill Color #Soft# | Stroke Color #Pink# | StrokeWidth 1.5',
    DynamicVariables=1, Group='Course', Hidden=1, LeftMouseUpAction='[!CommandMeasure MeasureInput "ExecuteBatch 1-30"]')
sec('MeterAdd', Meter='String', MeterStyle='StyTxt', X=58, Y=555, FontSize=10, FontColor='#Berry#', Text='✎  Yazmak için dokun…', Group='Course')
sec('MeterNHint', Meter='String', MeterStyle='StyTxt', X=48, Y=594, FontSize=8, FontColor='#Mute#',
    Text='Enter: yeni satır   ·   Esc: bitir   ·   yazıya dokun: düzenle', Group='Course')
sec('MeterNPrev', Meter='String', MeterStyle='StyTxt', X=330, Y=590, StringAlign='Right', FontSize=12, FontWeight=900, FontColor='#Berry#', Text='#NPrev#',
    SolidColor='0,0,0,1', LeftMouseUpAction='[!CommandMeasure MeasureScript "NotePage(-1)"]', Group='Course')
sec('MeterNPage', Meter='String', MeterStyle='StyTxt', X=356, Y=594, StringAlign='Center', FontSize=8, FontColor='#Mute#', Text='#NPage#', Group='Course')
sec('MeterNNext', Meter='String', MeterStyle='StyTxt', X=382, Y=590, FontSize=12, FontWeight=900, FontColor='#Berry#', Text='#NNext#',
    SolidColor='0,0,0,1', LeftMouseUpAction='[!CommandMeasure MeasureScript "NotePage(1)"]', Group='Course')

# ---------- SETTINGS ----------
sec('MeterSBack', Meter='String', MeterStyle='StyTxt', X=20, Y=72, FontSize=9, FontWeight=800, FontColor='#Berry#', Text='‹ Deftere dön',
    SolidColor='0,0,0,1', LeftMouseUpAction='[!CommandMeasure MeasureScript "Show(\'home\')"]', Group='Settings')
script('MeterSL1', 20, 98, 'Moodle bağlantısı', 'Settings', size=15)
sec('MeterSInfo', Meter='String', MeterStyle='StyTxt', X=20, Y=126, W=360, H=34, ClipString=2, FontSize=8.5, FontColor='#Mute#',
    Text="Şifreni değil, Moodle'ın verdiği kişisel takvim bağlantısını kullanır. Bu bağlantıyı kimseyle paylaşma.", Group='Settings')
sec('MeterSSync', Meter='String', MeterStyle='StyTxt', X=20, Y=164, W=360, ClipString=1, FontSize=9, FontWeight=800, Text='#SetSync#', Group='Settings')
pill('BtnSyncNow', 'Settings', 20, 192, 120, 'Şimdi eşitle',
     '[!SetVariable SetSync "#TxtLoad#"][!CommandMeasure MeasureScript "SyncNow()"]',
     fill='#Pink2#,255', hover='#Berry#,255', color='255,255,255')
pill('BtnKey', 'Settings', 304, 192, 76, 'Anahtar', '[!CommandMeasure MeasureKey "ExecuteBatch 1"]',
     fill='#Soft#,255', hover='#Pink#,255', color='#Berry#')
pill('BtnUrl', 'Settings', 148, 192, 150, 'Bağlantıyı değiştir', '[!CommandMeasure MeasureUrl "ExecuteBatch 1"]',
     fill='#Soft#,255', hover='#Pink#,255', color='#Berry#')
sec('MeterSHint', Meter='String', MeterStyle='StyTxt', X=20, Y=262, W=360, H=32, ClipString=2, FontSize=8, FontColor='#Mute#',
    Text='#KeyInfo#', ToolTipText="Defter Moodle'ı her 15 dakikada bir kendiliğinden yeniler. Yeni bağlantıyı Moodle → Takvim → Takvimi dışa aktar'dan alırsın.", Group='Settings')
script('MeterSL2', 20, 300, 'Derslerim', 'Settings', size=15)
pill('BtnAddCourse', 'Settings', 268, 298, 112, '+ Ders ekle', '[!CommandMeasure MeasureCourse "ExecuteBatch 1"]',
     fill='#Pink2#,255', hover='#Berry#,255', color='255,255,255')
sec('MeterSAddHint', Meter='String', MeterStyle='StyTxt', X=110, Y=308, FontSize=8, FontColor='#Mute#', Text='#TxtAddHint#', Group='Settings')
for i in range(1, 9):
    sec(f'MeterS{i}', Meter='String', MeterStyle='StyTxt', X=20, Y=334 + (i - 1) * 20, W=330, ClipString=1, FontSize=8.5, Text=f'#S{i}#', Group='Settings')
    sec(f'MeterS{i}X', Meter='String', MeterStyle='StyTxt', X=380, Y=332 + (i - 1) * 20, StringAlign='Right', FontSize=10, FontColor='#Mute#',
        Text=f'#S{i}X#', SolidColor='0,0,0,1', ToolTipText='Dersi kaldır', LeftMouseUpAction=f'[!CommandMeasure MeasureScript "RemoveCourse({i})"]', Group='Settings')
script('MeterSL3', 20, 492, 'Görünüm', 'Settings', size=15)
sec('MeterSBobL', Meter='String', MeterStyle='StyTxt', X=20, Y=526, FontSize=9.5, Text='Kenarda sallanma', Group='Settings')
pill('BtnBob', 'Settings', 150, 520, 70, '#BobTxt#', '[!CommandMeasure MeasureScript "ToggleBob()"]',
     fill='#Soft#,255', hover='#Pink#,255', color='#Berry#')
sec('MeterSColL', Meter='String', MeterStyle='StyTxt', X=20, Y=566, FontSize=9.5, Text='Renk', Group='Settings')
for i, t in enumerate(THEMES, 1):
    cx = 150 + (i - 1) * 34
    sec(f'MeterSw{i}', Meter='Shape', X=cx, Y=558, DynamicVariables=1, Group='Settings', Hidden=1, ToolTipText=t.capitalize(),
        Shape=f'Ellipse 14,14,13 | Fill Color 0,0,0,0 | Stroke Color #Ink#,#Sw{i}A# | StrokeWidth 1.5',
        Shape2=f'Ellipse 14,14,10 | Fill Color {PALETTES[t]["Pink2"]} | Stroke Color {PALETTES[t]["Berry"]} | StrokeWidth 1',
        LeftMouseUpAction=f'[!CommandMeasure MeasureScript "SetTheme({i})"]')
sec('MeterSLangL', Meter='String', MeterStyle='StyTxt', X=20, Y=606, FontSize=9.5, Text='Dil', Group='Settings')
pill('BtnLangTr', 'Settings', 150, 600, 90, '#LgTr#', '[!CommandMeasure MeasureScript "SetLang(\'tr\')"]', fill='#Soft#,255', hover='#Pink#,255', color='#Berry#')
pill('BtnLangEn', 'Settings', 248, 600, 90, '#LgEn#', '[!CommandMeasure MeasureScript "SetLang(\'en\')"]', fill='#Soft#,255', hover='#Pink#,255', color='#Berry#')
sec('MeterSStatus', Meter='String', MeterStyle='StyTxt', X=20, Y=644, W=360, ClipString=1, FontSize=8, FontColor='#Mute#', Text='#Status#', Group='Settings')

ini = '\n'.join(S)
# every fixed caption becomes a language variable
ui_keys = {}
def ui_var(tr):
    if tr not in ui_keys: ui_keys[tr] = f'U{len(ui_keys) + 1}'
    return '#' + ui_keys[tr] + '#'
out_lines = []
for line in ini.split('\n'):
    for key in ('Text=', 'ToolTipText='):
        if line.startswith(key) and line[len(key):] in UI:
            line = key + ui_var(line[len(key):])
    out_lines.append(line)
ini = '\n'.join(out_lines).replace('\n', '\r\n')
for code in ('tr', 'en'):
    body = '[Variables]\n'
    for k in EN_VARS: body += f'{k}=' + (TR_VARS[k] if code == 'tr' else EN_VARS[k]) + '\n'
    for tr, u in ui_keys.items(): body += f'{u}=' + (TR_FIX.get(tr, tr) if code == 'tr' else UI[tr]) + '\n'
    open(f'{base}/{R}/Dil-{code}.inc', 'w', encoding='utf-16').write(body.replace('\n', '\r\n'))
open(f'{base}/{R}/Dil.inc', 'w', encoding='utf-8').write('[Variables]\r\nLang=tr\r\n')
open(f'{base}/DersDefteri.ini', 'w', encoding='utf-16').write(ini)

# ---------- package ----------
rmskin_ini = ('[rmskin]\r\nName=Ders Defteri\r\nAuthor=Ders Defteri\r\nVersion=2.0\r\nMinimumRainmeter=4.5.0\r\n'
              'LoadType=Skin\r\nLoad=DersDefteri\\DersDefteri.ini\r\n'
              # keep the Moodle link and settings already on the computer when updating
              'VariableFiles=DersDefteri\\@Resources\\Variables.inc\r\n')
buf = io.BytesIO()
with zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED) as z:
    z.writestr('RMSKIN.ini', rmskin_ini.encode('utf-16'))
    for root, _, files in os.walk(base):
        for f in files:
            p = os.path.join(root, f)
            z.write(p, 'Skins/' + os.path.relpath(p, out).replace(os.sep, '/'))
data = buf.getvalue()
dest = os.environ.get('DEST', '/mnt/project-files/ders-defteri/rainmeter')
open(f'{dest}/' + ('DersDefteri.rmskin' if GENERIC else 'DersDefteri-KISISEL-Mehlika-paylasma.rmskin'), 'wb').write(data + struct.pack('<q', len(data)) + b'\x00RMSKIN\x00')
zb = io.BytesIO()
with zipfile.ZipFile(zb, 'w', zipfile.ZIP_DEFLATED) as z:
    for root, _, files in os.walk(base):
        for f in files:
            p = os.path.join(root, f)
            z.write(p, os.path.relpath(p, out).replace(os.sep, '/'))
open(f'{dest}/DersDefteri.zip', 'wb').write(zb.getvalue())
print('ok', len(data), len(S))
