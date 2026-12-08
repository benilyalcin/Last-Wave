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


# Arka plan müziğini başlatır.
# Müzik dosyası yoksa veya bilgisayarda ses sistemi açılamadıysa oyun müziksiz çalışır (çökmez).
def play_music():
    if os.path.exists(settings.MUSIC_FILE) and pygame.mixer.get_init():
        pygame.mixer.music.load(settings.MUSIC_FILE)
        pygame.mixer.music.set_volume(settings.MUSIC_VOLUME)
        pygame.mixer.music.play(-1)     # -1: müzik bitince baştan başlar (sonsuz tekrar)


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
# Hasar aldıktan sonraki dokunulmazlık süresinde oyuncu yanıp söner (can kaybını fark edelim diye).
def draw_player(screen, player, frames, now):
    visible = True
    if player["last_hit_time"] > 0 and now - player["last_hit_time"] < settings.INVULNERABLE_TIME:
        # İç içe if: yeni hasar aldı mı? -> aldıysa 100 ms görünür, 100 ms görünmez
        if (now // settings.HURT_BLINK_DELAY) % 2 == 0:
            visible = False

    if visible:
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
# Düşmanın canı ve hızı dalga ilerledikçe artar.
def create_enemy(wave):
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

    # Rastgele bir meyve seç ve o meyvenin özelliklerini tablodan al
    enemy_type = random.choice(settings.SPAWN_POOL)     # torbadan rastgele bir isim çek
    stats = settings.ENEMY_TYPES[enemy_type]

    # Can ondalıklı olabilir (ör. 0.5): mermiler canı 0'ın altına indirince düşman ölür
    hp = (settings.ENEMY_BASE_HP + wave // settings.WAVES_PER_EXTRA_HP) * stats["hp"]          # (1 + wave // 3) * meyve çarpanı
    speed = (settings.ENEMY_BASE_SPEED + settings.ENEMY_SPEED_PER_WAVE * wave) * stats["speed"]
    # Her düşmanın hızı biraz farklı olsun (%80 - %120): hızlılar öne çıkar, hepsi tek yığın olmaz
    speed = speed * random.uniform(0.8, 1.2)

    enemy = {
        "x": x,
        "y": y,
        "hp": hp,
        "speed": speed,
        "vx": 0,                            # her karede x ve y yönünde ne kadar ilerlediği
        "vy": 0,                            # (move_enemies günceller, erik hücumda bunu kullanır)
        "has_shot": False,                  # çilek ilk atışını yaptı mı (ekrana girince hemen ateş eder)
        "type": enemy_type,                 # hangi meyve (resmi çizerken kullanılır)
        "charges": stats["charges"],        # yakına gelince dümdüz hücum eder mi
        "shoots": stats["shoots"],          # uzaktan ateş eder mi
        "frame_index": random.randint(0, settings.ENEMY_FRAME_COUNT - 1),   # başlangıç karesi (0-7): hepsi aynı anda adım atmasın
    }
    return enemy


# Düşmanların kaç milisaniyede bir doğacağını hesaplar.
# Dalga arttıkça aralık kısalır ama SPAWN_INTERVAL_MIN'in altına inmez.
def get_spawn_interval(wave):
    interval = settings.SPAWN_INTERVAL_START - settings.SPAWN_INTERVAL_DECREASE * (wave - 1)
    if interval < settings.SPAWN_INTERVAL_MIN:
        interval = settings.SPAWN_INTERVAL_MIN
    return interval


# Her düşmanı oyuncuya doğru kendi hızıyla bir adım yürütür.
# Nişancılar (çilek) oyuncuya SHOOTER_RANGE'den fazla yaklaşmaz, uzaktan ateş eder.
# Hücumcular (erik) oyuncuya CHARGE_RANGE kadar yaklaşınca son yönünde dümdüz atılır.
def move_enemies(enemies, player):
    for enemy in enemies:
        dx = player["x"] - enemy["x"]
        dy = player["y"] - enemy["y"]
        dist = distance(enemy["x"], enemy["y"], player["x"], player["y"])
        if enemy["shoots"] and dist < settings.SHOOTER_RANGE:
            continue    # nişancı yeterince yakın: yürümeyi atla, olduğu yerden ateş etsin
        if enemy["charges"] and dist < settings.CHARGE_RANGE:
            # Erik hücumda: yönünü artık değiştirmez, aynı yönde hızlıca koşar.
            # Duran oyuncuya çarpar; yana kaçan oyuncunun yanından geçip gider.
            enemy["x"] += enemy["vx"] * settings.CHARGE_MULTIPLIER
            enemy["y"] += enemy["vy"] * settings.CHARGE_MULTIPLIER
        elif dist > 0:    # sıfıra bölme hatası olmasın diye kontrol
            # (dx / dist, dy / dist) birim vektördür: sadece yönü gösterir, uzunluğu 1'dir
            # Hız vektörü kaydedilir; erik hücuma geçince bu yönde koşar
            enemy["vx"] = dx / dist * enemy["speed"]
            enemy["vy"] = dy / dist * enemy["speed"]
            enemy["x"] += enemy["vx"]
            enemy["y"] += enemy["vy"]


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


# Ateş edenin (oyuncu veya düşman) yerinden hedefe doğru giden bir mermi oluşturur.
# Mermi yönünü sadece ateşlendiği anda alır, sonra düz gider.
# speed verilmezse oyuncu mermisinin hızı kullanılır (varsayılan argüman).
def create_bullet(shooter, target, speed=settings.BULLET_SPEED):
    dx = target["x"] - shooter["x"]
    dy = target["y"] - shooter["y"]
    dist = distance(shooter["x"], shooter["y"], target["x"], target["y"])
    if dist == 0:
        dist = 1    # sıfıra bölme hatası olmasın
    bullet = {
        "x": shooter["x"],
        "y": shooter["y"],
        "vx": dx / dist * speed,    # x yönündeki hız
        "vy": dy / dist * speed,    # y yönündeki hız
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


# Ateş eden düşmanlar (çilekler) oyuncuya doğru yavaş mermiler atar.
# Ekrana girer girmez ilk atışı yapar, sonra her karede 1 / ENEMY_SHOOT_CHANCE ihtimalle
# tekrar ateş eder (zar atmak gibi).
def enemies_shoot(enemies, player, enemy_bullets, wave):
    # Her ENEMY_BULLETS_EVERY dalgada bir, bir atıştaki mermi sayısı 1 artar (1, 2, 3 ...)
    # ve mermiler biraz hızlanır (2.5, 3.0, 3.5 ...)
    bullet_count = 1 + wave // settings.ENEMY_BULLETS_EVERY
    bullet_speed = settings.ENEMY_BULLET_SPEED + settings.ENEMY_BULLET_SPEED_INCREASE * (wave // settings.ENEMY_BULLETS_EVERY)
    for enemy in enemies:
        # Düşman ekranın içinde mi? (kenarın dışındayken ateş etmez)
        on_screen = enemy["x"] >= 0 and enemy["x"] <= settings.SCREEN_WIDTH and enemy["y"] >= 0 and enemy["y"] <= settings.SCREEN_HEIGHT
        if enemy["shoots"] and on_screen:
            # İlk atış ekrana girer girmez yapılır, sonrakiler rastgele aralıklarla
            if enemy["has_shot"] == False or random.randint(1, settings.ENEMY_SHOOT_CHANCE) == 1:
                enemy["has_shot"] = True
                dx = player["x"] - enemy["x"]
                dy = player["y"] - enemy["y"]
                dist = distance(enemy["x"], enemy["y"], player["x"], player["y"])
                if dist > 0:    # sıfıra bölme hatası olmasın
                    for i in range(bullet_count):
                        # Mermiler oyuncunun biraz soluna ve sağına nişan alır, yelpaze gibi açılır.
                        # (-dy / dist, dx / dist): oyuncuya giden yöne dik (90 derece) birim vektör
                        shift = (i - (bullet_count - 1) / 2) * settings.ENEMY_BULLET_SPREAD
                        target = {"x": player["x"] - dy / dist * shift, "y": player["y"] + dx / dist * shift}
                        enemy_bullets.append(create_bullet(enemy, target, bullet_speed))


# Mermileri ilerletir, ekran dışına çıkanları listeden siler.
# Hem oyuncunun hem düşmanların mermileri için kullanılır.
def move_bullets(bullets):
    # Listeden eleman silerken listenin kopyası ([:]) üzerinde dolaşıyoruz.
    # Yoksa bir eleman silinince sıradaki eleman atlanır.
    for bullet in bullets[:]:
        bullet["x"] += bullet["vx"]
        bullet["y"] += bullet["vy"]
        if bullet["x"] < 0 or bullet["x"] > settings.SCREEN_WIDTH or bullet["y"] < 0 or bullet["y"] > settings.SCREEN_HEIGHT:
            bullets.remove(bullet)


# Bütün mermileri verilen renkte küçük daire olarak çizer
# (oyuncunun mermileri sarı, düşmanlarınki kırmızı).
def draw_bullets(screen, bullets, color):
    for bullet in bullets:
        # Önce biraz büyük koyu bir daire (kenar), sonra üstüne renkli mermi: çimenin üstünde net görünür
        pygame.draw.circle(screen, settings.BACKGROUND_COLOR, (bullet["x"], bullet["y"]), settings.BULLET_RADIUS + 2)
        pygame.draw.circle(screen, color, (bullet["x"], bullet["y"]), settings.BULLET_RADIUS)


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


# Düşman mermilerinin oyuncuya değip değmediğini kontrol eder.
# Değen mermi silinir. Oyuncu dokunulmaz değilse 1 can kaybeder.
def check_enemy_bullet_hits(enemy_bullets, player, now):
    for bullet in enemy_bullets[:]:
        if is_colliding(bullet["x"], bullet["y"], settings.BULLET_RADIUS,
                        player["x"], player["y"], settings.PLAYER_RADIUS):
            enemy_bullets.remove(bullet)
            # İç içe if: mermi değdi, peki oyuncu şu an dokunulmaz mı?
            if now - player["last_hit_time"] >= settings.INVULNERABLE_TIME:
                player["hp"] -= 1
                player["last_hit_time"] = now


# ---------------- Market ----------------

# Bir özelliğin o anki fiyatını hesaplar:
# - Heal her HEAL_PRICE_DROP_EVERY dalgada bir ucuzlar: 10 -> 6 -> 3 (MIN_HEAL_PRICE'ın altına inmez)
# - diğer özellikler her PRICE_INCREASE_EVERY dalgada bir pahalanır. Örnek: Power 4 -> 5 -> 6 ...
def get_price(key, wave):
    if key == "5":      # Heal
        price = settings.SHOP_ITEMS[key]["price"] - settings.HEAL_PRICE_DROP * (wave // settings.HEAL_PRICE_DROP_EVERY)
        if price < settings.MIN_HEAL_PRICE:
            price = settings.MIN_HEAL_PRICE
    else:               # diğer özellikler
        price = settings.SHOP_ITEMS[key]["price"] + settings.PRICE_INCREASE * (wave // settings.PRICE_INCREASE_EVERY)
    return price


# Marketten bir özellik satın almayı dener.
# key: basılan tuş ("1", "2", ...). Sonucu anlatan bir mesaj (str) döndürür.
def buy_upgrade(player, key, wave):
    if key not in settings.SHOP_ITEMS:
        return "Invalid key! Press a key from 1 to 5."
    if key == "2" and player["speed"] >= settings.MAX_PLAYER_SPEED:
        return "Speed is already at max!"
    # + 0.01 payı: ondalıklı sayılarda küçük hata olur (0.75 - 0.4 = 0.3500000000000001 çıkar)
    if key == "3" and player["fire_interval"] <= settings.MIN_FIRE_INTERVAL + 0.01:
        return "Rapid fire is already at max!"
    if key == "4" and player["max_hp"] >= settings.MAX_PLAYER_HP:
        return "Health is already at max!"
    if key == "5" and player["hp"] == player["max_hp"]:
        return "HP is already full!"

    item = settings.SHOP_ITEMS[key]     # özelliğin adı tablodan gelir
    price = get_price(key, wave)        # fiyat dalgaya göre artar
    if player["gold"] < price:
        return "Not enough gold!"

    player["gold"] -= price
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


# Arka planı karartır: siyah bir yüzeyi yarı saydam yapıp ekranın üstüne koyar.
# Market ve oyun bitti ekranlarında kullanılır, böylece yazılar daha net okunur.
def draw_shadow(screen):
    shadow = pygame.Surface(settings.SCREEN_SIZE)   # yeni yüzey siyah renkle başlar
    shadow.set_alpha(170)                           # 0 = tamamen saydam, 255 = tamamen koyu
    screen.blit(shadow, (0, 0))


# Market kartındaki renkli dairenin içine, özelliğe uygun beyaz bir ikon çizer.
# key: kartın tuşu ("1"-"5"), (x, y): dairenin merkezi. İkonlar basit şekillerden oluşur.
def draw_icon(screen, key, x, y):
    white = settings.WHITE
    if key == "1":      # Güç: kılıç (bıçak, kabze ve sap çizgileri)
        pygame.draw.line(screen, white, (x - 8, y + 8), (x + 12, y - 12), 5)
        pygame.draw.line(screen, white, (x - 12, y + 1), (x - 1, y + 12), 4)
        pygame.draw.line(screen, white, (x - 8, y + 8), (x - 14, y + 14), 4)
    elif key == "2":    # Hız: şimşek (köşe noktaları verilen bir çokgen)
        pygame.draw.polygon(screen, white, [(x + 4, y - 16), (x - 9, y + 2), (x - 1, y + 2),
                                            (x - 4, y + 16), (x + 9, y - 3), (x + 1, y - 3)])
    elif key == "3":    # Seri atış: yan yana 3 mermi
        for i in range(3):
            pygame.draw.circle(screen, white, (x - 11 + i * 11, y), 5)
    elif key == "4":    # Can: kalp (iki daire + aşağı bakan üçgen)
        pygame.draw.circle(screen, white, (x - 6, y - 4), 7)
        pygame.draw.circle(screen, white, (x + 6, y - 4), 7)
        pygame.draw.polygon(screen, white, [(x - 13, y - 1), (x + 13, y - 1), (x, y + 13)])
    else:               # İyileş: artı işareti (iki dikdörtgen)
        pygame.draw.rect(screen, white, (x - 4, y - 12, 8, 24))
        pygame.draw.rect(screen, white, (x - 12, y - 4, 24, 8))


# Market ekranını çizer: üstte başlık ve altın, 5 özellik kartı, düşman rehberi,
# oyuncunun değerleri, son mesaj ve ENTER düğmesi.
# (Arka plan main.py'de çizilir, burada sadece karartılır.)
def draw_shop(screen, player, wave, message, enemy_frames):
    center_x = settings.SCREEN_WIDTH / 2        # ekranın ortası (400)
    draw_shadow(screen)

    # Başlık ve oyuncunun adı
    draw_text(screen, "SHOP", center_x, 8, settings.YELLOW, 52, True)
    draw_text(screen, f"Well done {player['name']}, wave {wave} cleared!", center_x, 70, settings.WHITE, 20, True)

    # Sağ üstte altın: sarı bir para (daire) ve yanında miktarı
    pygame.draw.rect(screen, settings.CARD_COLOR, (655, 18, 120, 44), border_radius=22)
    pygame.draw.circle(screen, settings.YELLOW, (680, 40), 12)
    draw_text(screen, f"{player['gold']}", 700, 24, settings.YELLOW, 26)

    # 5 kart yan yana: her kart 140 piksel genişliğinde, aralarında 12 piksel boşluk
    x = 26
    for key, item in settings.SHOP_ITEMS.items():
        card_center = x + 70        # kartın ortası
        price = get_price(key, wave)
        # Altın yetiyorsa kart yeşil çerçeveli ve fiyat sarı, yetmiyorsa ikisi de gri
        if player["gold"] >= price:
            border_color = settings.GREEN
            price_color = settings.YELLOW
        else:
            border_color = settings.GRAY
            price_color = settings.GRAY
        pygame.draw.rect(screen, settings.CARD_COLOR, (x, 100, 140, 172), border_radius=14)    # kartın içi
        pygame.draw.rect(screen, border_color, (x, 100, 140, 172), 3, border_radius=14)       # kartın çerçevesi (3 piksel)
        # Sol üst köşede basılacak tuş (küçük koyu daire içinde)
        pygame.draw.circle(screen, settings.BACKGROUND_COLOR, (x + 18, 118), 12)
        draw_text(screen, key, x + 18, 107, settings.WHITE, 18, True)
        # Ortada renkli daire ve içinde ikon
        pygame.draw.circle(screen, item["color"], (card_center, 134), 26)
        draw_icon(screen, key, card_center, 134)
        draw_text(screen, item["name"], card_center, 163, settings.WHITE, 22, True)
        draw_text(screen, item["effect"], card_center, 190, settings.GREEN, 18, True)
        draw_text(screen, item["flavor"], card_center, 212, settings.GRAY, 14, True)
        pygame.draw.circle(screen, price_color, (card_center - 14, 252), 9)         # küçük para
        draw_text(screen, f"{price}", card_center + 1, 239, price_color, 24)
        x += 152        # sonraki kart: 140 genişlik + 12 boşluk

    # Düşman rehberi: her meyvenin resmi, unvanı ve özelliği (ENEMY_TYPES tablosundan)
    pygame.draw.rect(screen, settings.CARD_COLOR, (26, 282, 748, 162), border_radius=14)
    draw_text(screen, "KNOW YOUR ENEMIES", center_x, 287, settings.GRAY, 16, True)
    x = 26
    for enemy_type, stats in settings.ENEMY_TYPES.items():
        card_center = x + 70
        frames = enemy_frames[enemy_type]
        if len(frames) > 0:
            image = frames[0]       # meyvenin ilk karesi
            screen.blit(image, (card_center - image.get_width() / 2, 306))
        else:
            pygame.draw.circle(screen, settings.RED, (card_center, 346), settings.ENEMY_RADIUS)
        draw_text(screen, stats["role"], card_center, 389, settings.YELLOW, 20, True)
        draw_text(screen, stats["info"], card_center, 414, settings.WHITE, 15, True)
        x += 152

    # Oyuncunun şu anki değerleri (:.2f -> virgülden sonra 2 basamak)
    pygame.draw.rect(screen, settings.CARD_COLOR, (26, 452, 748, 40), border_radius=14)
    player_stats = f"HP: {player['hp']}/{player['max_hp']}     Damage: {player['damage']}     Speed: {player['speed']}     Fire delay: {player['fire_interval']:.2f}s"
    draw_text(screen, player_stats, center_x, 460, settings.WHITE, 20, True)

    # Mesaj yoksa nasıl alışveriş yapılacağını hatırlat
    if message == "":
        draw_text(screen, "Press 1-5 to buy an upgrade", center_x, 500, settings.GRAY, 22, True)
    else:
        draw_text(screen, message, center_x, 500, settings.YELLOW, 22, True)

    # ENTER düğmesi (yuvarlak köşeli yeşil kutu)
    pygame.draw.rect(screen, settings.GREEN, (center_x - 140, 535, 280, 50), border_radius=25)
    draw_text(screen, "ENTER: next wave", center_x, 546, settings.BACKGROUND_COLOR, 26, True)


# Oyun bitti ekranını çizer: ortada bir kart, içinde başlık, bayılmış oyuncu, oyuncunun adı,
# ulaşılan dalga ve toplam altın kutuları, altta iki düğme.
# (Arka plan main.py'de çizilir, burada sadece karartılır.)
def draw_game_over(screen, player, wave, frames):
    center_x = settings.SCREEN_WIDTH / 2        # ekranın ortası (400)
    draw_shadow(screen)

    # Ortadaki kart: koyu iç, kırmızı çerçeve
    pygame.draw.rect(screen, settings.CARD_COLOR, (200, 50, 400, 460), border_radius=20)
    pygame.draw.rect(screen, settings.RED, (200, 50, 400, 460), 3, border_radius=20)
    draw_text(screen, "GAME OVER", center_x, 70, settings.RED, 64, True)

    # Bayılmış oyuncu: gözlerini kapattığı son kareyi 90 derece çevirip yere yatırıyoruz
    if len(frames) > 0:
        image = pygame.transform.rotate(frames[len(frames) - 1], 90)
        screen.blit(image, (center_x - image.get_width() / 2, 160))
    draw_text(screen, player["name"], center_x, 250, settings.WHITE, 30, True)

    # İki küçük kutu: solda ulaşılan dalga, sağda toplam altın
    pygame.draw.rect(screen, settings.BACKGROUND_COLOR, (225, 300, 165, 90), border_radius=14)
    pygame.draw.rect(screen, settings.BACKGROUND_COLOR, (410, 300, 165, 90), border_radius=14)
    draw_text(screen, "Wave", 307, 310, settings.GRAY, 20, True)
    draw_text(screen, f"{wave}", 307, 335, settings.WHITE, 40, True)
    draw_text(screen, "Gold", 492, 310, settings.GRAY, 20, True)
    draw_text(screen, f"{player['total_gold']}", 492, 335, settings.YELLOW, 40, True)

    # Düğmeler: R yeniden başlatır (yeşil), ESC çıkar (kırmızı)
    pygame.draw.rect(screen, settings.GREEN, (225, 420, 165, 54), border_radius=27)
    draw_text(screen, "R: Restart", 307, 433, settings.BACKGROUND_COLOR, 26, True)
    pygame.draw.rect(screen, settings.RED, (410, 420, 165, 54), border_radius=27)
    draw_text(screen, "ESC: Quit", 492, 433, settings.WHITE, 26, True)


# Oyun kapanınca konsola kısa bir özet yazar (f-string ile).
def print_summary(player, wave):
    print("===== GAME SUMMARY =====")
    print(f"Player: {player['name']}")
    print(f"Wave reached: {wave}")
    print(f"Total gold earned: {player['total_gold']}")
