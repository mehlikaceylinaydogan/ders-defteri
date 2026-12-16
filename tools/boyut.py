# Boyut secenegi (%100 / %125 / %150): Rainmeter'da bir widget'i kalite kaybetmeden buyutmenin yolu her seyi
# o boyutta yeniden cizmektir. Bu dosya %100 icin uretilen .ini'yi alir, butun konum, boyut, yazi boyutu ve sekil
# olculerini Z ile carpar. Lua'nin yazdigi degiskenler (PanelH, satir yerleri...) olceksiz kalir; ini'de kullanildiklari
# her yerde (... )*Z icine alindiklari icin dogru sonuc cikar. Resimler her boyut icin ayri klasorde, o boyutta cizilir.
import re

SIZES = [('100', 1.0), ('125', 1.25), ('150', 1.5)]
GEO = {'X', 'Y', 'W', 'H', 'FontSize', 'ClipStringH', 'ClipStringW'}
SKIP_SECTIONS = {'rainmeter', 'metadata', 'variables'}


def num(s):
    return re.fullmatch(r'-?\d+(\.\d+)?', s.strip()) is not None


def rpx(n, z):
    """pixel size at scale z, rounded half up like Rainmeter's Round()"""
    return int(n * z + 0.5)


def fmt(v):
    v = round(v, 3)
    return str(int(v)) if v == int(v) else str(v)


def sv(val, z, rnd=False):
    """scale one value: number, #Var#, (formula); keeps an r/R suffix"""
    v = val.strip()
    if v == '':
        return val
    suf = ''
    if v[-1] in 'rR' and (v[:-1].strip().endswith(')') or num(v[:-1])):
        suf, v = v[-1], v[:-1].strip()
    if num(v):
        out = fmt(float(v) * z)
        if rnd:
            out = str(rpx(float(v), z))
        return out + suf
    inner = v
    out = f'(({inner})*{fmt(z)})'
    if rnd:
        out = f'(Round(({inner})*{fmt(z)}))'
    return out + suf


def split_top(s, sep=','):
    parts, depth, cur = [], 0, ''
    for ch in s:
        if ch in '([':
            depth += 1
        elif ch in ')]':
            depth -= 1
        if ch == sep and depth == 0:
            parts.append(cur); cur = ''
        else:
            cur += ch
    parts.append(cur)
    return parts


def scale_args(args, z, geo_count=None):
    parts = split_top(args)
    out = []
    for i, p in enumerate(parts):
        out.append(sv(p, z) if (geo_count is None or i < geo_count) else p)
    return ','.join(out)


# how many leading arguments of a shape / path segment are lengths
SHAPE_GEO = {'Rectangle': None, 'Ellipse': None, 'Line': None, 'Curve': None, 'Arc': 6}
SEG_GEO = {'LineTo': None, 'CurveTo': None, 'ArcTo': 4, 'SetWinding': 0, 'ClosePath': 0}


def scale_modifier(seg, z):
    s = seg.strip()
    m = re.match(r'(\w+)\s*(.*)$', s, re.S)
    if not m:
        return seg
    k, a = m.group(1), m.group(2)
    if k in ('StrokeWidth',):
        return f' {k} {sv(a, z)} '
    if k in ('StrokeDashes', 'Offset'):
        return f' {k} {scale_args(a, z)} '
    if k == 'Rotate':  # angle, anchorX, anchorY
        p = split_top(a)
        return f' {k} ' + ','.join([p[0]] + [sv(x, z) for x in p[1:]]) + ' '
    return seg


def scale_shape(val, z):
    segs = val.split('|')
    first = segs[0].strip()
    m = re.match(r'(\w+)\s+(.*)$', first, re.S)
    if m and m.group(1) in SHAPE_GEO:
        first = f'{m.group(1)} {scale_args(m.group(2), z, SHAPE_GEO[m.group(1)])} '
    else:
        first = segs[0]
    return '|'.join([first] + [scale_modifier(s, z) for s in segs[1:]])


def scale_path(val, z):
    segs = val.split('|')
    out = [' ' + scale_args(segs[0].strip(), z) + ' ']
    for s in segs[1:]:
        m = re.match(r'\s*(\w+)\s*(.*)$', s, re.S)
        if m and m.group(1) in SEG_GEO:
            n = SEG_GEO[m.group(1)]
            out.append(f' {m.group(1)} ' + (scale_args(m.group(2), z, n) if n != 0 else m.group(2).strip()) + ' ')
        else:
            out.append(s)
    return '|'.join(out).strip()


def scale_actions(val, z):
    # [!SetOption Meter Shape "..."] inside mouse actions
    return re.sub(r'(!SetOption\s+\S+\s+Shape\d*\s+")([^"]*)(")', lambda m: m.group(1) + scale_shape(m.group(2), z) + m.group(3), val)


def scale_ini(text, z, img_from='Images', img_to=None, extra_vars=None):
    lines = text.split('\n')
    # option names used as paths: "Path Name" in a Shape
    paths = set(re.findall(r'^Shape\d*=\s*Path\s+(\w+)', text, re.M))
    out, sec = [], ''
    for line in lines:
        ms = re.match(r'^\[(.+)\]\s*$', line.strip())
        if ms:
            sec = ms.group(1).lower()
            out.append(line)
            if sec == 'variables' and extra_vars:
                out.extend(f'{k}={v}' for k, v in extra_vars.items())
            continue
        m = re.match(r'^(\w+)=(.*)$', line, re.S)
        if not m or sec in SKIP_SECTIONS:
            out.append(line); continue
        k, v = m.group(1), m.group(2)
        if k in GEO:
            v = sv(v, z, rnd=k in ('X', 'Y', 'W', 'H'))
        elif re.fullmatch(r'Shape\d*', k):
            v = scale_shape(v, z)
        elif k in paths:
            v = scale_path(v, z)
        elif re.fullmatch(r'InlineSetting\d*', k) and re.match(r'\s*Size\s*\|', v):
            a, b = v.split('|', 1)
            v = f'{a}| {sv(b, z)}'
        elif k.endswith('Action'):
            v = scale_actions(v, z)
        elif k == 'ImageName' and img_to:
            v = v.replace(f'#@#{img_from}\\', f'#@#{img_to}\\')
        out.append(f'{k}={v}')
    return '\n'.join(out)


AUTO = """[MeasureSzDpi]
Measure=Registry
RegHKey=HKEY_CURRENT_USER
RegKey=Control Panel\\Desktop\\WindowMetrics
RegValue=AppliedDPI
UpdateDivider=-1

[MeasureSzAware]
Measure=Registry
RegHKey=HKEY_CURRENT_USER
RegKey=Software\\Microsoft\\Windows NT\\CurrentVersion\\AppCompatFlags\\Layers
RegValue=#PROGRAMPATH#Rainmeter.exe
UpdateDivider=-1

"""


def add_auto_measures(txt):
    """ilk kurulumda Windows ekran olcegini okumak icin iki olcu: [Variables]'tan hemen sonra, Lua'dan once guncellenir"""
    m = re.search(r'^\[Variables\]\s*$', txt, flags=re.M)
    n = re.search(r'^\[', txt[m.end():], flags=re.M)
    i = m.end() + n.start()
    txt = txt[:i] + AUTO + txt[i:]
    # yazi kutularinin (InputText) ad ve yazi boyu: keskin modda Windows bunlari bir kez daha buyutuyor, Lua geri kucultur
    # InputText yazi boyunu yalnizca tam sayi olarak okuyor: 12.5 gibi bir deger kutuyu bos birakiyordu
    fonts = []

    def fix(sm):
        body = sm.group(2)
        if not re.search(r'^Plugin=InputText\s*$', body, flags=re.M):
            return sm.group(0)
        fm = re.search(r'^FontSize=([0-9.]+)\s*$', body, flags=re.M)
        fs = int(float(fm.group(1)) + 0.5) if fm else 10
        fonts.append(f'{sm.group(1)}:{fs}')
        if fm:
            body = body[:fm.start(1)] + str(fs) + body[fm.end(1):]
        return f'[{sm.group(1)}]\n' + body
    txt = re.sub(r'^\[([^\]\n]+)\]\n((?:(?!\[).*\n?)*)', fix, txt, flags=re.M)
    if fonts:
        txt = re.sub(r'^\[Variables\]\s*$', '[Variables]\nInFonts=' + '|'.join(fonts), txt, count=1, flags=re.M)
    return txt


def variants(ini, img_dir='Images', crlf=True):
    """{'': ini_100, '-125': ..., '-150': ...}; every file knows its own size (MySize) and scale (Z)"""
    nl = '\r\n' if crlf else '\n'
    t = ini.replace('\r\n', '\n')
    out = {}
    SZ = 'Sz100=%100\nSz125=%125\nSz150=%150'
    for key, z in SIZES:
        if key == '100':
            txt = re.sub(r'^\[Variables\]\s*$', '[Variables]\nZ=1\nMySize=100\n' + SZ, t, count=1, flags=re.M)
        else:
            txt = scale_ini(t, z, img_dir, img_dir + key, {'Z': fmt(z), 'MySize': key, 'Sz100': '%100', 'Sz125': '%125', 'Sz150': '%150'})
        assert 'MySize=' in txt
        txt = add_auto_measures(txt)
        out['' if key == '100' else '-' + key] = txt.replace('\n', nl)
    return out
