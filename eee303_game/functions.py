# ============================================================
# functions.py
# Oyunun bütün fonksiyonları bu dosyadadır.
# main.py bu fonksiyonları çağırarak oyunu çalıştırır.
# ============================================================

import pygame
import random
import math
import os
import settings     # sabitler buradan gelir: settings.SCREEN_WIDTH, settings.RED gibi


# ---------------- Başlangıç: konsoldan giriş ----------------

# Konsoldan oyuncu adını alır. Boş bırakılırsa tekrar sorar.
def ask_name():
    while True:
        name = input("Your name: ").strip()       # strip(): baştaki ve sondaki boşlukları siler
        if name != "":
            break                                  # doğru girdi geldi, döngüden çık
        print("Name cannot be empty, try again!")
    return name


# Konsoldan zorluk seviyesini (1, 2 veya 3) alır.
# Harf veya yanlış sayı girilirse program çökmez, tekrar sorar.
def ask_difficulty():
    while True:
        try:
            difficulty = int(input("Choose difficulty (1 = easy, 2 = normal, 3 = hard): "))
        except ValueError:          # int() harfleri sayıya çeviremezse bu hata oluşur
            print("Please enter a number!")
            continue                # döngünün başına dön, tekrar sor
        if difficulty >= 1 and difficulty <= 3:
            break                   # doğru girdi geldi, döngüden çık
        print("Enter 1, 2 or 3!")
    return difficulty


# ---------------- Yardımcı fonksiyonlar ----------------

# İki nokta arasındaki uzaklığı (Pisagor) hesaplar.
def distance(x1, y1, x2, y2):
    dx = x2 - x1
    dy = y2 - y1
    return math.sqrt(dx**2 + dy**2)


# İki daire birbirine değiyor mu? (True / False döndürür)
# Merkezler arası uzaklık, yarıçapların toplamından küçükse değiyordur.
def is_colliding(x1, y1, r1, x2, y2, r2):
    return distance(x1, y1, x2, y2) < r1 + r2


# Yazı tiplerini saklayan dictionary. Anahtar: yazı boyutu, değer: o boyuttaki yazı tipi.
# Yazı tipi oluşturmak yavaş olduğu için her boyutu sadece bir kez oluşturuyoruz.
fonts = {}


# Ekrana yazı yazar. Yazı yazma işi çok tekrar ettiği için bu fonksiyonu yaptık.
# centered True verilirse x, yazının sol kenarı değil ortası olur (varsayılan: False).
def draw_text(screen, text, x, y, color, size, centered=False):
    if size not in fonts:       # bu boyut daha önce hiç kullanılmadıysa oluştur ve sakla
        fonts[size] = pygame.font.SysFont(settings.FONT_NAME, size)
    text_image = fonts[size].render(text, True, color)    # True: harflerin kenarlarını yumuşatır
    if centered:
        x = x - text_image.get_width() / 2         # yazıyı genişliğinin yarısı kadar sola kaydır
    screen.blit(text_image, (x, y))


# Animasyon karelerini yükleyip listeye koyar.
# prefix: dosya adının başı. Ör. "plum_walk" -> plum_walk1.png ... plum_walk8.png
# Her resim, yüksekliği "height" olacak şekilde küçültülür (en-boy oranı korunur).
# Dosyalardan biri bile yoksa program çökmez: boş liste döner ve oyun şekil çizer.
def load_images(prefix, frame_count, height):
    images = []
    for i in range(1, frame_count + 1):
        path = os.path.join(settings.IMAGE_FOLDER, f"{prefix}{i}.png")
        if not os.path.exists(path):
            return []       # resim bulunamadı -> boş liste
        image = pygame.image.load(path).convert_alpha()     # convert_alpha: şeffaflığı korur
        # Genişliği de aynı oranda küçültürsek resim basık/uzun görünmez
        width = image.get_width() * height / image.get_height()
        image = pygame.transform.smoothscale(image, (int(width), int(height)))   # smoothscale: yumuşak küçültme
        images.append(image)
    return images


# Rüzgarlı arka planı çizer: her BACKGROUND_ANIMATION_DELAY ms'de bir sonraki kareye geçer.
# Resimler yoksa eskisi gibi düz renkle doldurur.
def draw_background(screen, frames, now):
    if len(frames) > 0:
        index = (now // settings.BACKGROUND_ANIMATION_DELAY) % len(frames)
        screen.blit(frames[index], (0, 0))      # (0, 0): sol üst köşeden başlayarak tüm ekranı kaplar
    else:
        screen.fill(settings.BACKGROUND_COLOR)


# ---------------- Oyuncu ----------------

# Yeni bir oyuncu dictionary'si oluşturur ve döndürür.
# Oyun yeniden başlatıldığında da bu fonksiyon çağrılır (değerler sıfırlanır).
def create_player(name):
    player = {
        "x": settings.SCREEN_WIDTH / 2,                          # oyuncu ekranın ortasından başlar
        "y": settings.SCREEN_HEIGHT / 2,
        "hp": settings.PLAYER_START_HP,                          # mevcut can
        "max_hp": settings.PLAYER_START_HP,                      # en fazla can
        "speed": settings.PLAYER_START_SPEED,                    # piksel / kare
        "damage": settings.PLAYER_START_DAMAGE,
        "fire_interval": settings.PLAYER_START_FIRE_INTERVAL,    # saniye
        "last_shot_time": 0,                                     # son atış zamanı (ms)
        "last_hit_time": 0,                                      # son hasar alma zamanı (ms)
        "gold": 0,                                               # harcanabilir altın
        "total_gold": 0,                                         # oyun boyunca kazanılan toplam altın
        "name": name,
        "is_moving": False,                                      # animasyon için: yürüyor mu?
        "facing_left": False,                                    # animasyon için: sola mı bakıyor?
    }
    return player


# Basılı tuşlara (WASD) göre oyuncuyu hareket ettirir.
# Oyuncunun ekranın dışına çıkmasını engeller.
def move_player(player, keys):
    # Birden fazla tuşa aynı anda basılabileceği için elif değil ayrı if kullanıyoruz
    if keys[pygame.K_w]:
        player["y"] -= player["speed"]     # yukarı (ekranda y aşağı doğru artar)
    if keys[pygame.K_s]:
        player["y"] += player["speed"]     # aşağı
    if keys[pygame.K_a]:
        player["x"] -= player["speed"]     # sola
        player["facing_left"] = True
    if keys[pygame.K_d]:
        player["x"] += player["speed"]     # sağa
        player["facing_left"] = False

    # WASD tuşlarından en az birine basılıysa oyuncu yürüyordur (bool)
    player["is_moving"] = keys[pygame.K_w] or keys[pygame.K_a] or keys[pygame.K_s] or keys[pygame.K_d]

    # Ekran sınırları: oyuncunun merkezi kenara yarıçapı kadar yaklaşabilir
    radius = settings.PLAYER_RADIUS
    if player["x"] < radius:
        player["x"] = radius
    elif player["x"] > settings.SCREEN_WIDTH - radius:
        player["x"] = settings.SCREEN_WIDTH - radius

    if player["y"] < radius:
        player["y"] = radius
    elif player["y"] > settings.SCREEN_HEIGHT - radius:
        player["y"] = settings.SCREEN_HEIGHT - radius


# Oyuncuyu çizer. Resimler yüklendiyse animasyonlu resmi, yoksa yeşil kare çizer.
# Çizim sol üst köşeden yapılır. player["x"], player["y"] merkez olduğu için
# genişliğin ve yüksekliğin yarısını çıkarıyoruz.
def draw_player(screen, player, frames, now):
    if len(frames) > 0:
        step = now // settings.PLAYER_ANIMATION_DELAY      # kaçıncı animasyon adımındayız
        if player["is_moving"]:
            # Her adımda bir sonraki kareye geçer, son kareden sonra % ile başa döner
            index = step % len(frames)
        elif step % settings.PLAYER_BLINK_EVERY == 0:
            index = len(frames) - 1     # dururken ara sıra son kare (göz kırpma)
        else:
            index = 0                   # dururken ilk kare
        image = frames[index]
        if player["facing_left"]:
            image = pygame.transform.flip(image, True, False)     # sola bakıyorsa yatay çevir
        screen.blit(image, (player["x"] - image.get_width() / 2, player["y"] - image.get_height() / 2))
    else:
        size = settings.PLAYER_SIZE
        pygame.draw.rect(screen, settings.GREEN, (player["x"] - size / 2, player["y"] - size / 2, size, size))


# ---------------- Düşmanlar ----------------

# Ekranın rastgele bir kenarının hemen dışında yeni bir düşman oluşturur.
# Düşmanın canı ve hızı dalgaya ve zorluğa göre artar.
# difficulty verilmezse varsayılan olarak 2 (normal) kullanılır.
def create_enemy(wave, difficulty=2):
    side = random.choice(["top", "bottom", "left", "right"])   # hangi kenardan doğacak

    # Düşman ekranın biraz dışında doğar, sonra yürüyerek içeri girer
    if side == "top":
        x = random.randint(0, settings.SCREEN_WIDTH)
        y = -settings.ENEMY_RADIUS
    elif side == "bottom":
        x = random.randint(0, settings.SCREEN_WIDTH)
        y = settings.SCREEN_HEIGHT + settings.ENEMY_RADIUS
    elif side == "left":
        x = -settings.ENEMY_RADIUS
        y = random.randint(0, settings.SCREEN_HEIGHT)
    else:   # "right"
        x = settings.SCREEN_WIDTH + settings.ENEMY_RADIUS
        y = random.randint(0, settings.SCREEN_HEIGHT)

    multiplier = settings.DIFFICULTY_MULTIPLIERS[difficulty]
    # Can ondalıklı olabilir (ör. 2.6): mermiler canı 0'ın altına indirince düşman ölür
    hp = (settings.ENEMY_BASE_HP + wave // 2) * multiplier                                     # (1 + wave // 2) * çarpan
    speed = (settings.ENEMY_BASE_SPEED + settings.ENEMY_SPEED_PER_WAVE * wave) * multiplier
    # Her düşmanın hızı biraz farklı olsun (%80 - %120): hızlılar öne çıkar, hepsi tek yığın olmaz
    speed = speed * random.uniform(0.8, 1.2)

    enemy = {
        "x": x,
        "y": y,
        "hp": hp,
        "speed": speed,
        "type": random.choice(settings.ENEMY_TYPES),    # hangi meyve (sadece görünüş, can/hız aynı)
        "frame_index": random.randint(0, settings.ENEMY_FRAME_COUNT - 1),   # başlangıç karesi (0-7): hepsi aynı anda adım atmasın
    }
    return enemy


# Düşmanların kaç milisaniyede bir doğacağını hesaplar.
# Dalga arttıkça aralık kısalır ama SPAWN_INTERVAL_MIN'in altına inmez.
def get_spawn_interval(wave, difficulty=2):
    interval = settings.SPAWN_INTERVAL_START - settings.SPAWN_INTERVAL_DECREASE * (wave - 1)
    if interval < settings.SPAWN_INTERVAL_MIN:
        interval = settings.SPAWN_INTERVAL_MIN
    # Zor oyunda çarpan büyük olduğu için aralık kısalır (daha sık doğar)
    return interval / settings.DIFFICULTY_MULTIPLIERS[difficulty]


# Aynı anda birden fazla düşman doğurup listeye ekler.
# Dalga ilerledikçe aynı anda doğan düşman sayısı artar.
def spawn_enemies(enemies, wave, difficulty=2):
    count = 1 + wave // settings.WAVES_PER_EXTRA_ENEMY
    for i in range(count):
        enemies.append(create_enemy(wave, difficulty))


# Her düşmanı oyuncuya doğru kendi hızıyla bir adım yürütür.
def move_enemies(enemies, player):
    for enemy in enemies:
        dx = player["x"] - enemy["x"]
        dy = player["y"] - enemy["y"]
        dist = distance(enemy["x"], enemy["y"], player["x"], player["y"])
        if dist > 0:    # sıfıra bölme hatası olmasın diye kontrol
            # (dx / dist, dy / dist) birim vektördür: sadece yönü gösterir, uzunluğu 1'dir
            enemy["x"] += dx / dist * enemy["speed"]
            enemy["y"] += dy / dist * enemy["speed"]


# Bütün düşmanları çizer. Resimler yüklendiyse animasyonlu meyveyi, yoksa kırmızı daire çizer.
# enemy_frames bir dictionary'dir: {"plum": [kareler], "apple": [kareler], ...}
def draw_enemies(screen, enemies, enemy_frames, now):
    for enemy in enemies:
        frames = enemy_frames[enemy["type"]]    # bu düşmanın türüne ait kareler
        if len(frames) > 0:
            # Her düşman kendi başlangıç karesinden (frame_index) saymaya başlar
            index = (now // settings.ENEMY_ANIMATION_DELAY + enemy["frame_index"]) % len(frames)
            image = frames[index]
            screen.blit(image, (enemy["x"] - image.get_width() / 2, enemy["y"] - image.get_height() / 2))
        else:
            pygame.draw.circle(screen, settings.RED, (enemy["x"], enemy["y"]), settings.ENEMY_RADIUS)


# ---------------- Otomatik ateş ve mermiler ----------------

# Bütün düşmanlara bakar, oyuncuya en yakın olanı döndürür.
# Bu fonksiyon sadece listede en az 1 düşman varken çağrılır.
def find_nearest_enemy(player, enemies):
    nearest = enemies[0]    # başlangıçta ilk düşmanı en yakın kabul et
    nearest_dist = distance(player["x"], player["y"], nearest["x"], nearest["y"])
    for enemy in enemies:
        dist = distance(player["x"], player["y"], enemy["x"], enemy["y"])
        if dist < nearest_dist:     # daha yakın bir düşman bulduk
            nearest_dist = dist
            nearest = enemy
    return nearest


# Oyuncunun yerinden hedef düşmana doğru giden bir mermi oluşturur.
# Mermi yönünü sadece ateşlendiği anda alır, sonra düz gider.
def create_bullet(player, target):
    dx = target["x"] - player["x"]
    dy = target["y"] - player["y"]
    dist = distance(player["x"], player["y"], target["x"], target["y"])
    if dist == 0:
        dist = 1    # sıfıra bölme hatası olmasın
    bullet = {
        "x": player["x"],
        "y": player["y"],
        "vx": dx / dist * settings.BULLET_SPEED,    # x yönündeki hız
        "vy": dy / dist * settings.BULLET_SPEED,    # y yönündeki hız
    }
    return bullet


# Atış zamanı geldiyse en yakın düşmana bir mermi atar.
def auto_shoot(player, enemies, bullets, now):
    # fire_interval saniye, now milisaniye olduğu için 1000 ile çarpıyoruz
    if now - player["last_shot_time"] >= player["fire_interval"] * 1000:
        if len(enemies) > 0:    # ekranda en az 1 düşman varsa ateş et
            target = find_nearest_enemy(player, enemies)
            bullets.append(create_bullet(player, target))
            player["last_shot_time"] = now


# Mermileri ilerletir, ekran dışına çıkanları listeden siler.
def move_bullets(bullets):
    # Listeden eleman silerken listenin kopyası ([:]) üzerinde dolaşıyoruz.
    # Yoksa bir eleman silinince sıradaki eleman atlanır.
    for bullet in bullets[:]:
        bullet["x"] += bullet["vx"]
        bullet["y"] += bullet["vy"]
        if bullet["x"] < 0 or bullet["x"] > settings.SCREEN_WIDTH or bullet["y"] < 0 or bullet["y"] > settings.SCREEN_HEIGHT:
            bullets.remove(bullet)


# Bütün mermileri ekrana çizer (küçük sarı daire).
def draw_bullets(screen, bullets):
    for bullet in bullets:
        pygame.draw.circle(screen, settings.YELLOW, (bullet["x"], bullet["y"]), settings.BULLET_RADIUS)


# ---------------- Çarpışmalar ----------------

# Bir düşman öldüğünde çağrılır. Her düşman altın vermez:
# GOLD_DROP_CHANCE yüzde ihtimalle oyuncuya 1 altın verir.
def on_enemy_killed(player):
    if random.randint(1, 100) <= settings.GOLD_DROP_CHANCE:    # 1-100 arası rastgele sayı (zar atmak gibi)
        player["gold"] += 1
        player["total_gold"] += 1


# Mermilerin düşmanlara değip değmediğini kontrol eder.
# Değen mermi silinir ve düşmanın canı azalır. Canı biten düşman da silinir.
def check_bullet_hits(bullets, enemies, player):
    for bullet in bullets[:]:
        for enemy in enemies[:]:
            if is_colliding(bullet["x"], bullet["y"], settings.BULLET_RADIUS,
                            enemy["x"], enemy["y"], settings.ENEMY_RADIUS):
                enemy["hp"] -= player["damage"]
                bullets.remove(bullet)
                # İç içe if: mermi değdi, peki düşman öldü mü?
                if enemy["hp"] <= 0:
                    enemies.remove(enemy)
                    on_enemy_killed(player)
                break   # bu mermi kullanıldı, diğer düşmanlara bakmaya gerek yok


# Düşmanların oyuncuya değip değmediğini kontrol eder.
# Değerse oyuncu 1 can kaybeder ve 1 saniye dokunulmaz olur
# (yoksa her karede can gider ve oyuncu anında ölür).
def check_player_hit(player, enemies, now):
    if now - player["last_hit_time"] >= settings.INVULNERABLE_TIME:    # dokunulmazlık bitti mi?
        for enemy in enemies:
            if is_colliding(player["x"], player["y"], settings.PLAYER_RADIUS,
                            enemy["x"], enemy["y"], settings.ENEMY_RADIUS):
                player["hp"] -= 1
                player["last_hit_time"] = now
                break   # bu karede sadece 1 can gitsin


# ---------------- Market ----------------

# Marketten bir özellik satın almayı dener.
# key: basılan tuş ("1", "2", ...). Sonucu anlatan bir mesaj (str) döndürür.
def buy_upgrade(player, key):
    if key not in settings.SHOP_ITEMS:
        return "Invalid key! Press a key from 1 to 5."
    if key == "2" and player["speed"] >= settings.MAX_PLAYER_SPEED:
        return "Speed is already at max!"
    if key == "3" and player["fire_interval"] <= settings.MIN_FIRE_INTERVAL:
        return "Rapid fire is already at max!"
    if key == "4" and player["max_hp"] >= settings.MAX_PLAYER_HP:
        return "Health is already at max!"
    if key == "5" and player["hp"] == player["max_hp"]:
        return "HP is already full!"

    item = settings.SHOP_ITEMS[key]     # fiyatı tablodan okuyoruz, uzun if-elif zincirine gerek yok
    if player["gold"] < item["price"]:
        return "Not enough gold!"

    player["gold"] -= item["price"]
    if key == "1":
        player["damage"] += 1
    elif key == "2":
        player["speed"] += 1
    elif key == "3":
        player["fire_interval"] -= 0.1
        if player["fire_interval"] < settings.MIN_FIRE_INTERVAL:     # alt sınırın altına inmesin
            player["fire_interval"] = settings.MIN_FIRE_INTERVAL
    elif key == "4":
        player["max_hp"] += 3
        player["hp"] += 3           # mevcut can da 3 artar
    else:   # "5"
        player["hp"] = player["max_hp"]
    return "Bought: " + item["name"]


# ---------------- Ekranlar ----------------

# Oyun sırasında sol üstte can, altın, dalga ve kalan süreyi yazar.
def draw_hud(screen, player, wave, time_left):
    draw_text(screen, f"HP: {player['hp']}/{player['max_hp']}", 10, 10, settings.WHITE, 24)
    draw_text(screen, f"Gold: {player['gold']}", 10, 40, settings.YELLOW, 24)
    draw_text(screen, f"Wave: {wave}", 10, 70, settings.WHITE, 24)
    draw_text(screen, f"Time left: {time_left}", 10, 100, settings.WHITE, 24)


# Market ekranını çizer: üstte başlık ve altın, ortada 5 özellik kartı,
# altta oyuncunun değerleri, son mesaj ve ENTER düğmesi.
# (Arka plan main.py'de çizilir, burada sadece karartılır.)
def draw_shop(screen, player, wave, message):
    center_x = settings.SCREEN_WIDTH / 2        # ekranın ortası (400)

    # Arka planı karart: siyah bir yüzeyi yarı saydam yapıp ekranın üstüne koyuyoruz
    shadow = pygame.Surface(settings.SCREEN_SIZE)   # yeni yüzey siyah renkle başlar
    shadow.set_alpha(170)                           # 0 = tamamen saydam, 255 = tamamen koyu
    screen.blit(shadow, (0, 0))

    # Başlık ve oyuncunun adı
    draw_text(screen, "SHOP", center_x, 15, settings.YELLOW, 60, True)
    draw_text(screen, f"Well done {player['name']}, wave {wave} cleared!", center_x, 88, settings.WHITE, 22, True)

    # Sağ üstte altın: sarı bir para (daire) ve yanında miktarı
    pygame.draw.rect(screen, settings.CARD_COLOR, (655, 25, 120, 46), border_radius=23)
    pygame.draw.circle(screen, settings.YELLOW, (680, 48), 13)
    draw_text(screen, f"{player['gold']}", 702, 31, settings.YELLOW, 28)

    # 5 kart yan yana: her kart 140 piksel genişliğinde, aralarında 12 piksel boşluk
    x = 26
    for key, item in settings.SHOP_ITEMS.items():
        card_center = x + 70        # kartın ortası
        # Altın yetiyorsa kart yeşil çerçeveli ve fiyat sarı, yetmiyorsa ikisi de gri
        if player["gold"] >= item["price"]:
            border_color = settings.GREEN
            price_color = settings.YELLOW
        else:
            border_color = settings.GRAY
            price_color = settings.GRAY
        pygame.draw.rect(screen, settings.CARD_COLOR, (x, 135, 140, 225), border_radius=14)    # kartın içi
        pygame.draw.rect(screen, border_color, (x, 135, 140, 225), 3, border_radius=14)       # kartın çerçevesi (3 piksel)
        pygame.draw.circle(screen, item["color"], (card_center, 185), 30)    # renkli daire ...
        draw_text(screen, key, card_center, 166, settings.WHITE, 34, True)   # ... içinde basılacak tuş
        draw_text(screen, item["name"], card_center, 230, settings.WHITE, 24, True)
        draw_text(screen, item["description"], card_center, 266, settings.GRAY, 17, True)
        pygame.draw.circle(screen, price_color, (card_center - 14, 330), 10)        # küçük para
        draw_text(screen, f"{item['price']}", card_center + 2, 315, price_color, 28)
        x += 152        # sonraki kart: 140 genişlik + 12 boşluk

    # Oyuncunun şu anki değerleri (:.2f -> virgülden sonra 2 basamak)
    pygame.draw.rect(screen, settings.CARD_COLOR, (26, 380, 748, 50), border_radius=14)
    stats = f"HP: {player['hp']}/{player['max_hp']}     Damage: {player['damage']}     Speed: {player['speed']}     Fire delay: {player['fire_interval']:.2f}s"
    draw_text(screen, stats, center_x, 392, settings.WHITE, 22, True)

    # Mesaj yoksa nasıl alışveriş yapılacağını hatırlat
    if message == "":
        draw_text(screen, "Press 1-5 to buy an upgrade", center_x, 450, settings.GRAY, 24, True)
    else:
        draw_text(screen, message, center_x, 450, settings.YELLOW, 26, True)

    # ENTER düğmesi (yuvarlak köşeli yeşil kutu)
    pygame.draw.rect(screen, settings.GREEN, (center_x - 150, 505, 300, 54), border_radius=27)
    draw_text(screen, "ENTER: next wave", center_x, 518, settings.BACKGROUND_COLOR, 28, True)


# Oyun bitti ekranını çizer.
def draw_game_over(screen, player, wave):
    screen.fill(settings.BACKGROUND_COLOR)
    draw_text(screen, "GAME OVER", 200, 110, settings.RED, 72)
    draw_text(screen, f"Player: {player['name']}", 200, 230, settings.WHITE, 30)
    draw_text(screen, f"Wave reached: {wave}", 200, 275, settings.WHITE, 30)
    draw_text(screen, f"Total gold: {player['total_gold']}", 200, 320, settings.YELLOW, 30)
    draw_text(screen, "R: restart     ESC: quit", 200, 420, settings.GRAY, 28)


# Oyun kapanınca konsola kısa bir özet yazar (f-string ile).
def print_summary(player, wave, difficulty):
    print("===== GAME SUMMARY =====")
    print(f"Player: {player['name']}")
    print(f"Difficulty: {settings.DIFFICULTY_NAMES[difficulty]}")
    print(f"Wave reached: {wave}")
    print(f"Total gold earned: {player['total_gold']}")
