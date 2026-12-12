"""Ders Defteri'ndeki "Okulun" listesi: tek kaynak burası.

Her okul: kimlik (yalnızca a-z), görünen ad, sistem, takvim sayfası (boşsa takvim bağlantısı yok)
ve öğrenciye gösterilen kısa tarif. Yeni okul eklemek için listeye bir satır ekle, sonra:

    python3 tools/okullar.py      # Mac/Linux kaynağındaki listeyi günceller
    python3 tools/build2.py       # Windows (Rainmeter) paketini yeniden üretir

Moodle okullarında takvim sayfası <site>/calendar/export.php olur.
"""
import json, pathlib, re

MOODLE_TR = "Takvimi aç'a dokun, açılan sayfada 'Takvim URL'sini al' de, bağlantıyı kopyala ve Bağlantıyı değiştir'e yapıştır."
MOODLE_EN = "Tap Open calendar, then 'Get calendar URL' on that page, copy the link and paste it into Change link."

OKULLAR = [
    # kimlik, ad, sistem, takvim sayfası, tarif (tr), tarif (en)
    ('odtu', 'ODTÜ', 'ODTÜClass (Moodle)', 'https://odtuclass.metu.edu.tr/calendar/export.php', MOODLE_TR, MOODLE_EN),
    ('bogazici', 'Boğaziçi', 'Moodle', 'https://moodle.bogazici.edu.tr/calendar/export.php', MOODLE_TR, MOODLE_EN),
    ('bilkent', 'Bilkent', 'Moodle', 'https://moodle.bilkent.edu.tr/calendar/export.php', MOODLE_TR, MOODLE_EN),
    ('hacettepe', 'Hacettepe', 'HADİ (Moodle)', 'https://hadi.hacettepe.edu.tr/calendar/export.php', MOODLE_TR, MOODLE_EN),
    ('koc', 'Koç', 'Learn Hub (Moodle)', 'https://learn.hub.ku.edu.tr/calendar/export.php', MOODLE_TR, MOODLE_EN),
    ('sabanci', 'Sabancı', 'SUCourse+ (Moodle)', 'https://sucourse.sabanciuniv.edu/plus/calendar/export.php', MOODLE_TR, MOODLE_EN),
    ('ankara', 'Ankara', 'ANKUZEM (Moodle)', 'https://ankuzem.ankara.edu.tr/oys/calendar/export.php', MOODLE_TR, MOODLE_EN),
    ('ytu', 'YTÜ', 'Online Kampüs', 'https://onlinekampus.yildiz.edu.tr/',
     "Online Kampüs'ün takviminde iCal / dışa aktar bağlantısı varsa kopyala, Bağlantıyı değiştir'e yapıştır.",
     "If the Online Kampüs calendar has an iCal / export link, copy it and paste it into Change link."),
    ('itu', 'İTÜ', 'Ninova', '',
     "Ninova takvim bağlantısı vermiyor: derslerini + Ders ekle ile ekle, ödevleri dersin not sayfasına yaz.",
     "Ninova has no calendar link: add your courses with + Add course and note homework on the course page."),
    ('diger', 'Diğer', 'iCal', '',
     "Okulunun ders sitesinde Takvim > Dışa aktar (iCal) bağlantısını kopyala, Bağlantıyı değiştir'e yapıştır.",
     "Copy the Calendar > Export (iCal) link from your school's course site and paste it into Change link."),
]


def lua_str(s):
    return "'" + s.replace('\\', '\\\\').replace("'", "\\'") + "'"


def lua_table():
    """Rainmeter betiğine gömülen tablo (build2.py kullanır)."""
    rows = [f"  {{id={lua_str(k)}, name={lua_str(a)}, sys={lua_str(s)}, url={lua_str(u)}, tr={lua_str(t)}, en={lua_str(e)}}},"
            for k, a, s, u, t, e in OKULLAR]
    return 'UNIS = {\n' + '\n'.join(rows) + '\n}'


def js_array():
    return json.dumps([{'id': k, 'ad': a, 'sistem': s, 'url': u, 'tarif': t} for k, a, s, u, t, e in OKULLAR],
                      ensure_ascii=False, separators=(',', ':'))


if __name__ == '__main__':
    yol = pathlib.Path(__file__).resolve().parent.parent / 'mac-linux' / 'kaynak' / 'ders.html'
    html = yol.read_text(encoding='utf-8')
    yeni, n = re.subn(r'const UNIS=/\*@okullar\*/.*?/\*@\*/;', lambda _: 'const UNIS=/*@okullar*/' + js_array() + '/*@*/;', html, flags=re.S)
    assert n == 1, 'ders.html içinde UNIS satırı bulunamadı'
    yol.write_text(yeni, encoding='utf-8')
    print('ok', len(OKULLAR), 'okul')
