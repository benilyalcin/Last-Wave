# EEE303 Python Projesi – Brotato Benzeri 2D Hayatta Kalma Oyunu

Bu dosya projenin tamamını anlatır. Lütfen baştan sona oku, sonra aşağıdaki "Çalışma sırası" bölümüne göre adım adım kodu yazmaya başla.

---

## 1. Bağlam

- Ders: EEE303 Programming with Python for Engineers (Gazi Üniversitesi, EEM).
- 4 kişilik grup projesi. Proje notu, dersin harf notunun %30'u.
- **Son tarih: 13 Aralık** → proje sunumu PDF olarak yüklenecek. **14–25 Aralık** arası online sunum yapılacak.
- Sunumda hoca kodu **VS Code'da açık görmek** isteyebilir, çalıştırmamızı ya da canlı olarak değiştirmemizi isteyebilir. Bu yüzden:
  - Kodu **grubun her üyesi anlayıp anlatabilmeli**.
  - Kod `python main.py` ile çalıştırılacak. `.exe`, web veya mobil sürüm GEREKMİYOR, yapma.

### Hocanın yönergesindeki zorunlu maddeler
1. Kullanıcı arayüzü olmalı
2. Kullanıcıdan girdi alınmalı (veri girişi veya tuşa basma)
3. Temel Python yapıları kullanılmalı (if/else, döngüler, fonksiyonlar, farklı veri tipleri)
4. Fonksiyonel bir çıktı üretmeli
5. Hata kontrolü yapılmalı (anlamsız girişte program çökmemeli)
6. Kod düzenli olmalı (tekrar eden işler için fonksiyonlar)

### Puanlama
| Kriter | Puan |
|---|---|
| Projenin tamamlanması, temel gereksinimler | 30 |
| Python yapılarının **uygun** kullanımı | 20 |
| Kodun doğruluğu, mantıksal akış | 15 |
| Kod düzeni, okunabilirlik (anlamlı isimler, az tekrar, yorum satırları) | 10 |
| Projeye hakimiyet / sunum | 20 |
| Ek özellik / yaratıcılık | 5 |

---

## 2. EN ÖNEMLİ KURALLAR (mutlaka uy)

1. **Kod basit olsun.** Bir 3. sınıf mühendislik öğrencisinin ders notlarıyla anlayabileceği seviyede yaz. Akıllıca ama karmaşık numaralar yapma.
2. **`class` KULLANMA.** Derste işlenmedi. Oyuncu, düşman, mermi gibi her şeyi **dictionary** olarak tut.
3. Kütüphane olarak sadece **`pygame`, `random`, `math`** (ve gerekirse `os`) kullan. **matplotlib, numpy vb. EKLEME.**
4. Şunları sırf kullanmış olmak için zorla EKLEME: `lambda`, `set`, `global`, `nonlocal`, recursion, complex sayılar, `for-else`, `pass`, list comprehension, dict comprehension. Gerçekten doğal bir yerde gerekirse sor.
5. **Tüm değişken, fonksiyon, dosya, klasör ve dictionary anahtarı isimleri İNGİLİZCE** olsun ve anlamlı olsun: `player`, `enemies`, `bullets`, `gold`, `wave`, `find_nearest_enemy()`, `buy_upgrade()`. Sabitler BÜYÜK HARF: `SCREEN_SIZE`, `RED`, `SHOP_ITEMS`.
6. **Yorum satırları Türkçe** olsun (sunumda Türkçe anlatacağız). Her fonksiyonun üstünde ne yaptığını anlatan kısa bir yorum olsun. Önemli satırlara kısa açıklama ekle.
7. Oyun ekranında görünen yazılar (Can, Altın, Dalga, OYUN BİTTİ vb.) Türkçe olsun.
8. Kodu küçük adımlarla yaz. Her adımdan sonra çalıştırılabilir olsun. Her adımın sonunda **ne yazdığını Türkçe ve kısaca açıkla** (sunumda anlatabilmem için).
9. Benim istemediğim ekstra özellik ekleme. Önerin varsa önce sor.
10. **Ek yasaklar (güncel):** `from x import *`, `None`, `round()`, `lambda`, comprehension, `global`, `class` KULLANMA. Sadece `import x` + `x.f()` şeklinde import. İç içe if tercih edilir, gereksiz yardımcı fonksiyon yazma.

---

## 3. Dosya yapısı

```
eee303_game/
├── main.py        # sadece oyun döngüsü ve ekran durumları; fonksiyonları çağırır
├── functions.py   # tüm oyun fonksiyonları
├── settings.py    # sabitler: ekran boyutu, renkler (tuple), başlangıç değerleri, market tablosu
└── images/        # çizimler (PNG) buraya gelecek, şimdilik boş olabilir
```

Kurulum ve çalıştırma:
```
pip install pygame
python main.py
```

---

## 4. Oyunun mantığı

### Genel fikir
Brotato oyununun çok sadeleştirilmiş hâli. Yukarıdan bakışlı (top-down) bir alanda:
- **Oyuncuyu kullanıcı WASD ile yürütür.** (Hareket elle.)
- **Silah otomatik ateş eder.** Oyuncu nişan almaz. Her `fire_interval` saniyede bir, kod tüm düşmanları `for` ile dolaşır, oyuncuya **en yakın** düşmanı bulur ve ona doğru bir mermi fırlatır.
- **Düşmanlar** ekranın kenarlarından doğar ve her karede **oyuncuya doğru** yürür.
- Oyuncunun asıl becerisi **kaçmak ve konum almak**.

### Oyun akışı (ekran durumları)
`main.py` içinde bir `state` değişkeni (str) olsun: `"playing"`, `"shop"`, `"game_over"`.

1. **Başlangıç (konsolda, pygame açılmadan önce):**
   - `input()` ile oyuncu adı al (boş girilirse tekrar sor).
   - `input()` ile zorluk al (1 = kolay, 2 = normal, 3 = zor).
   - **Hata kontrolü:** `while True` + `try/except ValueError` ile; harf girilirse "Lütfen sayı gir!", 1–3 dışında sayı girilirse "1, 2 veya 3 gir!" yaz, tekrar sor. Doğru girilince `break`.
2. **Dalga (`state = "playing"`):**
   - Her dalga **30 saniye** sürer. Ekranın üstünde kalan süre görünür.
   - Düşmanlar belirli aralıklarla doğar.
   - Süre bitince ekrandaki düşmanlar ve mermiler temizlenir, `state = "shop"` olur.
3. **Market (`state = "shop"`):**
   - Ekranda özellikler listelenir (aşağıdaki tablo), oyuncunun altını görünür.
   - 1–5 tuşlarıyla satın alır, **ENTER** ile sonraki dalgaya geçer (`wave += 1`).
4. **Oyun bitti (`state = "game_over"`):**
   - Can 0 olunca açılır. Ekranda "OYUN BİTTİ", oyuncu adı, ulaşılan dalga ve toplam kazanılan altın yazar.
   - **R** = yeniden başla (değerler sıfırlanır), **ESC** = çık.
   - Oyun kapanınca konsola da `print` ile f-string kullanılarak kısa bir özet yazdır.

### Altın (sayaç YOK, sadece altın)
- Her öldürülen düşman = **+1 altın**. (Ayrı bir "öldürülen sayacı" veya "puan" tutma. Sadece `gold` ve oyun sonu özeti için `total_gold`.)
- Altın sadece markette harcanır.

### Hasar ve ölüm
- Her düşmanın bir canı var.
- Mermi düşmana değince: `enemy["hp"] -= player["damage"]`, mermi silinir.
- Düşmanın canı 0 veya altına inince listeden silinir, oyuncuya +1 altın verilir. Bunu `on_enemy_killed(player)` gibi küçük bir fonksiyonla yap.
- Düşman oyuncuya değerse oyuncunun canı 1 azalır. **Ancak** ardından oyuncu **1 saniye dokunulmaz** olur (yoksa her karede can gider ve oyuncu anında ölür). Bunun için `player["last_hit_time"]` kullan.
- Oyuncunun canı 0 olursa `state = "game_over"`.

### Çarpışma ve hareket matematiği
- İki nokta arası uzaklık: `math.sqrt(dx**2 + dy**2)` (bunu `distance(x1, y1, x2, y2)` fonksiyonu yap, her yerde onu kullan).
- Çarpışma: iki nesnenin merkezleri arasındaki uzaklık, yarıçaplarının toplamından küçükse çarpışmışlardır (`is_colliding(...)` fonksiyonu).
- Düşmanın oyuncuya yürümesi: yön vektörünü uzaklığa bölerek birim vektör bul, `speed` ile çarp. (`dist > 0` kontrolünü unutma, sıfıra bölme olmasın.)
- Mermi ateşlendiği anda hedefe doğru yönünü (`vx`, `vy`) alır ve o yönde düz gider (hedefi takip etmez). Ekran dışına çıkan mermi silinir.
- Oyuncu ekranın dışına çıkamasın (kenarlarda sınırla).

### Zorluk artışı (her dalgada)
- Düşman canı, düşman hızı ve doğma sıklığı dalgaya göre biraz artsın. Formüller basit olsun, örneğin:
  - `enemy_hp = 1 + wave // 2`
  - `enemy_speed = 1.5 + 0.2 * wave`
  - Doğma aralığı (ms) dalga arttıkça azalsın ama bir alt sınırı olsun.
- Başta seçilen **zorluk** (`difficulty`: 1/2/3) bu değerleri ayrıca çarpan olarak etkilesin. Değerleri `settings.py`'de tut.

### Market tablosu
Market bir **dictionary** olarak `settings.py`'de dursun. Böylece `buy_upgrade` fonksiyonu uzun bir if-elif zinciri yerine fiyatı bu tablodan okur (tekrar azalır, kod düzeni puanı).

| Tuş | Özellik (ekranda) | Etkisi | Fiyat |
|---|---|---|---|
| 1 | Güç | `damage += 1` | 5 |
| 2 | Hız | `speed += 1` | 4 |
| 3 | Seri atış | `fire_interval -= 0.1` (**alt sınır 0.15 sn**, altına inmesin) | 6 |
| 4 | Can | `max_hp += 3` (mevcut can da 3 artsın) | 4 |
| 5 | İyileş | `hp = max_hp` | 3 |
| ENTER | Devam | Sonraki dalgaya geç | – |

Örnek yapı (anahtarlar İngilizce, ekranda görünen metinler Türkçe):
```python
SHOP_ITEMS = {
    "1": {"name": "Güç", "description": "Hasar +1", "price": 5},
    "2": {"name": "Hız", "description": "Hareket hızı +1", "price": 4},
    ...
}
```
Market ekranını çizerken `for key, item in SHOP_ITEMS.items():` ile dolaş.

**Market hata kontrolü:** Altın yetmiyorsa veya geçersiz tuşa basılırsa oyun çökmesin. `buy_upgrade` bir mesaj (str) döndürsün ("Satın alındı!", "Yetersiz altın!", "Seri atış zaten en hızlı!") ve bu mesaj ekranda kısa süre gösterilsin.

---

## 5. Veri yapıları

```python
player = {
    "x": 400, "y": 300,          # konum
    "hp": 5, "max_hp": 5,        # int
    "speed": 4,                  # piksel / kare
    "damage": 1,
    "fire_interval": 0.5,        # float, saniye
    "last_shot_time": 0,         # ms (pygame.time.get_ticks())
    "last_hit_time": 0,          # ms, dokunulmazlık için
    "gold": 0,
    "total_gold": 0,
    "name": "...",               # str
}
enemies = []   # her eleman: {"x", "y", "hp", "speed"}
bullets = []   # her eleman: {"x", "y", "vx", "vy"}
```

- Renkler ve ekran boyutu gibi değişmeyen değerler **tuple** olsun: `RED = (220, 50, 50)`, `SCREEN_SIZE = (800, 600)`.
- `running = True` gibi **bool** kullan.
- Listelerden döngü içinde eleman silerken **kopya üzerinde dolaş**: `for enemy in enemies[:]:` (nedenini yorumda açıkla).
- Zaman için `pygame.time.get_ticks()` (ms) kullan, `clock.tick(60)` ile 60 FPS.

---

## 6. Kullanılacak Python yapıları (hepsi doğal yerinde)

| Yapı | Nerede |
|---|---|
| int, float, str, bool | hp, fire_interval, name, running |
| `input()` + `int()` | Başlangıçta isim ve zorluk |
| `print()` + f-string | Oyun sonu konsol özeti |
| if / elif / else | Market, çarpışma, durumlar |
| İç içe if | Mermi değdi mi → değdiyse düşman öldü mü |
| `for` + `range()` | Düşman/mermi listelerini dolaşma, düşman üretme |
| `while` | Oyun döngüsü, doğru girdi gelene kadar sorma |
| `break` | Doğru girdi gelince sorma döngüsünden çıkma |
| `continue` | Uygun bir yerde, örneğin ekran dışı mermiyi atlama |
| Fonksiyon, parametre, `return` | Tüm oyun mantığı |
| Varsayılan argüman | `def create_enemy(wave, difficulty=2):` gibi |
| Liste ve metotları | `append`, `remove`, `len`, `[:]` |
| Tuple | Renkler, ekran boyutu |
| Dictionary | player, enemy, bullet, SHOP_ITEMS |
| Modül + `import` | Kendi 3 dosyamız + `pygame`, `random`, `math` |
| `try / except` | Sadece başlangıçtaki girdi kontrolü |

---

## 7. Görseller (karakter çizimleri) – GÜNCEL, KOD BUNA GÖRE DEĞİŞMELİ

Çizimler hazır. `images/` klasöründe **48 PNG** var (şeffaf arka plan). Eski plandaki `player_walk1-3.png` ve `enemy1-2.png` **artık yok**; resim yükleme kodu aşağıdakilere göre güncellenmeli.

**Oyuncu:** `player_walk1.png` … `player_walk8.png` (8 kare, 102×128 piksel). Yürüme + lolipop sallanması, 8. karede göz kırpma.

**Düşmanlar: 5 meyve**, her biri 8 kare, yükseklik 96 piksel (genişlikleri farklı):
`plum_walk1..8.png`, `apple_walk1..8.png`, `pear_walk1..8.png`, `watermelon_walk1..8.png`, `strawberry_walk1..8.png`.
Paytak yürüme + kol sallama; çilek hariç hepsi 8. karede göz kırpıyor.

**Arka plan (rüzgarlı):** `background1.png` … `background16.png` (16 kare, her biri 800×600, pencereyle aynı boyut). Ağaç yaprakları ve çalılar rüzgarda hafifçe sallanıyor, gövdeler ve çimen sabit. Kareler `for i in range(1, 17):` ile listeye yüklensin, ~170 ms'de bir sıradaki kareye geçilsin (`BACKGROUND_FRAME_COUNT = 16` settings.py'de). Oyun ekranında her karede `screen.fill(...)` yerine önce o anki arka plan karesi çizilsin: `screen.blit(background_frames[bg_index], (0, 0))`. Resimler yoksa eski düz renk dolgusu kalsın. Market ve oyun bitti ekranları eskisi gibi kalabilir.

Kurallar:
- `settings.py`: `PLAYER_FRAME_COUNT = 8`, `ENEMY_FRAME_COUNT = 8`, `ENEMY_TYPES = ["plum", "apple", "pear", "watermelon", "strawberry"]`, oyuncu kare süresi ~150 ms, meyve kare süresi ~110 ms.
- Düşman oluşturulurken `random.choice(ENEMY_TYPES)` ile tür seçilip `enemy["type"]` içine yazılsın. Türler sadece görünüşte farklı; can/hız kuralları aynı kalsın (denge ayarı bozulmasın).
- Kareler `for i in range(1, 9):` ile listeye yüklensin. Meyvelerin kare listeleri bir dictionary'de: `enemy_frames = {"plum": [...], "apple": [...], ...}`.
- Hareket her karede aynı olmasın diye her düşmanın kendi `frame_index`'i olabilir (doğarken `random.randint(0, 7)`), böylece hepsi aynı anda adım atmaz.
- **Boyut:** Resimler çarpışma dairesine göre büyük. Yüklerken bir kez `pygame.transform.smoothscale` ile ölçekle: resmin yüksekliği, karakterin çarpışma çapının yaklaşık 1.6 katı olsun (en-boy oranı korunsun). Çarpışma yarıçaplarını DEĞİŞTİRME (denge bozulmasın). Ölçek katsayısını `settings.py`'de sabit olarak tut.
- Resim yoksa oyun eskisi gibi şekil çizmeye devam etsin. Mevcut koddaki yöntem korunsun (`None` ve `try/except` kullanma; `os.path.exists` ile kontrol edilebilir).
- Oyuncu sola giderken `pygame.transform.flip` ile ters dönsün (zaten var). Meyveler önden çizildiği için ters çevirmeye gerek yok.

---

## 8. Ekran (arayüz)

- Pencere 800×600, koyu arka plan.
- Oyun sırasında sol üstte (Türkçe): **Can**, **Altın**, **Dalga**, **Kalan süre**. (`pygame.font.SysFont`)
- Market ekranı: başlık, altın miktarı, özellik listesi (tuş – ad – açıklama – fiyat), mevcut oyuncu değerleri, alt satırda "ENTER: devam", son mesaj.
- Oyun bitti ekranı: büyük "OYUN BİTTİ", isim, ulaşılan dalga, toplam altın, "R: yeniden başla, ESC: çık".
- Metin çizme işi tekrar ettiği için `draw_text(screen, text, x, y, color, size)` gibi bir yardımcı fonksiyon yap.

---

## 9. Çalışma sırası (adım adım ilerle, her adımda dur ve açıkla)

1. `settings.py`: sabitler, renk tuple'ları, başlangıç değerleri, `SHOP_ITEMS` dictionary'si.
2. `main.py`: pencere açılıyor, oyun döngüsü, oyuncu (kare) WASD ile hareket ediyor, ekran sınırları.
3. Düşmanlar: kenarlardan doğma, oyuncuya yürüme (`create_enemy`, `move_enemies`).
4. Otomatik ateş: `find_nearest_enemy`, mermi oluşturma (`create_bullet`), mermi hareketi (`move_bullets`), ekran dışı mermiyi silme.
5. Çarpışmalar: mermi–düşman (hasar, ölüm, altın), düşman–oyuncu (can kaybı + 1 sn dokunulmazlık).
6. Arayüz yazıları (can, altın, dalga, süre) ve 30 saniyelik dalga zamanlayıcısı.
7. Market ekranı ve `buy_upgrade` (hata mesajlarıyla).
8. Oyun bitti ekranı, R ile yeniden başlama, konsol özeti.
9. Başlangıçta konsoldan isim + zorluk girişi (`while` + `try/except`).
10. `load_image` fonksiyonu ve yürüme animasyonu altyapısı (resim yoksa şekil çizsin).
11. Son kontrol: anlamsız girişlerde çökme var mı, yorum satırları yeterli mi, tekrar eden kod kaldı mı, isimler anlamlı mı.

Her adımdan sonra: oyunun çalıştığını kontrol et, sonra bana **kısa Türkçe açıklama** yap (hangi fonksiyonu neden yazdın, hangi Python yapısını kullandın). Benden onay almadan bir sonraki büyük adıma geçme.

---

## 10. Hedef

Açıp oynadığımızda **eğlenceli** olmalı (kaçma gerilimi + dalga aralarında güçlenme kararı: "hasar mı, hız mı, can mı?"), açıp koduna baktığımızda ise **basit ve anlaşılır** olmalı. Toplam kod yaklaşık 250–350 satır civarında kalsın.
