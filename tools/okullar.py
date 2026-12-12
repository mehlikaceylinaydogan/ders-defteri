"""Ders Defteri'ndeki "Okulun" listesi: tek kaynak burası.

Her okul: kimlik (yalnızca a-z), görünen ad, sistem, takvim sayfası (boşsa düğme gizlenir)
ve öğrenciye Ayarlar'da gösterilen adım adım tarif (en çok 3 kısa satır). Yeni okul eklemek
için listeye bir satır ekle, sonra:

    python3 tools/okullar.py      # Mac/Linux kaynağındaki listeyi günceller
    python3 tools/build2.py       # Windows (Rainmeter) paketini yeniden üretir

Defter sayfayı kendiliğinden açmaz; "Takvimi aç" düğmesi isteğe bağlıdır.
"""
import json, pathlib, re


def moodle(site):
    """Moodle okullarında bağlantı her yerde aynı yoldan alınır."""
    return ([f"{site} › Takvim › Takvimi dışa aktar",
             "Takvim URL'sini al de, bağlantıyı kopyala",
             "Burada Bağlantıyı değiştir'e yapıştır"],
            [f"{site} › Calendar › Export calendar",
             "Tap Get calendar URL and copy the link",
             "Paste it here with Change link"])


# okul seçilmemişken gösterilen tarif (eski Moodle tarifi)
VARSAYILAN = moodle("Moodle")

OKULLAR = [
    # kimlik, ad, sistem, takvim sayfası, (adımlar tr, adımlar en)
    ('odtu', 'ODTÜ', 'ODTÜClass (Moodle)', 'https://odtuclass.metu.edu.tr/calendar/export.php', moodle('odtuclass.metu.edu.tr')),
    ('bogazici', 'Boğaziçi', 'Moodle', 'https://moodle.bogazici.edu.tr/calendar/export.php', moodle('moodle.bogazici.edu.tr')),
    ('bilkent', 'Bilkent', 'Moodle', 'https://moodle.bilkent.edu.tr/calendar/export.php', moodle('moodle.bilkent.edu.tr')),
    ('hacettepe', 'Hacettepe', 'HADİ (Moodle)', 'https://hadi.hacettepe.edu.tr/calendar/export.php', moodle('hadi.hacettepe.edu.tr')),
    ('koc', 'Koç', 'Learn Hub (Moodle)', 'https://learn.hub.ku.edu.tr/calendar/export.php', moodle('learn.hub.ku.edu.tr')),
    ('sabanci', 'Sabancı', 'SUCourse+ (Moodle)', 'https://sucourse.sabanciuniv.edu/plus/calendar/export.php', moodle('SUCourse+')),
    ('ankara', 'Ankara', 'ANKUZEM (Moodle)', 'https://ankuzem.ankara.edu.tr/oys/calendar/export.php', moodle('ankuzem.ankara.edu.tr/oys')),
    # YTÜ: online.yildiz.edu.tr "Eğitim Yönetim Sistemi" (Moodle değil); takvim bağlantısı verip vermediği doğrulanamadı
    ('ytu', 'YTÜ', 'Eğitim Yönetim Sistemi', 'https://online.yildiz.edu.tr/',
     (["online.yildiz.edu.tr › Takvim › iCal / Dışa aktar",
       "Bağlantıyı kopyala, Bağlantıyı değiştir'e yapıştır",
       "Bağlantı yoksa derslerini + Ders ekle ile ekle"],
      ["online.yildiz.edu.tr › Calendar › iCal / Export",
       "Copy it and paste it with Change link",
       "No link? Add your courses with + Add course"])),
    ('itu', 'İTÜ', 'Ninova', '',
     (["Ninova takvim bağlantısı vermiyor",
       "Derslerini aşağıdaki + Ders ekle ile ekle",
       "Ödevlerini dersin not sayfasına yaz"],
      ["Ninova has no calendar link",
       "Add your courses below with + Add course",
       "Write homework on the course's notes page"])),
    ('diger', 'Diğer', 'iCal', '',
     (["Okulunun ders sitesi › Takvim › Dışa aktar (iCal)",
       "Takvim bağlantısını kopyala",
       "Burada Bağlantıyı değiştir'e yapıştır"],
      ["Your school's course site › Calendar › Export (iCal)",
       "Copy the calendar link",
       "Paste it here with Change link"])),
]


def lua_str(s):
    return "'" + s.replace('\\', '\\\\').replace("'", "\\'") + "'"


def lua_steps(steps):
    return '{' + ', '.join(lua_str(x) for x in steps) + '}'


def lua_table():
    """Rainmeter betiğine gömülen tablo (build2.py kullanır)."""
    rows = [f"  {{id={lua_str(k)}, name={lua_str(a)}, sys={lua_str(s)}, url={lua_str(u)}, tr={lua_steps(t)}, en={lua_steps(e)}}},"
            for k, a, s, u, (t, e) in OKULLAR]
    return ('UNIS = {\n' + '\n'.join(rows) + '\n}\n'
            f'UNI_NONE = {{tr={lua_steps(VARSAYILAN[0])}, en={lua_steps(VARSAYILAN[1])}}}')


def js_array():
    return json.dumps([{'id': k, 'ad': a, 'sistem': s, 'url': u, 'adimlar': t} for k, a, s, u, (t, e) in OKULLAR],
                      ensure_ascii=False, separators=(',', ':'))


if __name__ == '__main__':
    yol = pathlib.Path(__file__).resolve().parent.parent / 'mac-linux' / 'kaynak' / 'ders.html'
    html = yol.read_text(encoding='utf-8')
    yeni, n = re.subn(r'const UNIS=/\*@okullar\*/.*?/\*@\*/;', lambda _: 'const UNIS=/*@okullar*/' + js_array() + '/*@*/;', html, flags=re.S)
    assert n == 1, 'ders.html içinde UNIS satırı bulunamadı'
    yol.write_text(yeni, encoding='utf-8')
    print('ok', len(OKULLAR), 'okul')
