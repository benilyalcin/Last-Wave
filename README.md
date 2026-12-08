# Last Wave

EEE303 Programming with Python for Engineers dersi grup projesi (Gazi Üniversitesi, Elektrik-Elektronik Mühendisliği).

Brotato'dan esinlenen, yukarıdan bakışlı 2D bir hayatta kalma oyunu. Oyuncu WASD ile hareket eder, silah en yakın meyve düşmana otomatik ateş eder. Her dalga 30 saniye sürer; dalga aralarında kazanılan altınla marketten güçlendirme alınır.


## Çalıştırma

```
pip install pygame
cd eee303_game
python main.py
```

Oyun başlamadan önce konsoldan oyuncunun adı sorulur. Oyun sonsuzdur: her dalga biraz daha zorlaşır, can bitince oyun biter.

## Kontroller

| Tuş | İşlev |
|---|---|
| W A S D | Hareket |
| 1–5 | Markette satın alma |
| ENTER | Marketten sonraki dalgaya geç |
| R | Oyun bitince yeniden başla |
| ESC | Oyun bitince çık |

## Dosyalar

- `main.py` – giriş ve oyun döngüsü
- `functions.py` – oyun mantığı
- `settings.py` – sabitler, denge ayarları, market tablosu
- `images/` – karakter, düşman ve arka plan çizimleri
- `sounds/` – arka plan müziği (Pixabay, telifsiz: "Retro Game", The_Mountain)
