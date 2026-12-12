# 🎀 Ders Defteri: Mac ve Linux

Windows'taki Ders Defteri'nin Mac ve Linux sürümü. Ek bir widget programı (Rainmeter, Übersicht, Conky) gerekmez: kendi küçük uygulaması olarak masaüstünde durur, görünüşü Windows'takiyle aynıdır ve ekranda aynı oranda yer kaplar.

<img src="onizleme-mac.png" width="480" alt="Mac'te Ders Defteri">

- Sağ üstte minik defter simgesi. Tıklayınca ders defteri açılır.
- Moodle takvim bağlantını yapıştır: ödevler ve teslim tarihleri kendiliğinden gelir, geri sayım kartlarında görünür.
- Her ders için not sayfası, ödevleri yaptım diye işaretleme.
- Simgeyi ya da açık panelin başlığını tutup sürükleyerek taşırsın; yeri hatırlanır.
- İki tasarım: **Pastel** (süslü, el yazısı başlıklı) ya da **Sade** (antrasit zemin, tek canlı vurgu rengi). İkisinde de **Açık / Koyu** mod. Ayarlardan seçilir; notların ve ayarların aynen kalır.
- **Dil:** Ayarlar › Dil kısmından Türkçe ya da English seçilir.

## 🍎 Mac'e kurulum (2 dakika)

1. Bu depoyu indir: yeşil **Code** düğmesi › **Download ZIP**, sonra ZIP'e çift tıkla.
2. **Terminal**'i aç (Spotlight'ta ⌘ Boşluk, "Terminal" yaz).
3. `bash ` yaz (sonunda bir boşluk), Finder'dan **mac-linux/mac** klasöründeki **kur.sh** dosyasını Terminal penceresine sürükle bırak, **Enter**'a bas.
4. İlk seferde Mac "geliştirici araçları" kurmak isteyebilir: **Yükle**'ye bas, bitince 3. adımı tekrarla.

Menü çubuğunda bir 🎀 simgesi çıkar: oradan açıp küçültebilir, sağ üst köşeye geri alabilir, "Bilgisayar açılınca başlasın"ı açıp kapatabilirsin.

> Neden Terminal? Uygulama senin Mac'inde derlendiği için Apple'ın "tanınmayan geliştirici" uyarısı hiç çıkmaz.

Kaldırmak için: `bash mac-linux/mac/kaldir.sh`

## 🐧 Linux'a kurulum (1 dakika)

1. Depoyu indir ve aç (ya da `git clone`).
2. Klasörde terminal aç ve şunu yaz: `bash mac-linux/linux/kur.sh`

Gerekli paketleri (GTK, WebKitGTK, bildirimler, emoji fontu) kendisi kurar; şifreni isteyebilir. Ubuntu, Debian, Mint, Pop!_OS, Fedora, Arch ve openSUSE'de çalışır. Bilgisayar açılınca kendiliğinden gelir, uygulamalar menüsünde **Ders Defteri** olarak durur.

<img src="onizleme-linux.png" width="420" alt="Linux'ta Ders Defteri">

Kaldırmak için: `bash mac-linux/linux/kaldir.sh`

**Bilmen iyi olur:** Saydam köşeler için masaüstünde "compositor" açık olmalı (GNOME, KDE, Cinnamon, XFCE'de varsayılan açık). Wayland oturumunda konumunu ayarlayabilmek için kendiliğinden XWayland ile açılır.

## 🛠️ Nasıl yapıldı?

```
web/            widget'ın kendisi (HTML) + fontlar
mac/            Widget.swift: çerçevesiz saydam pencere, menü çubuğu simgesi
linux/          GTK + WebKitGTK ile aynı pencere
kaynak/         widget.json, kaynak HTML ve ortak/uret.py: bu klasörü üretir
test/           GitHub'ın Mac sunucusundaki otomatik deneme
```

Widget'ın arayüzü tek bir HTML dosyası; Mac ve Linux uygulamaları onu çerçevesiz, saydam bir pencerede gösterir ve ekran boyutuna göre ölçekler. Verilerin yalnızca senin bilgisayarında durur.

Değişiklikten sonra yeniden üretmek için: `python3 mac-linux/kaynak/ortak/uret.py mac-linux/kaynak/widget.json mac-linux`
