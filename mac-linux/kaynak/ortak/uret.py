#!/usr/bin/env python3
"""Bir widget'in Mac ve Linux surumunu uretir (mac-linux klasoru).

Kullanim:  python3 uret.py <widget.json> <cikti-klasoru>

widget.json: ad, kimlik, uygAd, linuxAd, simge, linuxSimge, httpOnek, acik, kapali,
acikkenUstte, eskiArayuz, kaynakHtml (widget.json'a gore yol), test (Mac testi tiklama noktalari).
"""
import json, pathlib, re, shutil, sys

ORTAK = pathlib.Path(__file__).resolve().parent
ayar_yolu = pathlib.Path(sys.argv[1]).resolve()
CIKTI = pathlib.Path(sys.argv[2]).resolve()
A = json.loads(ayar_yolu.read_text(encoding='utf-8'))
kaynak = (ayar_yolu.parent / A['kaynakHtml']).resolve()

def yaz(yol, metin, calistir=False):
    yol = CIKTI / yol
    yol.parent.mkdir(parents=True, exist_ok=True)
    yol.write_text(metin, encoding='utf-8')
    if calistir:
        yol.chmod(0o755)

def doldur(metin):
    for k in ('ad', 'kimlik', 'uygAd', 'linuxAd', 'simge', 'linuxSimge', 'aciklama'):
        metin = metin.replace('{{' + k + '}}', str(A.get(k, '')))
    return metin

# ---- web/index.html ----
html = kaynak.read_text(encoding='utf-8')
html = re.sub(r'<link rel="preconnect"[^>]*>\s*', '', html)
html = re.sub(r'<link rel="stylesheet" href="https://fonts\.googleapis\.com[^>]*>\s*', '', html)
html = re.sub(r'<script type="application/json" id="claude-artifacts-manifest">.*?</script>\s*', '', html, flags=re.S)
for eski, yeni in A.get('duzeltmeler', []):
    assert eski in html, 'duzeltme bulunamadi: ' + eski
    html = html.replace(eski, yeni)
css = (ORTAK / 'web' / 'kopru.css').read_text(encoding='utf-8')
if A.get('eskiArayuz'):
    css += (ORTAK / 'web' / 'eski.css').read_text(encoding='utf-8')
css += A.get('ekCss', '') + '\n'
sayfa_ayari = {k: A[k] for k in ('ad', 'simge', 'acik', 'kapali', 'eskiArayuz', 'modAnahtari', 'kapatYazisi') if k in A}
js = 'window.__uyg=' + json.dumps(sayfa_ayari, ensure_ascii=False) + ';\n' + (ORTAK / 'web' / 'kopru.js').read_text(encoding='utf-8')
ek = f'<style>\n{css}</style>\n<script>\n{js}</script>\n'
i = html.index('<style>') if '<style>' in html else html.index('</head>')
html = html[:i] + ek + html[i:]
yaz('web/index.html', html)

# ---- web/uygulama.json (yerel kabuk okur) ----
kabuk = {k: A[k] for k in ('ad', 'kimlik', 'linuxAd', 'simge', 'linuxSimge', 'httpOnek', 'acik', 'kapali', 'acikkenUstte') if k in A}
yaz('web/uygulama.json', json.dumps(kabuk, ensure_ascii=False, indent=2) + '\n')
fontlar = CIKTI / 'web' / 'fonts'
fontlar.mkdir(parents=True, exist_ok=True)
for f in (ORTAK / 'web' / 'fonts').iterdir():
    shutil.copy(f, fontlar / f.name)

# ---- Mac ve Linux kabuklari, kurulum betikleri ----
(CIKTI / 'mac').mkdir(exist_ok=True); (CIKTI / 'linux').mkdir(exist_ok=True)
shutil.copy(ORTAK / 'mac' / 'Widget.swift', CIKTI / 'mac' / 'Widget.swift')
shutil.copy(ORTAK / 'linux' / 'widget.py', CIKTI / 'linux' / (A['linuxAd'] + '.py'))
(CIKTI / 'linux' / (A['linuxAd'] + '.py')).chmod(0o755)
for ad in ('mac/kur.sh', 'mac/kaldir.sh', 'linux/kur.sh', 'linux/kaldir.sh'):
    yaz(ad, doldur((ORTAK / 'sablon' / ad.replace('/', '-')).read_text(encoding='utf-8')), calistir=True)
yaz('test/konum.swift', (ORTAK / 'sablon' / 'konum.swift').read_text(encoding='utf-8'))
yaz('test/calistir.sh', (ORTAK / 'sablon' / 'calistir.sh').read_text(encoding='utf-8'), calistir=True)
yaz('test/adimlar.txt', '\n'.join(A.get('test', ['bekle 10', 'foto 1-acilis'])) + '\n')
yaz('README.md', doldur((ORTAK / 'sablon' / 'README.md').read_text(encoding='utf-8')).replace('{{ozellikler}}', '\n'.join('- ' + x for x in A.get('ozellikler', []))))
depo = CIKTI.parent
if (depo / '.git').exists():
    yaz('../.github/workflows/mac-test.yml', doldur((ORTAK / 'sablon' / 'mac-test.yml').read_text(encoding='utf-8')))

# ---- kaynak: bir sonraki uretim icin ----
k = CIKTI / 'kaynak'
k.mkdir(exist_ok=True)
shutil.copy(ayar_yolu, k / 'widget.json')
if kaynak.parent != k:
    shutil.copy(kaynak, k / kaynak.name)
o = k / 'ortak'
if o.resolve() != ORTAK:
    shutil.rmtree(o, ignore_errors=True)
    shutil.copytree(ORTAK, o, ignore=shutil.ignore_patterns('fonts', '__pycache__', 'widgetlar'))
print('uretildi:', CIKTI)
