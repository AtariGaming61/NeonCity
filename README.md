# Neon City (BETA)

Neon City, Python ile yerel sunucu açan ve tarayıcıda çalışan bir şehir oyunudur.

## Çalıştırma

Python 3 kurulu bir bilgisayarda proje klasöründe şu komutu çalıştırın.

```powershell
python main.py
```

Windows Python başlatıcısı kuruluysa `py -3 main.py` komutunu da kullanabilirsiniz. Tarayıcı otomatik açılmazsa terminalde gösterilen adresi açın. Oyun sırasında terminali açık tutun.

## Dosyalar

- `main.py` yerel sunucuyu ve kayıt işlemlerini yönetir.
- `settings.py` ortak sürüm ve dosya yollarını tanımlar.
- `shaders.py` ile `web/shaders/` WebGL shader kaynaklarını yükler.
- `world_generator.py` şehir sokak ızgarasını üretir. Geometri ve çizim `web/game.js` içinde çalışır.
- `web/index.html` arayüzü ve WebGL shader tanımlarını içerir.
- `web/styles.css` arayüz stillerini içerir.
- `web/game.js` oyun mantığını ve çizim kodunu içerir.
- `tests/test_server.py` yerel sunucu ve web dosyalarını kontrol eder.
- Oyun kayıtları çalışma sırasında Windows'ta yerel uygulama verisi klasörüne yazılır.

## Test

```powershell
python -m unittest discover -s tests
node --check web/game.js
```

İkinci komut için Node.js gerekir. GitHub Actions kontrolleri push ve pull request sırasında çalışır.

## Güncellemeler ve Windows sürümü

Oyun açılışta GitHub Releases üzerindeki en son yayımlanmış sürümü kontrol eder.
Yeni sürümde **GÜNCELLE** düğmesi Windows ZIP dosyasını tarayıcıda indirir.
Oyuncu ZIP'i çıkarıp yeni EXE'yi açar. Kayıtlar ayrı uygulama verisi klasöründe
bulunduğundan yeni EXE'ye geçerken korunur. Kurulum otomatik yapılmaz.
İnternet yoksa oyun açılmaya devam eder.

Yeni sürüm yayımlamak için

1. `main.py` içindeki `APP_VERSION` değerini artırın (örneğin `0.1.1`).
2. Değişiklikleri `main` dalına gönderin.
3. GitHub Actions içindeki **Windows package** çalışmasının tamamlanmasını bekleyip
   `NeonCity-Windows` çıktısını indirin. Çıktının içindeki ZIP'i çıkarın.
4. GitHub **Releases → Draft a new release** bölümünde aynı sürümle
   `v0.1.1` etiketi oluşturun ve `NeonCity-Windows.zip` dosyasını ekleyerek yayımlayın.

İlk kez bu özellikli bir sürüme geçecek oyuncular yeni paketi bir kez elle
indirmelidir. Sonraki sürümler için bildirim alırlar.

## Radyo

Windows'ta `%LOCALAPPDATA%\NeonCitySkyline\music` klasörüne kullanım hakkınız olan `radio1`, `radio2` ve `radio3` adlı MP3 veya OGG dosyalarını ekleyebilirsiniz. Depo müzik kaydı içermez.
