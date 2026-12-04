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
PLAYER_START_HP = 5                 # başlangıç canı (int)
PLAYER_START_SPEED = 4              # piksel / kare
PLAYER_START_DAMAGE = 1             # her merminin verdiği hasar
PLAYER_START_FIRE_INTERVAL = 0.5    # iki atış arası süre (saniye, float)
MIN_FIRE_INTERVAL = 0.15            # seri atış bundan daha hızlı olamaz (saniye)
MAX_PLAYER_SPEED = 7                # hız bundan fazla olamaz (yoksa düşmanlar hiç yetişemez)
MAX_PLAYER_HP = 20                  # maksimum can bundan fazla olamaz
INVULNERABLE_TIME = 1000            # hasar aldıktan sonra dokunulmazlık süresi (ms)

# ---------------- Düşman ----------------
ENEMY_RADIUS = 16                   # düşman dairesinin yarıçapı (piksel)
ENEMY_BASE_HP = 1                   # can formülü:  1 + wave // 2
ENEMY_BASE_SPEED = 1.5              # hız formülü:  1.5 + 0.3 * wave
ENEMY_SPEED_PER_WAVE = 0.3
SPAWN_INTERVAL_START = 1200         # ilk dalgada düşman doğma aralığı (ms)
SPAWN_INTERVAL_DECREASE = 80        # her dalgada doğma aralığı bu kadar kısalır (ms)
SPAWN_INTERVAL_MIN = 300            # doğma aralığı bundan daha kısa olamaz (ms)
WAVES_PER_EXTRA_ENEMY = 3           # her kaç dalgada bir, aynı anda 1 düşman fazla doğsun

# ---------------- Mermi ----------------
BULLET_RADIUS = 5                   # mermi dairesinin yarıçapı (piksel)
BULLET_SPEED = 9                    # piksel / kare

# ---------------- Dalga ve mesajlar ----------------
WAVE_DURATION = 30                  # bir dalganın süresi (saniye)
MESSAGE_DURATION = 1500             # market mesajının ekranda kalma süresi (ms)

# ---------------- Zorluk ----------------
# Anahtar: başta kullanıcının seçtiği zorluk (1, 2, 3)
DIFFICULTY_NAMES = {1: "Easy", 2: "Normal", 3: "Hard"}
# Çarpan: düşmanın canını, hızını ve doğma sıklığını etkiler
DIFFICULTY_MULTIPLIERS = {1: 0.75, 2: 1.0, 3: 1.15}

# ---------------- Altın ----------------
GOLD_DROP_CHANCE = 50       # ölen düşmanın 1 altın verme ihtimali (yüzde)

# ---------------- Market ----------------
# Anahtar: basılacak tuş (str). Değer: özelliğin bilgileri (dictionary).
# buy_upgrade fonksiyonu fiyatı bu tablodan okur. "color": kartın üstündeki dairenin rengi.
SHOP_ITEMS = {
    "1": {"name": "Power", "description": "Damage +1", "price": 5, "color": RED},
    "2": {"name": "Speed", "description": "Move speed +1", "price": 4, "color": BLUE},
    "3": {"name": "Rapid Fire", "description": "Fire delay -0.1s", "price": 6, "color": ORANGE},
    "4": {"name": "Health", "description": "Max HP +3", "price": 4, "color": GREEN},
    "5": {"name": "Heal", "description": "Restore full HP", "price": 3, "color": PINK},
}

# ---------------- Resimler ----------------
# images klasörü, bu dosyanın (settings.py) yanındadır.
# Böylece oyun hangi klasörden çalıştırılırsa çalıştırılsın resimler bulunur.
IMAGE_FOLDER = os.path.join(os.path.dirname(__file__), "images")
# Dosya adları: player_walk1.png ... player_walk8.png, plum_walk1.png ..., background1.png ... gibi
BACKGROUND_FRAME_COUNT = 16         # rüzgarlı arka planın kare sayısı (her biri 800x600)
BACKGROUND_ANIMATION_DELAY = 170    # arka planın bir karesi ekranda kaç ms kalır
PLAYER_FRAME_COUNT = 8      # oyuncunun yürüme karesi sayısı
ENEMY_FRAME_COUNT = 8       # her meyvenin yürüme karesi sayısı
ENEMY_TYPES = ["plum", "apple", "pear", "watermelon", "strawberry"]   # düşman türleri (sadece görünüş farklı)
PLAYER_ANIMATION_DELAY = 150    # oyuncunun bir karesi ekranda kaç ms kalır
ENEMY_ANIMATION_DELAY = 110     # meyvelerin bir karesi ekranda kaç ms kalır
PLAYER_BLINK_EVERY = 20         # oyuncu dururken 20 x 150 ms = 3 saniyede bir göz kırpar
# Resimler çarpışma dairesinden büyük çizilir:
# resmin yüksekliği = çarpışma çapı x IMAGE_SCALE (çarpışma yarıçapları değişmez)
IMAGE_SCALE = 2.5               # oyuncu 40 x 2.5 = 100 piksel, meyveler 32 x 2.5 = 80 piksel
