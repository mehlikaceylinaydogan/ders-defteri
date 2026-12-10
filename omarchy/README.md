# Ders Defteri · Omarchy

Defter, Omarchy barının sağ köşesinde. Yaklaşan teslim sayısı defterin
üstünde; tıklayınca defter açılır: geri sayım kartları, dersler, ders sayfası,
notlar ve Moodle takvimi. Beş renk teması, Türkçe/English arayüz ve isteğe
bağlı Moodle anahtarıyla "teslim ettiklerin kendiliğinden kalksın".

## Kurulum

```sh
./install.sh                      # ~/.config/omarchy/plugins/semihmutlu.ders-defteri
omarchy plugin enable semihmutlu.ders-defteri
omarchy restart shell
```

Omarchy eklentileri kendi klasöründe gerçek dosya ister (sembolik bağ kabul
etmiyor), bu yüzden repo kaynak kalıyor, `install.sh` tek yönlü kopyalıyor.
QML'de bir değişiklik yaptıysan `./install.sh` komutunu tekrar çalıştır.

## Nerede ne var

| Dosya | İşi |
| --- | --- |
| `../core/dd.py` | Tek doğruluk kaynağı: durum dosyası, Moodle ICS ayrıştırma, tüm yazma işlemleri |
| `Model.js` | Saf ES5 kurallar: kalan süre, aciliyet, sıralama, rozet, renk paletleri, TR/EN sözlüğü |
| `NotebookBody.qml` | Kapak, sayfa, halkalar, fiyonk, kalp, rozet; sallanma animasyonu |
| `NotebookPage.qml` | Defterin içi: ana sayfa, ders sayfası, ayarlar. Sadece gösterir, `signal` yollar |
| `Panel.qml` | Durumu `FileView` ile okur, `dd.py` komutlarını `Process` ile çalıştırır |
| `BarWidget.qml` | Bardaki küçük defter; tıklayınca paneli açar |
| `test/` | `node --test`, `node test/render.js`, `node test/render.js --panel` |

## Tema, dil, Moodle anahtarı

Ayarlar sayfasında üçü de var; hepsi `core/dd.py set` ile de yazılır.

| Ne | Değerler | Varsayılan |
| --- | --- | --- |
| Tema | `pembe`, `mavi`, `yesil`, `sari`, `lila` — Rainmeter sürümünün aynı paletleri | `pembe` |
| Dil | `tr`, `en` | `tr` |
| Moodle anahtarı | Moodle → Tercihler → Güvenlik anahtarları → *Moodle mobile web service* | boş |

Takvim bağlantısı bir ödevin teslim edilip edilmediğini söylemez. Anahtar
verilirse `dd.py sync` ayrıca `core_calendar_get_action_events_by_timesort`
çağırır: dashboard zaman çizelgesinde artık görünmeyen (ama bir zamanlar
görünen) ödev "teslim edildi" olur — kartlardan ve rozetten kalkar, ders
sayfasında `teslim edildi ✓` olarak durur. Anahtar Moodle tarafından
reddedilirse sebep ayarlarda yazar; anahtar değişince eski cevap unutulur.
Bu anahtar da şifre gibidir, kimseyle paylaşma.

## Durum dosyası

`$XDG_STATE_HOME/omarchy/ders-defteri/state.json`
(varsayılan `~/.local/state/omarchy/ders-defteri/state.json`).

Şema tek: `settings` (Moodle adresi ve anahtarı, sallanma, ölçek, tema, dil),
`courses` (`topics[].items[]` içinde not ve görevler), `moodle` (takvimden gelen
teslimler, yapıldı işaretleri, `act`/`actFrom`/`actTo`/`seen` zaman çizelgesi
cevabı, `keyError`). macOS ve Windows sürümleri aynı dosyayı ve aynı
`core/dd.py` komutlarını kullanacak; QML hiçbir zaman dosyayı kendi yazmıyor.
`actTo: 0` "üst sınır yok" demek; çizelge 50 kayıtla kesildiyse böyle yazılır.

İlk kurulum boş gelir: ders listesi Moodle takviminden ya da `+ Ders ekle` ile
oluşur, kimsenin programı önceden yazılmaz. Takvimde olmayan bir dersi ders
sayfasındaki `Dersi sil` (iki dokunuş) kaldırır; takvimde hâlâ etkinliği olan
ders bir sonraki eşitlemede geri gelir.

```sh
core/dd.py path                 # durum dosyası (yoksa oluşturur)
core/dd.py state                # tüm durum, JSON
core/dd.py sync                 # Moodle takvimini (+ anahtar varsa çizelgeyi) çek
core/dd.py set moodleUrl URL
core/dd.py set moodleKey KEY
core/dd.py set theme mavi
core/dd.py set lang en
core/dd.py item add --course ID --kind note --text "..."
core/dd.py item toggle --course ID --item ID
core/dd.py course add --name "CET 401.01"
core/dd.py course remove --id ID
core/dd.py md toggle --uid UID
```

Moodle hataları kısa kod olarak saklanır (`noUrl`, `badLink`, `oldLink`,
`noAnswer`, `error`, `keyRejected`); cümleyi `Model.js` seçilen dilde yazar, yani
durum dosyası dilsiz kalır. `&amp;` ile yapıştırılan bağlantı kaydederken
düzeltilir, anahtardaki boşluk ve satır sonları atılır.

## Kontroller

```sh
python3 -m unittest discover -s core -v     # CLI sözleşmesi
node --test omarchy/test/model.test.js      # kurallar, temalar, TR/EN
node omarchy/test/render.js                 # defter çizimi -> omarchy/preview.png
node omarchy/test/render.js --panel         # üç görünüm -> omarchy/preview-panel.png
omarchy plugin validate omarchy
```

`render.js` varsayılan olarak pembe/Türkçe çizer; başka tema ya da dil
denemek için `DD_THEME=mavi DD_LANG=en DD_OUT=/tmp/defter.png` ver.
