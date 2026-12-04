# Ders Defteri 🎀

Masaüstünün sağ üstünde duran, minik pembe bir ders defteri. Moodle takviminden ödevleri ve teslim tarihlerini çeker, her ders için çizgili bir not sayfası tutar.

## İçindekiler

- `rainmeter/DersDefteri/`: Rainmeter skin'i (Windows masaüstü widget'ı)
  - Yaklaşan teslimler için geri sayım kartları, ders listesi, Fikir ver düğmesi
  - Her derse özel beyaz, çizgili not sayfası (yaz, Enter, işaretle, sil)
  - Ayarlar: Moodle eşitleme, bağlantıyı değiştirme, sallanmayı aç/kapa
- `tools/`: skin'i üreten betik (`build2.py`) ve Lua kodu
- `claude-artifact/`: defterin ilk Claude sürümü (HTML)

## Kurulum

1. [Rainmeter](https://www.rainmeter.net/)'ı kur.
2. `rainmeter/DersDefteri` klasörünü `Belgeler\Rainmeter\Skins\` içine kopyala.
3. `@Resources/Variables.inc` dosyasındaki `MoodleURL=` satırına kendi Moodle takvim bağlantını yapıştır.
4. Rainmeter'da **Refresh all** de ve `DersDefteri.ini`'yi yükle.

> Moodle takvim bağlantısı kişisel bir anahtar içerir. Bu depoya koyma ve kimseyle paylaşma.

## Fontlar

Nunito ve Cormorant Garamond, SIL Open Font License 1.1 ile dağıtılır.
