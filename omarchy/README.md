# Ders Defteri · Omarchy

Pembe defter, Omarchy barının sağ köşesinde. Yaklaşan teslim sayısı defterin
üstünde; tıklayınca defter açılır: geri sayım kartları, dersler, ders sayfası,
notlar ve Moodle takvimi.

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
| `Model.js` | Saf ES5 kurallar: kalan süre, aciliyet, sıralama, rozet, biçimlendirme |
| `NotebookBody.qml` | Kapak, sayfa, halkalar, fiyonk, kalp, rozet; sallanma animasyonu |
| `NotebookPage.qml` | Defterin içi: ana sayfa, ders sayfası, ayarlar. Sadece gösterir, `signal` yollar |
| `Panel.qml` | Durumu `FileView` ile okur, `dd.py` komutlarını `Process` ile çalıştırır |
| `BarWidget.qml` | Bardaki küçük defter; tıklayınca paneli açar |
| `test/` | `node --test`, `node test/render.js`, `node test/render.js --panel` |

## Durum dosyası

`$XDG_STATE_HOME/omarchy/ders-defteri/state.json`
(varsayılan `~/.local/state/omarchy/ders-defteri/state.json`).

Şema tek: `settings` (Moodle adresi, sallanma, ölçek), `courses`
(`topics[].items[]` içinde not ve görevler), `moodle` (takvimden gelen
teslimler, yapıldı işaretleri). macOS ve Windows sürümleri aynı dosyayı ve aynı
`core/dd.py` komutlarını kullanacak; QML hiçbir zaman dosyayı kendi yazmıyor.

```sh
core/dd.py path                 # durum dosyası (yoksa oluşturur)
core/dd.py state                # tüm durum, JSON
core/dd.py sync                 # Moodle takvimini çek
core/dd.py set moodleUrl URL
core/dd.py item add --course ID --kind note --text "..."
core/dd.py item toggle --course ID --item ID
core/dd.py md toggle --uid UID
```

Moodle hata mesajları Rainmeter sürümüyle aynı: yanlış bağlantı, giriş sayfası
dönen eski bağlantı, bağlantı yok ve cevap yok ayrı ayrı söylenir. `&amp;` ile
yapıştırılan bağlantı kaydederken düzeltilir.

## Kontroller

```sh
python3 -m unittest discover -s core -v     # CLI sözleşmesi
node --test omarchy/test/model.test.js      # kurallar
node omarchy/test/render.js                 # defter çizimi -> omarchy/preview.png
node omarchy/test/render.js --panel         # üç görünüm -> omarchy/preview-panel.png
omarchy plugin validate omarchy
```
