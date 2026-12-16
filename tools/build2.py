# Ders Defteri Rainmeter paketini uretir.  Kullanim: python3 tools/build2.py  (DEST ile hedef klasor)
import os, sys, shutil, zipfile, struct, io
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tema, okullar
from rozet import rozet
src = HERE
# buyuk asil resimler; pakete ekranda gorundukleri boyutta, keskin kucultulmus olarak girer
IMGS = os.environ.get('IMGS', os.path.join(HERE, 'img'))
FONTS = os.environ.get('FONTS', '/mnt/project-files/masaustu-ortak/web/fonts')
out = '/tmp/rm2/out'
shutil.rmtree(out, ignore_errors=True)
base = f'{out}/DersDefteri'
R = '@Resources'
os.makedirs(f'{base}/{R}/Images'); os.makedirs(f'{base}/{R}/Fonts')
for f in ['defter.png', 'kurdele.png']:
    shutil.copy(f'{IMGS}/{f}', f'{base}/{R}/Images/{f}')
for f in os.listdir(FONTS):
    shutil.copy(f'{FONTS}/{f}', f'{base}/{R}/Fonts/{f}')
GENERIC = os.environ.get('GENERIC', '1') == '1'
url = '' if GENERIC else os.environ.get('MOODLE_URL', '')
open(f'{base}/{R}/Variables.inc', 'w', encoding='utf-16').write(
    f"[Variables]\r\n; Moodle takvim bağlantın (kimseyle paylaşma)\r\nMoodleURL={url}\r\n; Moodle anahtarın (isteğe bağlı: teslim ettiğin ödevleri gizler, kimseyle paylaşma)\r\nMoodleKey=\r\n; okulun (Ayarlar > Okulun)\r\nUni=\r\nBob=1\r\n; boyut: 100, 125 ya da 150\r\nSize=\r\n"
    # ç/ğ/ş gibi harfli Windows kullanıcı adlarında Lua dosya açamaz; kayıtlar burada durur, güncellemede korunur
    "StartView=\r\nDD_DersDefteri_dersler_txt=\r\nDD_DersDefteri_yapildi_txt=\r\nDD_DersDefteri_moodle_txt=\r\nDD_DersDefteri_tema_txt=\r\nDD_DersDefteri_dil_txt=\r\n")

# ---------- colour themes: see tema.py ----------
THEMES = tema.TONES
PALETTES = {t: tema.PASTEL_ACIK[t] for t in THEMES}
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

# pastel koyu: ayni resimler; sade: kurdelesiz, duz bir defter simgesi
from PIL import ImageDraw
def rgb(x): return tuple(int(v) for v in x.split(','))
def sade_icon(p, mode, size=(52, 62)):
    S = 8
    im = Image.new('RGBA', (52 * S, 62 * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((5 * S, 4 * S, 47 * S, 58 * S), 10 * S, fill=rgb(p['Pink2']) + (255,))
    d.rounded_rectangle((13 * S, 4 * S, 47 * S, 58 * S), 10 * S, fill=rgb(p['Card']) + (255,), outline=rgb(p['Pink2']), width=int(2.2 * S))
    for y in (20, 28, 36):
        d.rounded_rectangle((20 * S, y * S, (40 if y != 36 else 33) * S, (y + 3) * S), 1.5 * S, fill=rgb(p['Line'] if mode == 'acik' else p['Mute']) + (255,))
    return im.resize(size, Image.LANCZOS)
for st in tema.STYLES:
    for md in tema.MODES:
        for t in THEMES:
            sfx = tema.img_sfx(st, md, t)
            if (st, md) == ('pastel', 'acik'):
                continue
            if st == 'pastel':
                for f in ['defter', 'kurdele']:
                    shutil.copy(f'{base}/{R}/Images/{f}{"" if t == "pembe" else "-" + t}.png', f'{base}/{R}/Images/{f}{sfx}.png')
            else:
                sade_icon(tema.pal(st, md, t), md).save(f'{base}/{R}/Images/defter{sfx}.png')
                rozet('defter', tema.TONE['sade', md][t][0], 28).save(f'{base}/{R}/Images/bas{sfx}.png')
# keskinlik: Rainmeter buyuk bir resmi ekranda kucultunce bulaniklasir. Her resmi tam ekran boyutuna burada
# iyi bir filtreyle kucult (52x62 defter, 30x20 kurdele), Rainmeter hic olceklemesin
# Boyut secenegi: %125 ve %150 icin resimler kendi klasorlerinde, o boyutta yeniden cizilir (bkz. boyut.py)
import boyut
for key, z in boyut.SIZES[::-1]:
    d = f'{base}/{R}/Images' + ('' if key == '100' else key)
    os.makedirs(d, exist_ok=True)
    for f in os.listdir(f'{base}/{R}/Images'):
        base_size = (52, 62) if f.startswith('defter') else (30, 20) if f.startswith('kurdele') else (28, 28) if f.startswith('bas') else None
        if not base_size:
            continue
        size = (boyut.rpx(base_size[0], z), boyut.rpx(base_size[1], z))
        name = f[:-4]
        if f.startswith('defter-sade'):
            st, md, t = name.split('-')[1:4]
            im = sade_icon(tema.pal(st, md, t), md, size)
        elif f.startswith('bas'):
            st, md, t = name.split('-')[1:4]
            im = rozet('defter', tema.TONE['sade', md][t][0], size[0])
        else:
            im = Image.open(f'{base}/{R}/Images/{f}').convert('RGBA')
            if im.size != size:
                im = im.resize(size, Image.LANCZOS)
        im.save(f'{d}/{f}')
# UTF-16 like the other files: Rainmeter's !WriteKeyValue keeps Turkish letters only in UTF-16 files
open(f'{base}/{R}/Tema.inc', 'w', encoding='utf-16', newline='\r\n').write('[Variables]\n' + ''.join(f'{k}={v}\n' for k, v in tema.tema_vars('pastel', 'acik', 'pembe').items()))
lua = open(f'{src}/DersDefteri.lua', encoding='utf-8').read()
if GENERIC:
    import re as _re
    lua = _re.sub(r"local names = \{.*?\n\}", "local names = {}", lua, flags=_re.S)
    lua = _re.sub(r"local order = \{[^\n]*\}", "local order = {}", lua)
assert '-- @PALETTES@' in lua
lua = lua.replace('-- @PALETTES@', tema.lua_table(), 1)
assert '-- @UNIS@' in lua
lua = lua.replace('-- @UNIS@', okullar.lua_table(), 1)
lua = lua.replace('\n', '\r\n')
open(f'{base}/{R}/DersDefteri.lua', 'w', encoding='utf-16').write(lua)

S = []  # ini sections
def sec(name, **kv):
    S.append(f'[{name}]\n' + '\n'.join(f'{k}={v}' for k, v in kv.items()) + '\n')

def pill(name, group, x, y, w, text, action, fill='#PillF#', hover='#PillH#', color='#HeadInk#', stroke='#BodyS#'):
    sh = 'Rectangle 0.5,0.5,{w},28,#PillR# | Fill Color {f} | Stroke Color ' + stroke + ' | StrokeWidth 1'
    sec(name + 'Bg', Meter='Shape', X=x, Y=y, Shape=sh.format(w=w, f=fill),
        MouseOverAction=f'[!SetOption {name}Bg Shape "{sh.format(w=w, f=hover)}"][!UpdateMeter {name}Bg][!Redraw]',
        MouseLeaveAction=f'[!SetOption {name}Bg Shape "{sh.format(w=w, f=fill)}"][!UpdateMeter {name}Bg][!Redraw]',
        LeftMouseUpAction=action, DynamicVariables=1, Group=group, Hidden=1)
    sec(name, Meter='String', MeterStyle='StyTxt', X=x + w // 2, Y=y + 5, StringAlign='Center', FontWeight='#W8#', FontSize=9,
        FontColor=color, Text=text, Group=group)

def script(label, x, y, text, group, size=14, color='#HeadCol#'):
    sec(label, Meter='String', MeterStyle='StyScript', X=x, Y=y, FontSize=f'({size}*#HScale#)', FontColor=color, Text=text, Group=group)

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
TxtBadLink=Bu bir takvim bağlantısı değil. Ayarlar'da Takvimi aç'a dokun, sayfadaki takvim (iCal) bağlantısını yapıştır.
TxtOldLink=Moodle takvim yerine giriş sayfası döndü: bağlantı eski ya da eksik. Moodle'dan yeni takvim bağlantısı al.
TxtNoAnswer=Moodle cevap vermiyor. Biraz sonra Yenile'ye bas.
TxtLoad=Moodle yükleniyor… (ilk seferde 1 dakika sürebilir)\nTxtSlow=Moodle yavaş yanıt veriyor, tekrar deniyorum…
TxtSync=Moodle güncellendi:
TxtNone=Yaklaşan teslim yok
TxtNoHw=Bu ders için yaklaşan ödev yok
TxtNoNotes=Henüz not yok. Yukarıya yaz, Enter'a bas.
TxtMore=not daha · hepsini aç
TxtNoSave=Not kaydedilemedi\nTxtNoUrl=Okulunun takvim bağlantısını eklemek için Ayarlar'a dokun.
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
ModeIco=☾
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
TxtUniPick=Seç ›
UniName=
UniHow=
"""
for i in range(1, 4):
    head += f'K{i}A=0\nK{i}B=\nK{i}T=\nK{i}M=\nK{i}Col=185,85,127\nK{i}Line=246,220,231\nK{i}Fill=255,255,255\nK{i}Go=0\nK{i}Tk=\n'
for i in range(1, 9):
    head += f'C{i}C=\nC{i}N=\nC{i}Ct=\nC{i}Dot=229,143,177\nC{i}A=0\nN{i}T=\nN{i}Box=\nN{i}Col=90,42,62\nN{i}Pat=(?!)\nN{i}X=\nS{i}=\nS{i}X=\n'
for i in range(1, len(okullar.OKULLAR) + 1):
    head += f'UN{i}=\n'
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
sec('MeasureInput', Measure='Plugin', Plugin='InputText', X=76, Y=553, W=298, H=22, FontFace='#FontBody#', FontSize=10,
    FontColor='#Ink#', SolidColor='#Soft#', FocusDismiss=1, DynamicVariables=1, DefaultValue='',
    **{f'Command{n}': '[!SetVariable NewNote "$UserInput$"][!CommandMeasure MeasureScript "AddNote()"]' for n in range(1, 31)})
sec('MeasureEdit', Measure='Plugin', Plugin='InputText', X=66, Y=322, W=300, H=24, FontFace='#FontBody#', FontSize=10,
    FontColor='#Ink#', SolidColor='#Card#', FocusDismiss=1, DynamicVariables=1, DefaultValue='',
    Command1='[!SetVariable EditText "$UserInput$"][!CommandMeasure MeasureScript "EditNote()"]')
sec('MeasureCourse', Measure='Plugin', Plugin='InputText', X=20, Y=310, W=360, H=26, FontFace='#FontBody#', FontSize=10,
    FontColor='#Ink#', SolidColor='#Card#', FocusDismiss=1, DynamicVariables=1, DefaultValue='',
    Command1='[!SetVariable NewCourse "$UserInput$"][!CommandMeasure MeasureScript "AddCourse()"]')
sec('MeasureUrl', Measure='Plugin', Plugin='InputText', X=20, Y=280, W=360, H=24, FontFace='#FontBody#', FontSize=9,
    FontColor='#Ink#', SolidColor='#Card#', FocusDismiss=1, DynamicVariables=1, DefaultValue='',
    Command1='[!WriteKeyValue Variables MoodleURL "$UserInput$" "#@#Variables.inc"][!Refresh]')
sec('MeasureKey', Measure='Plugin', Plugin='InputText', X=20, Y=280, W=360, H=24, FontFace='#FontBody#', FontSize=9,
    FontColor='#Ink#', SolidColor='#Card#', FocusDismiss=1, DynamicVariables=1, DefaultValue='',
    Command1='[!WriteKeyValue Variables MoodleKey "$UserInput$" "#@#Variables.inc"][!Refresh]')

# styles
sec('StyTxt', FontFace='#FontBody#', FontWeight='#W7#', FontSize=10, FontColor='#Ink#', AntiAlias=1, DynamicVariables=1, Hidden=1)
sec('StyScript', FontFace='#FontHead#', FontWeight=600, StringStyle='#HeadStyle#', FontSize=14, FontColor='#Berry#', AntiAlias=1, DynamicVariables=1, Hidden=1)

# ---------- mini notebook ----------
sec('MeterMini', Meter='Image', ImageName='#@#Images\\defter#ImgSfx#.png', X=340, Y='(7+Round(3*#Bob#*Sin([MeasureBob]*PI/20)))', W=52, H=62,
    AntiAlias=1, DynamicVariables=1, Group='Mini', ToolTipText='Ders Defteri',
    LeftMouseUpAction='[!CommandMeasure MeasureScript "Show(\'home\')"]')
sec('MeterBadgeBg', Meter='Shape', X=380, Y=0, Shape='Ellipse 10,10,9 | Fill Color #Red#,#BadgeA# | Stroke Color #Card#,#BadgeA# | StrokeWidth 2',
    DynamicVariables=1, Group='Mini', ToolTipText='Ders Defteri', LeftMouseUpAction='[!CommandMeasure MeasureScript "Show(\'home\')"]')
sec('MeterBadge', Meter='String', MeterStyle='StyTxt', X=390, Y=2, StringAlign='Center', FontWeight='#W9#', FontSize=8, FontColor='255,255,255',
    Text='#Badge#', Group='Mini', Hidden=0, ToolTipText='Ders Defteri', LeftMouseUpAction='[!CommandMeasure MeasureScript "Show(\'home\')"]')

# ---------- panel frame + header ----------
scallops = ' '.join([])
shp = {'Shape': 'Rectangle 1.5,1.5,397,(#PanelH#-3),#PanelR# | Fill Color #Paper# | Stroke Color #Frame# | StrokeWidth #FrameW#',
       'Shape2': 'Rectangle 2,2,396,58,#HeadR# | Fill Color #HeadBg# | StrokeWidth 0',
       'Shape3': 'Rectangle 2,30,396,30 | Fill Color #HeadBg# | StrokeWidth 0',
       # sade: dalgali kenar yerine ince cizgi
       'Shape4': 'Line 2,60,398,60 | Stroke Color #HeadLine#,(255-#ScA#) | StrokeWidth 1'}
for n in range(29):
    shp[f'Shape{n+5}'] = f'Ellipse {7+n*14},60,7,6 | Fill Color #Pink#,#ScA# | StrokeWidth 0'
sec('MeterBg', Meter='Shape', X=0, Y=0, DynamicVariables=1, Group='Panel', Hidden=1, **shp)
sec('MeterBow', Meter='Image', ImageName='#@#Images\\#HeadImg#.png', X=14, Y='#BowY#', W='#BowW#', H='#BowH#', AntiAlias=1, DynamicVariables=1, Group='Panel', Hidden=1)
sec('MeterTitle', Meter='String', MeterStyle='StyScript', X='#TitleX#', Y=31, StringAlign='LeftCenter', FontSize='(19*#HScale#)', FontColor='#HeadFg#', Text='Defterim', Group='Panel')
pill('BtnIdea', 'Panel', 200, 16, 78, 'Fikir ver', '[!CommandMeasure MeasureScript "Show(\'home\')"][!CommandMeasure MeasureScript "NextTip()"]', color='#HeadFg#', stroke='#PillS#')
# yuvarlak simge dugmeleri (yapiskan not gibi): koyu/acik mod, ayarlar, kucult
def icon(name, x, text, action, tip, size=11):
    sh = 'Ellipse 14,14,13.5 | Fill Color {f} | Stroke Color #PillS# | StrokeWidth 1'
    sec(name + 'Bg', Meter='Shape', X=x, Y=16, Shape=sh.format(f='#PillF#'),
        MouseOverAction=f'[!SetOption {name}Bg Shape "{sh.format(f="#PillH#")}"][!UpdateMeter {name}Bg][!Redraw]',
        MouseLeaveAction=f'[!SetOption {name}Bg Shape "{sh.format(f="#PillF#")}"][!UpdateMeter {name}Bg][!Redraw]',
        LeftMouseUpAction=action, ToolTipText=tip, DynamicVariables=1, Group='Panel', Hidden=1)
    sec(name, Meter='String', MeterStyle='StyTxt', X=x + 14, Y=30, StringAlign='CenterCenter', FontFace='Segoe UI Symbol', FontWeight=400,
        FontSize=size, FontColor='#HeadFg#', Text=text, ToolTipText=tip, LeftMouseUpAction=action, Group='Panel')
icon('BtnMode', 288, '#ModeIco#', '[!CommandMeasure MeasureScript "ToggleMode()"]', 'Koyu / açık mod')
icon('BtnSet', 322, '\u2699', '[!CommandMeasure MeasureScript "Show(\'settings\')"]', 'Ayarlar', size=12)
icon('BtnClose', 356, '\u2013', '[!CommandMeasure MeasureScript "Show(\'mini\')"]', 'Küçült', size=11)

# ---------- HOME ----------
sec('MeterIdeaBg', Meter='Shape', X=14, Y=76, Shape='Rectangle 0,0,372,56,#BoxR# | Fill Color #Soft# | StrokeWidth 0', DynamicVariables=1, Group='Home', Hidden=1)
sec('MeterIdea', Meter='String', MeterStyle='StyTxt', X=26, Y=84, W=348, H=42, ClipString=2, FontSize=9, Text='#Idea#', Group='Home')
script('MeterLblUp', 16, 140, 'Yaklaşan', 'Home', size=15)
sec('MeterUpInfo', Meter='String', MeterStyle='StyTxt', X=110, Y=148, FontSize=8, FontWeight='#W8#', FontColor='#Red#', Text='#UpInfo#', Group='Home')
for nm, x, d, t in [('MeterPrev', 342, -1, '‹'), ('MeterNext', 370, 1, '›')]:
    sec(nm, Meter='String', MeterStyle='StyTxt', X=x, Y=139, W=20, StringAlign='Left', FontSize=15, FontWeight='#W9#', FontColor='#Berry#', Text=t,
        SolidColor='0,0,0,1', LeftMouseUpAction=f'[!CommandMeasure MeasureScript "Shift({d})"]', Group='Home')
for i in range(1, 4):
    x = 14 + (i - 1) * 127
    y = 172
    sec(f'MeterK{i}Bg', Meter='Shape', X=x, Y=y,
        Shape=f'Rectangle 0.5,0.5,117,103,#CardR# | Fill Color #K{i}Fill#,#K{i}A# | Stroke Color #K{i}Line#,#K{i}A# | StrokeWidth 1.5',
        DynamicVariables=1, Group='Home', Hidden=1, LeftMouseUpAction=f'[!CommandMeasure MeasureScript "OpenCard({i})"]')
    sec(f'MeterK{i}Big', Meter='String', MeterStyle='StyTxt', X=x + 12, Y=y + 8, FontWeight='#W9#', FontSize=19, FontColor=f'#K{i}Col#',
        InlineSetting='Size | 10', InlinePattern='[^0-9]+$', Text=f'#K{i}B#', Group='Home')
    sec(f'MeterK{i}T', Meter='String', MeterStyle='StyTxt', X=x + 12, Y=y + 42, W=96 if i > 1 else 96, H=34, ClipString=2, FontWeight='#W8#', FontSize=9,
        Text=f'#K{i}T#', Group='Home')
    sec(f'MeterK{i}TkBg', Meter='Shape', X=x + 90, Y=y + 8, Shape=f'Rectangle 0.5,0.5,19,19,#TkR# | Fill Color #Soft#,#K{i}A# | Stroke Color #Pink2#,#K{i}A# | StrokeWidth 1.2',
        DynamicVariables=1, Group='Home', Hidden=1, ToolTipText='Yaptım', LeftMouseUpAction=f'[!CommandMeasure MeasureScript "DoneCard({i})"]')
    sec(f'MeterK{i}Tk', Meter='String', MeterStyle='StyTxt', X=x + 100, Y=y + 10, StringAlign='Center', FontFace='Segoe UI Symbol', FontWeight=700,
        FontSize=9, FontColor='#Berry#', Text=f'#K{i}Tk#', Group='Home', ToolTipText='Yaptım',
        LeftMouseUpAction=f'[!CommandMeasure MeasureScript "DoneCard({i})"]')
    sec(f'MeterK{i}M', Meter='String', MeterStyle='StyTxt', X=x + 12, Y=y + 82, W=96, H=14, ClipString=1, FontSize=8, FontColor='#Mute#',
        Text=f'#K{i}M#', Group='Home')
script('MeterLblCourses', 16, 290, 'Derslerim', 'Home', size=15)
sec('MeterHomeAdd', Meter='String', MeterStyle='StyTxt', X=384, Y=298, StringAlign='Right', FontSize=9, FontWeight='#W8#', FontColor='#Berry#',
    Text='+ Ders ekle', SolidColor='0,0,0,1', Group='Home',
    LeftMouseUpAction='[!CommandMeasure MeasureScript "Show(\'settings\')"][!CommandMeasure MeasureCourse "ExecuteBatch 1"]')
sec('MeterNoCourse', Meter='String', MeterStyle='StyTxt', X=20, Y=340, W=360, ClipString=1, FontSize=9.5, FontWeight='#W8#', FontColor='#Berry#',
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
    sec(f'MeterC{i}Code', Meter='String', MeterStyle='StyTxt', X=36, Y=y + 11, FontWeight='#W8#', FontSize=9, FontColor='#Berry#', Text=f'#C{i}C#', Group=g)
    sec(f'MeterC{i}Name', Meter='String', MeterStyle='StyTxt', X=124, Y=y + 10, W=226, H=18, ClipString=1, FontSize=10, Text=f'#C{i}N#', Group=g)
    sec(f'MeterC{i}Ct', Meter='String', MeterStyle='StyTxt', X=380, Y=y + 11, StringAlign='Right', FontSize=9, FontColor='#Mute#', Text=f'#C{i}Ct#', Group=g)
for i in range(1, 6):
    sec(f'MeterHSw{i}', Meter='Shape', X=14 + (i - 1) * 24, Y='(#FootY#-3)', DynamicVariables=1, Group='Home', Hidden=1, ToolTipText=f'#SwN{i}#',
        Shape=f'Ellipse 10,10,9 | Fill Color 0,0,0,0 | Stroke Color #Ink#,#Sw{i}A# | StrokeWidth 1.5',
        Shape2=f'Ellipse 10,10,6.5 | Fill Color #SwF{i}# | Stroke Color #SwS{i}# | StrokeWidth 1',
        LeftMouseUpAction=f'[!CommandMeasure MeasureScript "SetTheme({i})"]')
sec('MeterStatus', Meter='String', MeterStyle='StyTxt', X=18, Y='(#FootY#+24)', FontSize=8, FontColor='#Mute#', Text='#Status#', Group='Home')
sec('MeterSync', Meter='String', MeterStyle='StyTxt', X=382, Y='(#FootY#-2)', StringAlign='Right', FontSize=9, FontWeight='#W8#', FontColor='#Berry#',
    Text='Yenile', SolidColor='0,0,0,1',
    LeftMouseUpAction='[!CommandMeasure MeasureScript "SyncNow()"]', Group='Home')

# ---------- COURSE (lined paper) ----------
paper = {'Shape': 'Rectangle 3,64,394,566 | Fill Color #Card# | StrokeWidth 0'}
k = 2
for y in range(96, 630, 28):
    paper[f'Shape{k}'] = f'Line 3,{y},397,{y} | StrokeWidth 1 | Stroke Color #PLine#'; k += 1
paper[f'Shape{k}'] = 'Line 38,64,38,630 | StrokeWidth 1 | Stroke Color #Margin#'; k += 1
for y in range(96, 620, 56):
    paper[f'Shape{k}'] = f'Ellipse 18,{y},6,6 | Fill Color #Desk#,#HoleA# | Stroke Color #Hole#,#HoleA# | StrokeWidth 1'; k += 1
sec('MeterPaper', Meter='Shape', X=0, Y=0, DynamicVariables=1, Group='Course', Hidden=1, **paper)
sec('MeterBack', Meter='String', MeterStyle='StyTxt', X=48, Y=72, FontSize=9, FontWeight='#W8#', FontColor='#Berry#', Text='‹ Geri',
    SolidColor='0,0,0,1', LeftMouseUpAction='[!CommandMeasure MeasureScript "Show(\'home\')"]', Group='Course')
sec('MeterCurCode', Meter='String', MeterStyle='StyTxt', X=58, Y=100, FontSize=8, FontWeight='#W8#', FontColor='#Berry#', Text='#CurC#', Group='Course')
sec('MeterCurCodeBg', Meter='Shape', X=48, Y=97, Shape='Rectangle 0,0,([MeterCurCode:W]+20),19,(#BoxR#*0.68) | Fill Color #Soft# | Stroke Color #Line# | StrokeWidth 1',
    DynamicVariables=1, Group='Course', Hidden=1)
# draw code text again on top of its pill
sec('MeterCurCode2', Meter='String', MeterStyle='StyTxt', X=58, Y=100, FontSize=8, FontWeight='#W8#', FontColor='#Berry#', Text='#CurC#', Group='Course')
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
    sec(f'MeterP{i}L', Meter='String', MeterStyle='StyTxt', X=384, Y=y, StringAlign='Right', FontSize=9, FontWeight='#W8#', FontColor=f'#P{i}Col#',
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
sec('MeterAddBg', Meter='Shape', X=44, Y=550, Shape='Rectangle 0,0,344,28,#BoxR# | Fill Color #Soft# | Stroke Color #Frame# | StrokeWidth 1.5',
    DynamicVariables=1, Group='Course', Hidden=1, LeftMouseUpAction='[!CommandMeasure MeasureInput "ExecuteBatch 1-30"]')
sec('MeterAdd', Meter='String', MeterStyle='StyTxt', X=58, Y=555, FontSize=10, FontColor='#Berry#', Text='✎  Yazmak için dokun…', Group='Course')
sec('MeterNHint', Meter='String', MeterStyle='StyTxt', X=48, Y=594, FontSize=8, FontColor='#Mute#',
    Text='Enter: yeni satır   ·   Esc: bitir   ·   yazıya dokun: düzenle', Group='Course')
sec('MeterNPrev', Meter='String', MeterStyle='StyTxt', X=330, Y=590, StringAlign='Right', FontSize=12, FontWeight='#W9#', FontColor='#Berry#', Text='#NPrev#',
    SolidColor='0,0,0,1', LeftMouseUpAction='[!CommandMeasure MeasureScript "NotePage(-1)"]', Group='Course')
sec('MeterNPage', Meter='String', MeterStyle='StyTxt', X=356, Y=594, StringAlign='Center', FontSize=8, FontColor='#Mute#', Text='#NPage#', Group='Course')
sec('MeterNNext', Meter='String', MeterStyle='StyTxt', X=382, Y=590, FontSize=12, FontWeight='#W9#', FontColor='#Berry#', Text='#NNext#',
    SolidColor='0,0,0,1', LeftMouseUpAction='[!CommandMeasure MeasureScript "NotePage(1)"]', Group='Course')

# ---------- SETTINGS ----------
sec('MeterSBack', Meter='String', MeterStyle='StyTxt', X=20, Y=72, FontSize=9, FontWeight='#W8#', FontColor='#Berry#', Text='‹ Deftere dön',
    SolidColor='0,0,0,1', LeftMouseUpAction='[!CommandMeasure MeasureScript "Show(\'home\')"]', Group='Settings')
script('MeterSL1', 20, 98, 'Okul takvimi', 'Settings', size=15)
sec('MeterSUniL', Meter='String', MeterStyle='StyTxt', X=20, Y=134, FontSize=9.5, Text='Okulun', Group='Settings')
pill('BtnUni', 'Settings', 96, 128, 150, '#UniName#', '[!CommandMeasure MeasureScript "Show(\'uni\')"]',
     fill='#Soft#,255', hover='#Pink#,255', color='#Berry#')
pill('BtnUniGo', 'Settings', 254, 128, 126, 'Takvimi aç ↗', '[!CommandMeasure MeasureScript "OpenUni()"]',
     fill='#Pink2#,255', hover='#Berry#,255', color='#OnAcc#')
# okulun adım adım tarifi (en çok 3 satır)
sec('MeterSInfo', Meter='String', MeterStyle='StyTxt', X=20, Y=164, W=360, H=48, ClipString=1, FontSize=8.5, FontColor='#Mute#',
    Text='#UniHow#', ToolTipText="Şifreni değil, okulunun verdiği kişisel takvim bağlantısını kullanır. Bu bağlantıyı kimseyle paylaşma.", Group='Settings')
sec('MeterSSync', Meter='String', MeterStyle='StyTxt', X=20, Y=214, W=360, ClipString=1, FontSize=9, FontWeight='#W8#', Text='#SetSync#', Group='Settings')
pill('BtnSyncNow', 'Settings', 20, 240, 120, 'Şimdi eşitle',
     '[!SetVariable SetSync "#TxtLoad#"][!CommandMeasure MeasureScript "SyncNow()"]',
     fill='#Pink2#,255', hover='#Berry#,255', color='#OnAcc#')
pill('BtnKey', 'Settings', 304, 240, 76, 'Anahtar', '[!CommandMeasure MeasureKey "ExecuteBatch 1"]',
     fill='#Soft#,255', hover='#Pink#,255', color='#Berry#')
pill('BtnUrl', 'Settings', 148, 240, 150, 'Bağlantıyı değiştir', '[!CommandMeasure MeasureUrl "ExecuteBatch 1"]',
     fill='#Soft#,255', hover='#Pink#,255', color='#Berry#')
sec('MeterSHint', Meter='String', MeterStyle='StyTxt', X=20, Y=276, W=360, H=30, ClipString=2, FontSize=8, FontColor='#Mute#',
    Text='#KeyInfo#', ToolTipText="Defter Moodle'ı her 15 dakikada bir kendiliğinden yeniler. Yeni bağlantıyı Moodle → Takvim → Takvimi dışa aktar'dan alırsın.", Group='Settings')
script('MeterSL2', 20, 312, 'Derslerim', 'Settings', size=15)
pill('BtnAddCourse', 'Settings', 268, 310, 112, '+ Ders ekle', '[!CommandMeasure MeasureCourse "ExecuteBatch 1"]',
     fill='#Pink2#,255', hover='#Berry#,255', color='#OnAcc#')
sec('MeterSAddHint', Meter='String', MeterStyle='StyTxt', X=110, Y=320, FontSize=8, FontColor='#Mute#', Text='#TxtAddHint#', Group='Settings')
for i in range(1, 9):
    sec(f'MeterS{i}', Meter='String', MeterStyle='StyTxt', X=20, Y=344 + (i - 1) * 18, W=330, ClipString=1, FontSize=8.5, Text=f'#S{i}#', Group='Settings')
    sec(f'MeterS{i}X', Meter='String', MeterStyle='StyTxt', X=380, Y=342 + (i - 1) * 18, StringAlign='Right', FontSize=10, FontColor='#Mute#',
        Text=f'#S{i}X#', SolidColor='0,0,0,1', ToolTipText='Dersi kaldır', LeftMouseUpAction=f'[!CommandMeasure MeasureScript "RemoveCourse({i})"]', Group='Settings')
script('MeterSL3', 20, 492, 'Görünüm', 'Settings', size=15)
# Tasarım ve mod tek satırda: Pastel / Sade  ·  Açık / Koyu
sec('MeterSStyL', Meter='String', MeterStyle='StyTxt', X=20, Y=530, FontSize=9.5, Text='Tasarım', Group='Settings')
for x, k, t, a, v in [(96, 'StyP', 'Pastel', "SetStyle('pastel')", 'StP'), (164, 'StyS', 'Sade', "SetStyle('sade')", 'StS'),
                      (246, 'MdA', 'Açık', "SetMode('acik')", 'MdA'), (314, 'MdK', 'Koyu', "SetMode('koyu')", 'MdK')]:
    pill(f'Btn{k}', 'Settings', x, 524, 66, t, f'[!CommandMeasure MeasureScript "{a}"]', fill=f'#{v}F#', hover=f'#{v}F#', color=f'#{v}T#')
sec('MeterSBobL', Meter='String', MeterStyle='StyTxt', X=20, Y=568, FontSize=9.5, Text='Kenarda sallanma', Group='Settings')
pill('BtnBob', 'Settings', 150, 562, 70, '#BobTxt#', '[!CommandMeasure MeasureScript "ToggleBob()"]',
     fill='#Soft#,255', hover='#Pink#,255', color='#Berry#')
sec('MeterSColL', Meter='String', MeterStyle='StyTxt', X=20, Y=606, FontSize=9.5, Text='Renk', Group='Settings')
for i in range(1, 6):
    cx = 150 + (i - 1) * 34
    sec(f'MeterSw{i}', Meter='Shape', X=cx, Y=598, DynamicVariables=1, Group='Settings', Hidden=1, ToolTipText=f'#SwN{i}#',
        Shape=f'Rectangle 1,1,26,26,(#SwR#+3) | Fill Color 0,0,0,0 | Stroke Color #Ink#,#Sw{i}A# | StrokeWidth 1.5',
        Shape2=f'Rectangle 4,4,20,20,#SwR# | Fill Color #SwF{i}# | Stroke Color #SwS{i}# | StrokeWidth 1',
        LeftMouseUpAction=f'[!CommandMeasure MeasureScript "SetTheme({i})"]')
sec('MeterSLangL', Meter='String', MeterStyle='StyTxt', X=20, Y=642, FontSize=9.5, Text='Dil', Group='Settings')
pill('BtnLangTr', 'Settings', 150, 636, 90, '#LgTr#', '[!CommandMeasure MeasureScript "SetLang(\'tr\')"]', fill='#Soft#,255', hover='#Pink#,255', color='#Berry#')
pill('BtnLangEn', 'Settings', 248, 636, 90, '#LgEn#', '[!CommandMeasure MeasureScript "SetLang(\'en\')"]', fill='#Soft#,255', hover='#Pink#,255', color='#Berry#')
sec('MeterSSizeL', Meter='String', MeterStyle='StyTxt', X=20, Y=680, FontSize=9.5, Text='Boyut', Group='Settings')
for k, x in (('100', 150), ('125', 226), ('150', 302)):
    pill(f'BtnSz{k}', 'Settings', x, 674, 70, f'#Sz{k}#', f'[!CommandMeasure MeasureScript "SetSize(\'{k}\', \'settings\')"]', fill='#Soft#,255', hover='#Pink#,255', color='#Berry#')

# ---------- OKUL SEÇİMİ ----------
sec('MeterUBack', Meter='String', MeterStyle='StyTxt', X=20, Y=72, FontSize=9, FontWeight='#W8#', FontColor='#Berry#', Text='‹ Ayarlara dön',
    SolidColor='0,0,0,1', LeftMouseUpAction='[!CommandMeasure MeasureScript "Show(\'settings\')"]', Group='Uni')
script('MeterUL1', 20, 98, 'Okulunu seç', 'Uni', size=15)
for i in range(1, len(okullar.OKULLAR) + 1):
    pill(f'BtnU{i}', 'Uni', 20, 96 + i * 34, 360, f'#UN{i}#', f'[!CommandMeasure MeasureScript "SetUni({i})"]',
         fill='#Soft#,255', hover='#Pink#,255', color='#Berry#')
sec('MeterUNote', Meter='String', MeterStyle='StyTxt', X=20, Y=(110 + (len(okullar.OKULLAR) + 1) * 34), W=360, H=34, ClipString=2, FontSize=8, FontColor='#Mute#',
    Text='Okulun listede yoksa Diğer\'i seç: iCal veren her sistem olur.', Group='Uni')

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
for sfx, txt in boyut.variants(ini).items():
    open(f'{base}/DersDefteri{sfx}.ini', 'w', encoding='utf-16').write(txt)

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
