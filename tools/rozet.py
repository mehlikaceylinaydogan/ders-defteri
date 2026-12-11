# Sade (Grafit) baslik rozeti: koyu kare zemin ustunde vurgu renginde ince cizgili simge.
# Web surumundeki .ph::before ile ayni cizim. cairosvg gerekir (pip install cairosvg).
import io
import cairosvg
from PIL import Image

GLYPH = {
    'pano': "<rect x='5' y='4.5' width='14' height='16' rx='2.5'/><path d='M9 4.5V3.5h6v1'/><path d='m8.5 10 1.3 1.3 2.4-2.6M14 10.2h2M8.5 15.2l1.3 1.3 2.4-2.6M14 15.4h2'/>",
    'takvim': "<rect x='4' y='5.5' width='16' height='14.5' rx='2.5'/><path d='M4 10h16M8.5 3.5v4M15.5 3.5v4'/><circle cx='12' cy='15' r='1.2' fill='{c}' stroke='none'/>",
    'defter': "<path d='M6 4.5h11.5a1.5 1.5 0 0 1 1.5 1.5v12.5a1.5 1.5 0 0 1-1.5 1.5H6z'/><path d='M6 4.5A1.5 1.5 0 0 0 4.5 6v12.5A1.5 1.5 0 0 0 6 20M10 9h5.5M10 12.5h3.5'/>",
    'not': "<path d='M5 5.5A1.5 1.5 0 0 1 6.5 4h11A1.5 1.5 0 0 1 19 5.5V14l-6 6H6.5A1.5 1.5 0 0 1 5 18.5z'/><path d='M19 14h-4.5a1.5 1.5 0 0 0-1.5 1.5V20M8.5 9h7M8.5 12.5h4'/>",
}


def rozet(ad, renk, boyut=28, zemin='26292e'):
    """ad: GLYPH anahtari, renk: 'rrggbb'. boyut x boyut px PNG (PIL Image)."""
    c = '#' + renk.lstrip('#')
    g = GLYPH[ad].replace('{c}', c)
    svg = (f"<svg xmlns='http://www.w3.org/2000/svg' width='112' height='112' viewBox='0 0 28 28'>"
           f"<rect x='0' y='0' width='28' height='28' rx='8' fill='#{zemin}'/>"
           f"<g transform='translate(5 5) scale(.75)' fill='none' stroke='{c}' stroke-width='1.8' stroke-linecap='round' stroke-linejoin='round'>{g}</g></svg>")
    im = Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg.encode()))).convert('RGBA')
    return im.resize((boyut, boyut), Image.LANCZOS)
