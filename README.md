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

## Radyo

Windows'ta `%LOCALAPPDATA%\NeonCitySkyline\music` klasörüne kullanım hakkınız olan `radio1`, `radio2` ve `radio3` adlı MP3 veya OGG dosyalarını ekleyebilirsiniz. Depo müzik kaydı içermez.
