# ============================================================
# settings.py
# Oyunun sabit (değişmeyen) değerleri bu dosyada tutulur.
# Bir ayarı değiştirmek istediğimizde kodun içinde aramak yerine
# sadece bu dosyayı düzenlememiz yeterli olur.
# Sabitlerin isimleri BÜYÜK HARF ile yazılır.
# ============================================================

import os   # images klasörünün yolunu bulmak için

# ---------------- Ekran ----------------
SCREEN_SIZE = (800, 600)            # pencere boyutu (genişlik, yükseklik) -> tuple
SCREEN_WIDTH = SCREEN_SIZE[0]       # 800
SCREEN_HEIGHT = SCREEN_SIZE[1]      # 600
FPS = 60                            # saniyedeki kare (frame) sayısı
GAME_TITLE = "Last Wave"            # pencere başlığı
FONT_NAME = "arial"                 # yazı tipi

# ---------------- Renkler (R, G, B) -> tuple ----------------
BACKGROUND_COLOR = (25, 25, 35)     # koyu arka plan
WHITE = (255, 255, 255)
GRAY = (140, 140, 140)
RED = (220, 50, 50)                 # düşman rengi
GREEN = (60, 200, 90)               # oyuncu rengi
YELLOW = (240, 220, 60)             # mermi ve altın rengi
BLUE = (70, 140, 230)               # market kartlarının renkleri
ORANGE = (240, 150, 50)
PINK = (230, 90, 160)
CARD_COLOR = (40, 40, 58)           # market kartlarının iç rengi

# ---------------- Oyuncu başlangıç değerleri ----------------
PLAYER_SIZE = 40                    # oyuncu karesinin kenar uzunluğu (piksel)
PLAYER_RADIUS = PLAYER_SIZE / 2     # çarpışma hesabında oyuncuyu daire gibi düşünürüz
PLAYER_START_HP = 8                 # başlangıç canı (int)
PLAYER_START_SPEED = 4              # piksel / kare
PLAYER_START_DAMAGE = 1             # her merminin verdiği hasar
PLAYER_START_FIRE_INTERVAL = 0.75   # iki atış arası süre (saniye, float)
MIN_FIRE_INTERVAL = 0.3             # seri atış bundan daha hızlı olamaz (saniye): en fazla ~3.3 atış/saniye
MAX_PLAYER_SPEED = 7                # hız bundan fazla olamaz (yoksa düşmanlar hiç yetişemez)
MAX_PLAYER_HP = 20                  # maksimum can bundan fazla olamaz
INVULNERABLE_TIME = 1000            # hasar aldıktan sonra dokunulmazlık süresi (ms)
HURT_BLINK_DELAY = 100              # dokunulmazken oyuncu 100 ms görünür, 100 ms görünmez (yanıp söner)

# ---------------- Düşman ----------------
ENEMY_RADIUS = 16                   # düşman dairesinin yarıçapı (piksel)
ENEMY_BASE_HP = 1                   # can formülü:  1 + wave // 3
WAVES_PER_EXTRA_HP = 3              # her 3 dalgada bir meyvelerin canı 1 artar
ENEMY_BASE_SPEED = 1.5              # hız formülü:  1.5 + 0.25 * wave
ENEMY_SPEED_PER_WAVE = 0.25
SPAWN_INTERVAL_START = 1100         # ilk dalgada düşman doğma aralığı (ms)
SPAWN_INTERVAL_DECREASE = 60        # her dalgada doğma aralığı bu kadar kısalır (ms)
SPAWN_INTERVAL_MIN = 400            # doğma aralığı bundan daha kısa olamaz (ms), 13. dalgada bu sınıra iner

# ---------------- Mermi ----------------
BULLET_RADIUS = 5                   # mermi dairesinin yarıçapı (piksel)
BULLET_SPEED = 9                    # piksel / kare

# ---------------- Düşman türleri ----------------
# Anahtar: meyvenin adı (resim dosyalarının adı da budur). Değer: o meyvenin özellikleri.
#   hp, speed -> çarpan: 3 = normalin 3 katı, 0.5 = yarısı
#   charges   -> yakına gelince dümdüz hücum eder mi (bool)
#   shoots    -> uzaktan ateş eder mi (bool)
#   role, info -> markette gösterilen unvan ve kısa açıklama
ENEMY_TYPES = {
    "apple":      {"hp": 1,   "speed": 1,   "charges": False, "shoots": False, "role": "Grunt",   "info": "Just keeps coming"},
    "pear":       {"hp": 0.5, "speed": 1.5, "charges": False, "shoots": False, "role": "Runner",  "info": "Fast but fragile"},
    "watermelon": {"hp": 3,   "speed": 0.5, "charges": False, "shoots": False, "role": "Tank",    "info": "Very slow, 3x HP"},
    "plum":       {"hp": 2,   "speed": 0.8, "charges": True,  "shoots": False, "role": "Charger", "info": "Dashes! Sidestep"},
    "strawberry": {"hp": 1,   "speed": 1,   "charges": False, "shoots": True,  "role": "Sniper",  "info": "Shoots from afar"},
}
# Doğma torbası: yeni düşman bu listeden rastgele seçilir.
# Bir meyve listede kaç kez yazıyorsa o kadar sık doğar. Karpuz 1 kez yazıldı,
# yani diğerlerinin yarısı kadar sık gelir (öldürmesi uzun sürdüğü için).
SPAWN_POOL = ["apple", "apple", "pear", "pear", "plum", "plum", "strawberry", "strawberry", "watermelon"]
CHARGE_RANGE = 180                  # erik oyuncuya bu kadar yaklaşınca hücum eder (piksel)
CHARGE_MULTIPLIER = 3               # hücum ederken hızı kaç katına çıkar

# ---------------- Düşman ateşi ----------------
# Ateş eden bir düşmanın her karede ateş etme ihtimali: 1 / sayı.
# 60 FPS'te 240 -> ortalama 240 / 60 = 4 saniyede bir atış (ilk atış ekrana girer girmez)
ENEMY_SHOOT_CHANCE = 240
ENEMY_BULLET_SPEED = 2.5            # düşman mermisi çok yavaştır: hareket eden kaçar, duran vurulur
ENEMY_BULLETS_EVERY = 4             # her 4 dalgada bir çileğin bir atışta attığı mermi sayısı 1 artar
ENEMY_BULLET_SPEED_INCREASE = 0.5   # ve aynı anda mermi hızı bu kadar artar (2.5 -> 3.0 -> 3.5 ...)
ENEMY_BULLET_SPREAD = 40            # yelpaze açıklığı: mermiler oyuncunun 40'ar piksel yanına nişan alır
SHOOTER_RANGE = 250                 # nişancı oyuncuya bundan fazla yaklaşmaz (piksel)

# ---------------- Dalga ve mesajlar ----------------
WAVE_DURATION = 30                  # bir dalganın süresi (saniye)
MESSAGE_DURATION = 1500             # market mesajının ekranda kalma süresi (ms)

# ---------------- Altın ----------------
GOLD_DROP_CHANCE = 40       # ölen düşmanın 1 altın verme ihtimali (yüzde): her meyve için zar atılır

# ---------------- Market ----------------
# Anahtar: basılacak tuş (str). Değer: özelliğin bilgileri (dictionary).
# "price" başlangıç fiyatıdır; get_price fonksiyonu dalgaya göre fiyatı değiştirir.
# "effect": ne işe yaradığı, "flavor": kartta yazan eğlenceli cümle,
# "color": kartın üstündeki ikon dairesinin rengi.
SHOP_ITEMS = {
    "1": {"name": "Power", "effect": "+1 Damage", "flavor": "Hit them harder!", "price": 4, "color": RED},
    "2": {"name": "Speed", "effect": "+1 Speed", "flavor": "New sneakers!", "price": 3, "color": BLUE},
    "3": {"name": "Rapid Fire", "effect": "-0.1s Reload", "flavor": "Sugar rush!", "price": 7, "color": ORANGE},
    "4": {"name": "Health", "effect": "+3 Max HP", "flavor": "A bigger heart", "price": 3, "color": GREEN},
    "5": {"name": "Heal", "effect": "Full HP", "flavor": "Fruit salad time!", "price": 10, "color": PINK},
}
PRICE_INCREASE_EVERY = 3    # her 3 dalgada bir Heal dışındaki fiyatlar artar
PRICE_INCREASE = 1          # her artışta fiyatlara eklenen altın
HEAL_PRICE_DROP_EVERY = 5   # Heal ise her 5 dalgada bir ucuzlar
HEAL_PRICE_DROP = 4         # her ucuzlamada düşülen altın: 10 -> 6 -> 3
MIN_HEAL_PRICE = 3          # Heal bundan daha ucuz olamaz

# ---------------- Müzik ----------------
# Kaynak: Pixabay (telifsiz) - "Retro Game", The_Mountain
MUSIC_FILE = os.path.join(os.path.dirname(__file__), "sounds", "the_mountain-retro-game-593063.mp3")
MUSIC_VOLUME = 0.4          # ses seviyesi: 0 (sessiz) - 1 (en yüksek)

# ---------------- Resimler ----------------
# images klasörü, bu dosyanın (settings.py) yanındadır.
# Böylece oyun hangi klasörden çalıştırılırsa çalıştırılsın resimler bulunur.
IMAGE_FOLDER = os.path.join(os.path.dirname(__file__), "images")
# Dosya adları: player_walk1.png ... player_walk8.png, plum_walk1.png ..., background1.png ... gibi
BACKGROUND_FRAME_COUNT = 16         # rüzgarlı arka planın kare sayısı (her biri 800x600)
BACKGROUND_ANIMATION_DELAY = 170    # arka planın bir karesi ekranda kaç ms kalır
PLAYER_FRAME_COUNT = 8      # oyuncunun yürüme karesi sayısı
ENEMY_FRAME_COUNT = 8       # her meyvenin yürüme karesi sayısı
PLAYER_ANIMATION_DELAY = 150    # oyuncunun bir karesi ekranda kaç ms kalır
ENEMY_ANIMATION_DELAY = 110     # meyvelerin bir karesi ekranda kaç ms kalır
PLAYER_BLINK_EVERY = 20         # oyuncu dururken 20 x 150 ms = 3 saniyede bir göz kırpar
# Resimler çarpışma dairesinden büyük çizilir:
# resmin yüksekliği = çarpışma çapı x IMAGE_SCALE (çarpışma yarıçapları değişmez)
IMAGE_SCALE = 2.5               # oyuncu 40 x 2.5 = 100 piksel, meyveler 32 x 2.5 = 80 piksel
