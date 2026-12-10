# Ders Defteri 🎀

### ⬇️ [Tek tıkla indir: DersDefteri.rmskin](https://github.com/mehlikaceylinaydogan/ders-defteri/raw/main/DersDefteri.rmskin)

**Yenilikler (v2.1):**
- ✓ Ödevleri "yaptım" diye işaretleme
- 🎨 Renk seçimi: pembe, mavi, yeşil, sarı, lila
- 🌍 Dil seçimi: Türkçe / English
- ➕ Ayarlar'dan ders ekleme ve kaldırma

**Kurulum (2 adım):**
1. Önce ücretsiz [Rainmeter](https://www.rainmeter.net/)'ı kur. Kurulumda **Launch Rainmeter on startup** kutusu işaretli kalsın, böylece defter bilgisayar her açıldığında kendiliğinden gelir.
2. Yukarıdaki dosyayı indir, çift tıkla ve **Install**'a bas. Defter sağ üstte belirir.

İlk açılışta defterdeki **Ayarlar → Bağlantıyı değiştir** ile kendi Moodle takvim bağlantını yapıştır (Moodle → Takvim → Takvimi dışa aktar → Takvim URL'sini al). Derslerin Moodle'dan kendiliğinden gelir. İlk eşitleme Moodle'ın hızına göre 1 dakikayı bulabilir; bu sırada defterin üstünde **…** görünür. Moodle yanıt vermezse defter kendisi tekrar dener.

Moodle'da yaklaşan ödevi olmayan dersler listede görünmeyebilir. Onları **Ayarlar → + Ders ekle** ile kendin ekleyebilirsin (örnek: `MATH 101 - Calculus`). Bir dersi kaldırmak için yanındaki **×** işaretine dokun. Eklediğin dersler ve notların defteri yeniden kursan da silinmez.

**Ödevi yaptın mı?** Yaklaşan kartlarındaki küçük **✓** yuvarlağına dokun, ödev listeden kalkar. Geri almak için dersin sayfasındaki ödevin yanındaki **♥** işaretine dokunman yeterli.

**Dil / Language:** Ayarlar → Dil kısmından Türkçe ya da English seçebilirsin (Settings → Language: Türkçe or English).

**Renk:** Ayarlar → Renk kısmından pembe, mavi, yeşil, sarı ya da lila seçebilirsin. Seçtiğin renk yeniden kurulumda da kalır.

Moodle ödev teslim tarihlerini ve ders notlarını masaüstünde bir arada tutan Windows widget'ı. Moodle takviminden ödevleri ve teslim tarihlerini çeker, her ders için çizgili bir not sayfası tutar.

## 🍎🐧 Mac ve Linux

Ders Defteri Mac'te ve Linux'ta da çalışır, ek bir widget programı gerekmez. Görünüşü Windows'takiyle aynı, ekranda da aynı oranda yer kaplar. Mac/Linux sürümü defterin Claude sürümünü temel alır: Moodle eşitleme, ders notları ve ödev işaretleme var; renk ve dil seçimi şimdilik yalnızca Windows'ta.

<img src="mac-linux/onizleme-mac.png" width="420" alt="Mac'te Ders Defteri">

**Mac:** Bu depoyu indir (yeşil **Code** › **Download ZIP**), ZIP'i aç. **Terminal**'de `bash ` yaz, **mac-linux/mac/kur.sh** dosyasını Terminal'e sürükle bırak, **Enter**'a bas.

**Linux:** Depoyu indir, klasörde terminal aç: `bash mac-linux/linux/kur.sh`. Gereken paketleri kendisi kurar (Ubuntu, Debian, Mint, Fedora, Arch, openSUSE).

Ayrıntılar ve kaldırma: [mac-linux/README.md](mac-linux/README.md)

## İçindekiler

- `rainmeter/DersDefteri/`: Rainmeter skin'i (Windows masaüstü widget'ı)
  - Yaklaşan teslimler için geri sayım kartları, ders listesi, Fikir ver düğmesi
  - Her derse özel beyaz, çizgili not sayfası (yaz, Enter, işaretle, sil)
  - Ayarlar: Moodle eşitleme, bağlantıyı değiştirme, ders ekleme/kaldırma, sallanmayı aç/kapa, renk ve dil seçimi
- `tools/`: skin'i üreten betik (`build2.py`) ve Lua kodu
- `claude-artifact/`: defterin ilk Claude sürümü (HTML)

## Elle kurulum

1. [Rainmeter](https://www.rainmeter.net/)'ı kur.
2. `rainmeter/DersDefteri` klasörünü `Belgeler\Rainmeter\Skins\` içine kopyala.
3. `@Resources/Variables.inc` dosyasındaki `MoodleURL=` satırına kendi Moodle takvim bağlantını yapıştır.
4. Rainmeter'da **Refresh all** de ve `DersDefteri.ini`'yi yükle.

> Moodle takvim bağlantısı kişisel bir anahtar içerir. Bu depoya koyma ve kimseyle paylaşma.

## Fontlar

Nunito ve Cormorant Garamond, SIL Open Font License 1.1 ile dağıtılır.

## Sorun çıkarsa / kaldırma

- **Bilgisayarı yeniden başlatınca defter gelmiyorsa:** Rainmeter Windows'la birlikte açılmıyordur. Windows Ayarlar → Uygulamalar → Başlangıç'ta **Rainmeter**'ı **Açık** yap. Hemen geri getirmek için Başlat menüsünden **Rainmeter**'ı aç; defter ve bilgilerin olduğu gibi geri gelir.
- **Rainmeter Setup'ta Finish'e basılamıyorsa:** Ctrl + Shift + Esc ile Görev Yöneticisi'ni aç, *Rainmeter Setup*'ı seç ve **Görevi sonlandır**'a bas. Rainmeter kurulmuş olur; Başlat menüsünden Rainmeter'ı aç, sonra .rmskin dosyasına çift tıkla.
- **Defter kurulum penceresi kapanmıyorsa:** Ctrl + Shift + Esc ile Görev Yöneticisi'ni aç, *Rainmeter Skin Installer*'ı (veya *Rainmeter Setup*'ı) seçip **Görevi sonlandır**'a bas. Defter kurulmuş olur; sağ alttaki Rainmeter damla simgesine sağ tıklayıp **Refresh all** de.
- **Rainmeter'ı kapatmak:** sağ alttaki saatin yanındaki (gerekirse ^ okunun içindeki) damla simgesine sağ tıkla → **Exit**.
- **Sadece defteri kaldırmak:** deftere sağ tıkla → **Unload skin**.
- **Rainmeter'ı tamamen silmek:** Windows Ayarlar → Uygulamalar → Rainmeter → Kaldır.

