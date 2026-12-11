# Ders Defteri renkleri: tasarim (pastel / sade) x mod (acik / koyu) x renk.
# build2.py bundan Tema.inc'i ve Lua'daki PALETTES tablosunu uretir.
TONES = ['pembe', 'mavi', 'yesil', 'sari', 'lila']
STYLES = ['pastel', 'sade']
MODES = ['acik', 'koyu']
KEYS = ['Ink', 'HeadInk', 'Pink', 'Pink2', 'Berry', 'Red', 'Mute', 'Line', 'Soft', 'Paper', 'Desk', 'PLine', 'Margin', 'Hole'] + \
       [f'Dot{i}' for i in range(1, 9)] + ['Card', 'OnAcc']


def h(x): return ','.join(str(int(x[i:i + 2], 16)) for i in (0, 2, 4))


def P(*v): return dict(zip(KEYS, v))


PASTEL_ACIK = {  # bugune kadarki renkler (degismedi)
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
BASE = {
    ('pastel', 'koyu'): dict(Ink='f5dce7', HeadInk='fff0f6', Red='ff7fae', Mute='bf91a6', Line='4a3340', Soft='3a2630', Paper='24171d',
                             Card='2e1e25', OnAcc='2a1720', Desk='1a1015', PLine='3e2a33', Hole='4a3340'),
    ('sade', 'acik'): dict(Ink='2b3038', HeadInk='12161c', Red='b42318', Mute='7d8591', Line='e2e5e9', Soft='f1f3f5', Paper='f7f8fa',
                           Card='ffffff', OnAcc='ffffff', Pink='eceef1', Desk='eef0f3', PLine='eceef1', Margin='c9ced6', Hole='dfe3e8'),
    ('sade', 'koyu'): dict(Ink='d9dde3', HeadInk='f2f4f7', Red='f97066', Mute='848c98', Line='363b43', Soft='2a2f36', Paper='1b1e23',
                           Card='23272e', OnAcc='14171b', Pink='2a2e35', Desk='16181c', PLine='2e333a', Margin='4a515b', Hole='363b43'),
}
TONE = {  # pastel koyu: (Pink, Pink2, Berry)
    ('pastel', 'koyu'): {'pembe': ('5a3445', 'e58fb1', 'f29bc0'), 'mavi': ('2f4766', '8cb6e4', '9cc2f0'), 'yesil': ('2f5240', '8ec69e', '96d3a8'),
                         'sari': ('5a4a22', 'ecc86e', 'f0cf72'), 'lila': ('47385f', 'b89ce0', 'c4a9ee')},
    # sade: grafit, petrol, haki, lacivert, kiremit
    ('sade', 'acik'): {'pembe': '3f4a5a', 'mavi': '2f6b66', 'yesil': '5f6440', 'sari': '2f4a6d', 'lila': '9a4f33'},
    ('sade', 'koyu'): {'pembe': 'a9b3c1', 'mavi': '7cc0b8', 'yesil': 'b8bd8e', 'sari': '8fb0dc', 'lila': 'e3987d'},
}
# sade: ders renkleri sakin ve birbirinden ayrilir
SADE_DOTS = {'acik': ['3f4a5a', '2f6b66', '2f4a6d', '9a4f33', '5f6440', '6b5b8a', '8a6d3b', '4f7a94'],
             'koyu': ['a9b3c1', '7cc0b8', '8fb0dc', 'e3987d', 'b8bd8e', 'b4a4d6', 'd4b27a', '8cc0dc']}
DOTS = {'pastel': ['229,143,177', '140,182,228', '142,198,158', '236,200,110', '184,156,224'],
        'sade': [h(x) for x in ('5b6573', '2f6b66', '6b7048', '2f4a6d', 'a45a3c')]}
RING = {'pastel': ['185,85,127', '74,120,178', '74,140,96', '176,132,30', '128,92,180'],
        'sade': [h(x) for x in ('3f4a5a', '24524e', '4d5234', '22384f', '7d3f28')]}
NAMES = {'pastel': ['Pembe', 'Mavi', 'Yeşil', 'Sarı', 'Lila'], 'sade': ['Grafit', 'Petrol', 'Haki', 'Lacivert', 'Kiremit']}

STYLE_VARS = {
    'pastel': dict(FontHead='Cormorant Garamond', HeadStyle='Italic', HScale='1', FontBody='Nunito', W7='700', W8='800', W9='900',
                   FrameW='3', ScA='255', IconHide='0', TitleX='50', PanelR='20', HeadR='19', CardR='16', PillR='14', BoxR='14', TkR='10', SwR='10', HoleA='255'),
    'sade': dict(FontHead='Inter', HeadStyle='Normal', HScale='0.8', FontBody='Inter', W7='500', W8='600', W9='600',
                 FrameW='1', ScA='0', IconHide='1', TitleX='18', PanelR='12', HeadR='11', CardR='10', PillR='6', BoxR='6', TkR='5', SwR='4', HoleA='0'),
}


def pal(style, mode, tone):
    if (style, mode) == ('pastel', 'acik'):
        p = dict(PASTEL_ACIK[tone]); p.update(Card='255,255,255', OnAcc='255,255,255')
        return p
    p = {k: h(v) for k, v in BASE[style, mode].items()}
    t = TONE[style, mode][tone]
    if style == 'pastel':
        p.update(Pink=h(t[0]), Pink2=h(t[1]), Berry=h(t[2]), Margin=h(t[1]))
        for i in range(1, 9):
            p[f'Dot{i}'] = PASTEL_ACIK[tone][f'Dot{i}']
    else:
        p.update(Pink2=h(t), Berry=h(t))
        dots = SADE_DOTS[mode]
        first = TONE[style, mode][tone]
        dots = [first] + [d for d in dots if d != first][:7]
        for i, d in enumerate(dots, 1):
            p[f'Dot{i}'] = h(d)
    return p


def img_sfx(style, mode, tone):
    if (style, mode) == ('pastel', 'acik'):
        return '' if tone == 'pembe' else '-' + tone
    return f'-{style}-{mode}-{tone}'


def tema_vars(style, mode, tone):
    v = dict(Theme=tone, Style=style, Mode=mode, ImgSfx=img_sfx(style, mode, tone))
    v.update(STYLE_VARS[style])
    p = pal(style, mode, tone)
    v.update(p)
    sade, koyu = style == 'sade', mode == 'koyu'
    v['HeadBg'] = p['Card'] if sade else p['Pink']
    v['Frame'] = p['Line'] if sade else p['Pink']
    v['HeadCol'] = p['HeadInk'] if sade else p['Berry']
    v['PillF'] = p['Soft'] if sade else ('0,0,0,70' if koyu else '255,255,255,140')
    v['PillH'] = p['Line'] if sade else ('0,0,0,130' if koyu else '255,255,255,255')
    v['PillS'] = p['Line'] + (',255' if sade else ',0')
    for i in range(5):
        v[f'SwF{i + 1}'] = DOTS[style][i]
        v[f'SwS{i + 1}'] = RING[style][i]
        v[f'SwN{i + 1}'] = NAMES[style][i]
    return v


def lua_table():
    out = ['PALETTES = {']
    for s in STYLES:
        for m in MODES:
            for t in TONES:
                v = tema_vars(s, m, t)
                out.append(f"  ['{s}/{m}/{t}'] = {{" + ', '.join(f"{k}='{x}'" for k, x in v.items()) + '},')
    out.append('}')
    return '\n'.join(out)
