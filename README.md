<div align="center">

# 🎀 Ders Defteri

**Moodle ödevlerini, teslim tarihlerini ve ders notlarını masaüstünde bir arada tutan minik pembe defter**
*Windows, Mac ve Linux için · 🌍 Uygulamada dil seçeneği var: Türkçe ya da İngilizce (Ayarlar › Dil; Windows, Mac ve Linux'ta)*<br>
*📚 [Masaüstü Defterleri](#-masaüstü-defterleri-ailesi) ailesinden*

</div>

| 🪟 Windows | 🍎 Mac | 🐧 Linux |
|:-:|:-:|:-:|
| <img src="docs/onizleme.png" width="250" alt="Windows"> | <img src="mac-linux/onizleme-mac.png" width="250" alt="Mac"> | <img src="mac-linux/onizleme-linux.png" width="250" alt="Linux"> |
| **[⬇️ DersDefteri.rmskin](https://github.com/mehlikaceylinaydogan/ders-defteri/releases/latest/download/DersDefteri.rmskin)** | **[Kurulum ↓](#-mace-kurulum)** | **[Kurulum ↓](#-linuxa-kurulum)** |

## 🎨 Görünüm: Pastel ya da Sade, Açık ya da Koyu

<img src="docs/gorunumler.png" alt="Pastel açık, Pastel koyu, Sade açık, Sade koyu">

- **Pastel:** el yazısı başlık, yumuşak pastel renkler, süslü simgeler.
- **Sade (Grafit):** antrasit başlık, düz çizgiler, tek bir canlı vurgu rengi (limon, turkuaz, nane, kehribar ya da mor).
- İkisinin de **Açık** ve **Koyu** modu var: **Ayarlar** sayfasındaki **Tasarım** ve **Mod** satırlarından değiştirirsin; Windows'ta da Mac/Linux'ta da aynı.
- Derslerin ve notların ve diğer ayarların değişmez, yalnızca görünüm değişir.

---

## 🪟 Windows'a kurulum (2 adım)

1. Önce ücretsiz [Rainmeter](https://www.rainmeter.net/)'ı kur. Kurulumda **Launch Rainmeter on startup** kutusu işaretli kalsın, böylece defter bilgisayar her açıldığında kendiliğinden gelir.
2. Yukarıdaki dosyayı indir, çift tıkla ve **Install**'a bas. Defter sağ üstte belirir.

**Yenilikler (v2.1):** ✓ ödevleri "yaptım" diye işaretleme · 🎨 renk seçimi · 🌍 Türkçe / İngilizce · ➕ Ayarlar'dan ders ekleme ve kaldırma

## 🍎 Mac'e kurulum

Ek bir widget programı gerekmez; Ders Defteri kendi küçük uygulamasıyla masaüstünde durur, Windows'taki gibi görünür ve ekranda aynı oranda yer kaplar.

1. **[⬇️ DersDefteri-Mac-Linux.zip](https://github.com/mehlikaceylinaydogan/ders-defteri/releases/latest/download/DersDefteri-Mac-Linux.zip)** dosyasını indir ve çift tıkla. Açılan klasörde **mac-linux** klasörü var.
2. **Terminal**'i aç (Spotlight'ta ⌘ Boşluk, "Terminal" yaz).
3. `bash ` yaz (sonunda bir boşluk), Finder'dan **mac-linux/mac/kur.sh** dosyasını Terminal penceresine sürükle bırak, **Enter**'a bas.
4. İlk seferde Mac "geliştirici araçları" kurmak isteyebilir: **Yükle**'ye bas, bitince 3. adımı tekrarla.

Menü çubuğunda 🎀 simgesi çıkar: oradan açıp küçültebilir, "Bilgisayar açılınca başlasın"ı açıp kapatabilirsin. Kaldırmak için: `bash mac-linux/mac/kaldir.sh`

## 🐧 Linux'a kurulum

1. **[⬇️ DersDefteri-Mac-Linux.zip](https://github.com/mehlikaceylinaydogan/ders-defteri/releases/latest/download/DersDefteri-Mac-Linux.zip)** dosyasını indir ve aç (ya da depoyu `git clone` ile al).
2. Klasörde terminal aç: `bash mac-linux/linux/kur.sh`

Gerekli paketleri kendisi kurar (Ubuntu, Debian, Mint, Pop!_OS, Fedora, Arch, openSUSE). Kaldırmak için: `bash mac-linux/linux/kaldir.sh`

> Mac ve Linux sürümü defterin Claude sürümünü temel alır: Moodle eşitleme, ders notları ve ödev işaretleme var. Dil seçimi (Türkçe / English) her üç sistemde var; renk seçimi şimdilik yalnızca Windows'ta. Ayrıntılar: [mac-linux/README.md](mac-linux/README.md)

## 📝 Kullanım

İlk açılışta defterdeki **Ayarlar → Okulun** kısmından okulunu seç. Defter o okulda takvim bağlantısını nasıl alacağını adım adım yazar (istersen **Takvimi aç** ile sayfaya gidersin); çıkan bağlantıyı **Bağlantıyı değiştir** ile yapıştır (Moodle → Takvim → Takvimi dışa aktar → Takvim URL'sini al).

**Hangi okullar?** Listede ODTÜ, Boğaziçi, Bilkent, Hacettepe, Koç, Sabancı, Ankara (hepsi Moodle), YTÜ ve İTÜ var. Okulun yoksa **Diğer**'i seç: Moodle, Canvas, Blackboard gibi takvim (iCal) bağlantısı veren her sistem çalışır. İTÜ'nün Ninova'sı takvim bağlantısı vermediği için orada derslerini **+ Ders ekle** ile kendin eklersin. Yeni okul eklemek için [tools/okullar.py](tools/okullar.py)'a bir satır yeterli. Derslerin Moodle'dan kendiliğinden gelir. İlk eşitleme Moodle'ın hızına göre 1 dakikayı bulabilir; bu sırada defterin üstünde **…** görünür. Moodle yanıt vermezse defter kendisi tekrar dener.

Moodle'ın takvim bağlantısı ders listesini göndermez, bu yüzden yaklaşan ödevi olmayan dersler kendiliğinden gelmez. Onları ana sayfada **Derslerim**'in sağındaki ya da **Ayarlar**'daki **+ Ders ekle** ile kendin ekleyebilirsin (örnek: `MATH 101 - Calculus`). Bir dersi kaldırmak için yanındaki **×** işaretine dokun. Eklediğin dersler ve notların defteri yeniden kursan da silinmez.

**Ödevi yaptın mı?** Yaklaşan kartlarındaki küçük **✓** yuvarlağına dokun, ödev listeden kalkar. Geri almak için dersin sayfasındaki ödevin yanındaki **♥** işaretine dokunman yeterli.

**Teslim ettiğin ödevler kendiliğinden kalksın (isteğe bağlı):** Moodle'ın takvim bağlantısı ödevi teslim edip etmediğini söylemez, bu yüzden defter bunu Moodle'ın kendi anahtarıyla öğrenir:
1. Moodle'da sağ üstte adına tıkla › **Tercihler** › **Güvenlik anahtarları** (Preferences › Security keys).
2. **Moodle mobile web service** satırındaki anahtarı kopyala.
3. Defterde **Ayarlar › Anahtar**'a yapıştır ve Enter'a bas.

Bundan sonra Moodle'da teslim ettiğin ödev, dashboard'dan kalktığı gibi defterden de kalkar (en geç 15 dakika içinde, ya da **Şimdi eşitle** ile hemen). Bu anahtar da şifre gibidir: kimseyle paylaşma. O sayfada mobil servis anahtarı yoksa okulun bu özelliği kapatmıştır; o zaman ✓ ile elle işaretlemeye devam edebilirsin.

**Dil:** Ayarlar → Dil kısmından Türkçe ya da İngilizce seçebilirsin.

**Renk:** Ayarlar → Renk kısmından pembe, mavi, yeşil, sarı ya da lila seçebilirsin. Seçtiğin renk yeniden kurulumda da kalır.

## 📚 Masaüstü Defterleri ailesi

Bu uygulama **Masaüstü Defterleri** ailesinden. Dördü aynı Pastel ve Sade tasarımı paylaşır, Windows, Mac ve Linux'ta çalışır ve masaüstünde yan yana bir set gibi durur.

| | Uygulama | Ne işe yarar? |
|:-:|---|---|
| 🎀 | **Ders Defteri** (bu sayfa) | Moodle ödevleri, teslim tarihleri ve ders notları |
| 📅 | [Takvim Defteri](https://github.com/mehlikaceylinaydogan/takvim-defteri) | Google ya da Apple Takvim'e tek tıkla etkinlik ekleme |
| ✅ | [Alışkanlık Defteri](https://github.com/mehlikaceylinaydogan/aliskanlik-defteri) | Alışkanlık takibi, seri ve 21 gün hedefi |
| 📝 | [Not Kâğıdı](https://github.com/mehlikaceylinaydogan/yapiskan-not) | Masaüstünde duran pastel renkli yapışkan not kâğıdı |

## 📁 İçindekiler

- 🪟 `rainmeter/DersDefteri/`: Rainmeter skin'i (Windows masaüstü widget'ı)
  - Yaklaşan teslimler için geri sayım kartları, ders listesi, Fikir ver düğmesi
  - Her derse özel beyaz, çizgili not sayfası (yaz, Enter, işaretle, sil)
  - Ayarlar: Moodle eşitleme, bağlantıyı değiştirme, ders ekleme/kaldırma, sallanmayı aç/kapa, renk ve dil seçimi
- `tools/`: skin'i üreten betik (`build2.py`) ve Lua kodu
- `claude-artifact/`: defterin ilk Claude sürümü (HTML)
- `mac-linux/`: Mac ve Linux sürümü
  - `mac/`: Mac uygulaması (Swift) ve kurulum betiği
  - `linux/`: Linux uygulaması (GTK) ve kurulum betiği
  - `web/`: defterin arayüzü (iki platformda ortak)
  - `test/`, `docs/mac-test/`: GitHub'ın Mac sunucusundaki otomatik deneme ve ekran görüntüleri

## 🪟 Windows: elle kurulum

1. [Rainmeter](https://www.rainmeter.net/)'ı kur.
2. `rainmeter/DersDefteri` klasörünü `Belgeler\Rainmeter\Skins\` içine kopyala.
3. `@Resources/Variables.inc` dosyasındaki `MoodleURL=` satırına kendi Moodle takvim bağlantını yapıştır.
4. Rainmeter'da **Refresh all** de ve `DersDefteri.ini`'yi yükle.

> Moodle takvim bağlantısı kişisel bir anahtar içerir. Bu depoya koyma ve kimseyle paylaşma.

## Fontlar

Nunito ve Cormorant Garamond, SIL Open Font License 1.1 ile dağıtılır.

## Sorun çıkarsa / kaldırma

- **Bilgisayarı yeniden başlatınca defter gelmiyorsa:** Rainmeter Windows'la birlikte açılmıyordur. Windows Ayarlar → Uygulamalar → Başlangıç'ta **Rainmeter**'ı **Açık** yap. Hemen geri getirmek için Başlat menüsünden **Rainmeter**'ı aç; defter ve bilgilerin olduğu gibi geri gelir.
- **Widget bulanık görünüyorsa (ekran ölçeği %125, %150 gibiyse):** Windows Rainmeter'ı resim gibi büyütüyordur. `C:\Program Files\Rainmeter\Rainmeter.exe` dosyasına sağ tıkla → **Özellikler** → **Uyumluluk** → **Yüksek DPI ayarlarını değiştir** → **Yüksek DPI ölçekleme davranışını geçersiz kıl**'ı işaretle ve **Uygulama**'yı seç. Rainmeter'ı kapatıp yeniden aç: widget keskinleşir, biraz da küçülür. Eski boyutuna getirmek için Ayarlar › Boyut'tan %125'i seç; widget o boyutta baştan çizilir, bulanıklaşmaz.
- **Rainmeter Setup'ta Finish'e basılamıyorsa:** Ctrl + Shift + Esc ile Görev Yöneticisi'ni aç, *Rainmeter Setup*'ı seç ve **Görevi sonlandır**'a bas. Rainmeter kurulmuş olur; Başlat menüsünden Rainmeter'ı aç, sonra .rmskin dosyasına çift tıkla.
- **Defter kurulum penceresi kapanmıyorsa:** Ctrl + Shift + Esc ile Görev Yöneticisi'ni aç, *Rainmeter Skin Installer*'ı (veya *Rainmeter Setup*'ı) seçip **Görevi sonlandır**'a bas. Defter kurulmuş olur; sağ alttaki Rainmeter damla simgesine sağ tıklayıp **Refresh all** de.
- **Rainmeter'ı kapatmak:** sağ alttaki saatin yanındaki (gerekirse ^ okunun içindeki) damla simgesine sağ tıkla → **Exit**.
- **Sadece defteri kaldırmak:** deftere sağ tıkla → **Unload skin**.
- **Rainmeter'ı tamamen silmek:** Windows Ayarlar → Uygulamalar → Rainmeter → Kaldır.

