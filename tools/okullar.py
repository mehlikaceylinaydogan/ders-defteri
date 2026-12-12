"""Ders Defteri'ndeki "Okulun" listesi: tek kaynak burası.

Her okul: kimlik (yalnızca a-z), görünen ad, sistem, takvim sayfası (boşsa düğme gizlenir)
ve öğrenciye Ayarlar'da gösterilen adım adım tarif (en çok 4 kısa satır). Yeni okul eklemek
için listeye bir satır ekle, sonra:

    python3 tools/okullar.py      # Mac/Linux kaynağındaki listeyi günceller
    python3 tools/build2.py       # Windows (Rainmeter) paketini yeniden üretir

Defter sayfayı kendiliğinden açmaz; "Takvimi aç" düğmesi isteğe bağlıdır.
"""
import json, pathlib, re


def moodle(site):
    """Moodle okullarında bağlantı her yerde aynı yoldan alınır."""
    return ([f"{site} › Takvim sayfasını aç",
             "En alttaki Takvimi dışa aktar'a bas",
             "Takvim URL'sini al de, bağlantıyı kopyala",
             "Burada Bağlantıyı değiştir'e yapıştır"],
            [f"{site} › open the Calendar page",
             "Tap Export calendar at the bottom",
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
    ('ytu', 'YTÜ', 'Online Kampüs', 'https://onlinekampus.yildiz.edu.tr/',
     (["Online Kampüs › Takvim sayfasını aç",
       "iCal ya da Dışa aktar bağlantısını kopyala",
       "Burada Bağlantıyı değiştir'e yapıştır",
       "Bağlantı yoksa derslerini + Ders ekle ile ekle"],
      ["Online Kampüs › open the Calendar page",
       "Copy the iCal or Export link",
       "Paste it here with Change link",
       "No link? Add your courses with + Add course"])),
    ('itu', 'İTÜ', 'Ninova', '',
     (["Ninova takvim bağlantısı vermiyor",
       "Derslerini aşağıdaki + Ders ekle ile ekle",
       "Ödevlerini dersin not sayfasına yaz"],
      ["Ninova has no calendar link",
       "Add your courses below with + Add course",
       "Write homework on the course's notes page"])),
    ('diger', 'Diğer', 'iCal', '',
     (["Okulunun ders sitesinde Takvim'i aç",
       "Dışa aktar / iCal / .ics bağlantısını bul",
       "Bağlantıyı kopyala",
       "Burada Bağlantıyı değiştir'e yapıştır"],
      ["Open the Calendar on your school's course site",
       "Find the Export / iCal / .ics link",
       "Copy the link",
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
