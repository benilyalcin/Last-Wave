# ============================================================
# main.py
# Oyunun ana dosyası: girdileri alır, pencereyi açar ve oyun döngüsünü çalıştırır.
# Oyunun mantığı functions.py içindeki fonksiyonlardadır.
# Çalıştırmak için:  python main.py
# ============================================================

import pygame
import settings     # sabitler (ekran boyutu, renkler, ...)
import functions    # oyunun fonksiyonları

# ---------------- Konsoldan giriş (pencere açılmadan önce) ----------------
print("===== LAST WAVE =====")
name = functions.ask_name()                 # str

# ---------------- Pencere ----------------
pygame.init()
screen = pygame.display.set_mode(settings.SCREEN_SIZE)     # 800x600 pencere
pygame.display.set_caption(settings.GAME_TITLE)
clock = pygame.time.Clock()                                # FPS'i sabitlemek için saat
functions.play_music()                                     # arka plan müziği (dosya yoksa müziksiz)

# Resimleri yükle. Dosyalar yoksa boş liste gelir ve oyun şekil çizer.
# Resmin yüksekliği = çarpışma çapı x IMAGE_SCALE
player_frames = functions.load_images("player_walk", settings.PLAYER_FRAME_COUNT,
                                      settings.PLAYER_SIZE * settings.IMAGE_SCALE)
enemy_frames = {}       # dictionary: anahtar meyve türü, değer o meyvenin kare listesi
for enemy_type in settings.ENEMY_TYPES:
    enemy_frames[enemy_type] = functions.load_images(enemy_type + "_walk", settings.ENEMY_FRAME_COUNT,
                                                     settings.ENEMY_RADIUS * 2 * settings.IMAGE_SCALE)
# Arka plan kareleri pencere yüksekliğine göre ölçeklenir (800x600 zaten pencereyle aynı)
background_frames = functions.load_images("background", settings.BACKGROUND_FRAME_COUNT,
                                          settings.SCREEN_HEIGHT)

# ---------------- Oyun değişkenleri ----------------
player = functions.create_player(name)
wave = 1                    # kaçıncı dalgadayız
enemies = []                # her eleman bir düşman dictionary'si
bullets = []                # oyuncunun mermileri (her eleman bir dictionary)
enemy_bullets = []          # çileklerin mermileri
state = "playing"           # ekran durumu: "playing", "shop" veya "game_over"
wave_start_time = 0         # dalganın başladığı zaman (ms)
last_spawn_time = 0         # en son düşman doğduğu zaman (ms)
shop_message = ""           # markette gösterilecek son mesaj
message_time = 0            # mesajın verildiği zaman (ms)
running = True              # bool: False olunca oyun döngüsü biter

# ---------------- Oyun döngüsü ----------------
# Her tur = 1 kare: olayları oku -> güncelle -> çiz
while running:
    now = pygame.time.get_ticks()       # pygame başladığından beri geçen süre (ms)

    # 1) Olaylar: pencere kapatma ve tuşa basma
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.KEYDOWN:
            if state == "shop":
                if event.key == pygame.K_RETURN:        # ENTER: sonraki dalgaya geç
                    wave += 1
                    wave_start_time = now
                    last_spawn_time = now
                    shop_message = ""
                    state = "playing"
                else:                                   # diğer tuşlar: satın almayı dene
                    shop_message = functions.buy_upgrade(player, event.unicode, wave)
                    message_time = now

            elif state == "game_over":
                if event.key == pygame.K_r:             # R: her şeyi sıfırla, yeniden başla
                    player = functions.create_player(name)
                    wave = 1
                    enemies.clear()
                    bullets.clear()
                    enemy_bullets.clear()
                    wave_start_time = now
                    last_spawn_time = now
                    state = "playing"
                elif event.key == pygame.K_ESCAPE:      # ESC: oyundan çık
                    running = False

    # 2) Güncelleme ve çizim: hangi ekrandaysak onu yap
    if state == "playing":
        keys = pygame.key.get_pressed()             # o an basılı olan tuşlar
        functions.move_player(player, keys)

        # Yeterli süre geçtiyse yeni bir düşman doğur
        if now - last_spawn_time >= functions.get_spawn_interval(wave):
            enemies.append(functions.create_enemy(wave))
            last_spawn_time = now
        functions.move_enemies(enemies, player)

        functions.auto_shoot(player, enemies, bullets, now)    # silah kendiliğinden ateş eder
        functions.move_bullets(bullets)
        functions.enemies_shoot(enemies, player, enemy_bullets, wave)   # çilekler ateş eder
        functions.move_bullets(enemy_bullets)

        functions.check_bullet_hits(bullets, enemies, player)
        functions.check_player_hit(player, enemies, now)
        functions.check_enemy_bullet_hits(enemy_bullets, player, now)

        # Kalan süre (saniye): dalga süresinden geçen saniyeyi çıkar
        time_left = settings.WAVE_DURATION - (now - wave_start_time) // 1000

        if player["hp"] <= 0:           # can bitti -> oyun bitti
            state = "game_over"
        elif time_left <= 0:            # süre bitti -> ekranı temizle, markete geç
            enemies.clear()
            bullets.clear()
            enemy_bullets.clear()
            state = "shop"

        functions.draw_background(screen, background_frames, now)
        functions.draw_enemies(screen, enemies, enemy_frames, now)
        functions.draw_bullets(screen, bullets, settings.YELLOW)
        functions.draw_bullets(screen, enemy_bullets, settings.RED)
        functions.draw_player(screen, player, player_frames, now)
        functions.draw_hud(screen, player, wave, time_left)

    elif state == "shop":
        # Mesaj kısa bir süre ekranda kalsın, sonra silinsin
        if now - message_time > settings.MESSAGE_DURATION:
            shop_message = ""
        functions.draw_background(screen, background_frames, now)    # market, rüzgarlı ormanın üstünde açılır
        functions.draw_shop(screen, player, wave, shop_message, enemy_frames)

    else:   # state == "game_over"
        functions.draw_background(screen, background_frames, now)
        functions.draw_game_over(screen, player, wave, player_frames)

    pygame.display.flip()       # çizilenleri ekrana yansıt
    clock.tick(settings.FPS)    # döngü saniyede en fazla 60 kez döner

# ---------------- Çıkış ----------------
pygame.quit()
functions.print_summary(player, wave)
