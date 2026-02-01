import pygame 
from pygame.locals import *
import random #randomize NPCs' movements
import math 
import sys # Needed for escaping different game screens
import os 
import csv # Save highscore, Quiz 2, Save Wrong Answers
import json #Quiz 1
import tkinter as tk
from tkinter import filedialog # Insert Image
import time 
import shutil #Copy Player's Chosen Image
from datetime import datetime # Calculate Date to save to Highscore 
import subprocess # Needed for escaping different game screens
import imageio # Insert GIF

# ---------------- INIT ----------------
pygame.init()
tk_root = tk.Tk()
tk_root.withdraw()   # hide tkinter window
def save_profile_image(src_path):
    if not src_path:
        return ""

    os.makedirs("Player_image", exist_ok=True)
    base = os.path.basename(src_path)
    name, ext = os.path.splitext(base)
    filename = f"{name}_{int(time.time())}{ext}"#os.path.basename(src_path)
    dst_path = os.path.join("Player_image", filename)

    try:
        shutil.copy(src_path, dst_path)
    except Exception:
        pass

    return dst_path.replace("\\", "/")  # CSV-safe

def reset_game():
    global boss_hp, lois_hp, projectiles, drone_bullets
    global player_dx, player_dy, paused, total_paused_time
    global game_start_time, running
    boss_hp.hp = boss_hp.max_hp
    lois_hp.hp = lois_hp.max_hp
    projectiles.clear()
    drone_bullets.clear()
    player_dx = 0
    player_dy = 0
    paused = False
    total_paused_time = 0
    game_start_time = pygame.time.get_ticks()
    running = True
def load_easy_questions():
    qs = []
    with open("questions/easy_questions.csv", encoding="utf-8") as f:
        for line in f:
            q, ans = line.strip().rsplit(",", 1)
            qs.append((q, ans.strip().upper()))
    return qs
def is_valid_question(q):
    return (
        isinstance(q, dict)
        and "question" in q
        and "answer" in q
        and "options" in q
        and isinstance(q["options"], list)
        and len(q["options"]) > 0
    )



####Frofile choosing
menumother = "Main_Gameplay/menu.py" 
STATE_PROFILE = "profile"
STATE_GAME = "game"
player_name = ""
player_name_confirmed = False


profile_image = None
profile_image_rect = None

game_state = STATE_PROFILE
#game_start_time = pygame.time.get_ticks()
paused = False
pause_start_time = 0
total_paused_time = 0
music_playing = True 

QUIZ_COOLDOWN = 24500  # 5 seconds
last_quiz_time = -QUIZ_COOLDOWN

# ================= SCORE / PROFILE TRACKING =================
player_score = 0
quiz_right = 0
quiz_wrong = 0

# profile data (already chosen in profile screen)
player_name = "nameless"
player_image_path = ""

# game timing
game_start_time = None
game_end_time = None

# win flag
player_won = False

def save_highscore():
    if not player_won:
        return
    time_taken = (game_end_time - game_start_time) / 1000
    file_exists = os.path.exists("highscore.csv")
    with open("highscore.csv", "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow([
                "image", "profile", "score",
                "right answer", "wrong answer", "time"
            ])
        writer.writerow([
            player_image_path,
            player_name,
            player_score,
            quiz_right,
            quiz_wrong,
            round(time_taken, 2)
        ])
def log_wrong_answer(image_path, player_name, question_text):
    date_str = datetime.now().strftime("%Y/%m/%d")
    with open("wrong_answers.csv", "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([image_path, player_name, question_text, date_str])

def toggle_pause():
    global paused, pause_start_time, total_paused_time

    if not paused:
        # ---- ENTER PAUSE ----
        paused = True
        pause_start_time = pygame.time.get_ticks()
    else:
        # ---- EXIT PAUSE ----
        paused = False
        paused_duration = pygame.time.get_ticks() - pause_start_time
        total_paused_time += paused_duration
def resume_game():
    global paused, total_paused_time

    if paused:
        paused_duration = pygame.time.get_ticks() - pause_start_time
        total_paused_time += paused_duration
        paused = False




font = pygame.font.SysFont(None, 28)

def make_circle_image(surface, radius):
    size = radius * 2
    circle_surf = pygame.Surface((size, size), pygame.SRCALPHA)

    pygame.draw.circle(
        circle_surf,
        (255, 255, 255),
        (radius, radius),
        radius
    )

    surface = pygame.transform.smoothscale(surface, (size, size))
    surface.blit(circle_surf, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    return surface

def play_sound(path, loops=0):
    try:
        pygame.mixer.Sound(path).play(loops=loops)
    except Exception:
        pass
def death_sound():
    play_sound('media/lose2.mp3', loops=0)
def victory_sound():
    play_sound('media/victory2.mp3',loops=0)

def load_gif_frames(path, scale=1.0):
    frames = []
    gif = imageio.mimread(path)

    for frame in gif:
        mode = "RGBA" if frame.shape[2] == 4 else "RGB"

        surface = pygame.image.frombuffer(
            frame.tobytes(),
            frame.shape[1::-1],
            mode
        ).convert_alpha()

        if scale != 1.0:
            surface = pygame.transform.smoothscale(
                surface,
                (int(surface.get_width() * scale),
                 int(surface.get_height() * scale))
            )

        frames.append(surface)

    return frames


def profile_screen(screen):
    global skeleton_index
    global player_name, player_name_confirmed
    global profile_image, profile_image_rect
    global game_state, game_start_time
    global player_image_path
    font_title = pygame.font.SysFont(None, 48)
    font_ui = pygame.font.SysFont(None, 32)

    input_box = pygame.Rect(SCREEN_WIDTH//2 - 150, 230, 300, 40)
    image_box = pygame.Rect(SCREEN_WIDTH//2 - 60, 150, 120, 70)

    start_rect = start_button.get_rect(
        center=(SCREEN_WIDTH//2 - 80, 360)
    )
    menu_rect = menu_button.get_rect(
        center=(SCREEN_WIDTH//2 + 80, 360)
    )
    left_skeleton_pos = (
        40,
        SCREEN_HEIGHT // 2 - skeleton_frames[0].get_height() // 2
    )

    right_skeleton_pos = (
        SCREEN_WIDTH - skeleton_frames[0].get_width() - 40,
        SCREEN_HEIGHT // 2 - skeleton_frames[0].get_height() // 2
    )

    active = False

    while game_state == STATE_PROFILE:
        skeleton_index += SKELETON_ANIM_SPEED
        if skeleton_index >= len(skeleton_frames):
            skeleton_index = 0

        current_skeleton = skeleton_frames[int(skeleton_index)]

        for event in pygame.event.get():
            if event.type == QUIT:
                pygame.quit()
                sys.exit()

            # ---- MOUSE ----
            if event.type == MOUSEBUTTONDOWN:
                active = input_box.collidepoint(event.pos)

                if image_box.collidepoint(event.pos):
                    click_sound()
                    path = filedialog.askopenfilename(
                        title="Choose profile image",
                        filetypes=[("Images", "*.png;*.jpg;*.jpeg")]
                    )
                    #if path:
                        #player_image_path = path   # ✅ SAVE PATH
                        #img = pygame.image.load(path).convert_alpha()
                        #profile_image = pygame.transform.smoothscale(img, (80, #80))
                       # profile_image = make_circle_image(img, 40)

                        #profile_image_rect = profile_image.get_rect#(center=image_box.center)
                    if path:
                        saved_path = save_profile_image(path)   # ✅ copy to Player_image
                        player_image_path = saved_path          # ✅ save RELATIVE path

                        img = pygame.image.load(saved_path).convert_alpha()
                        profile_image = make_circle_image(img, 40)
                        profile_image_rect = profile_image.get_rect(center=image_box.center)



                # start game
                if start_rect.collidepoint(event.pos) and player_name_confirmed:
                    click_sound()
                    game_start_time = pygame.time.get_ticks()   # ⏱ TIMER STARTS HERE
                    game_state = STATE_GAME
                    return
                if menu_rect.collidepoint(event.pos):
                    click_sound()
                    pygame.quit()
                    subprocess.Popen(["python", menumother])
                    sys.exit()

            # ---- TEXT INPUT ----
            if event.type == KEYDOWN and active:
                if event.key == K_RETURN and player_name.strip():
                    player_name_confirmed = True
                elif event.key == K_BACKSPACE:
                    click_sound()
                    player_name = player_name[:-1]
                elif len(player_name) < 12:
                    player_name += event.unicode

        # ---- DRAW ----
        screen.fill((0, 0, 0))  # black inner screen

        screen.blit(
            pause_background,
            pause_background.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2))
        )

        title = font_title.render("PLAYER PROFILE", True, (255, 255, 255))
        screen.blit(title, title.get_rect(center=(SCREEN_WIDTH//2, 80)))

        # image slot
        pygame.draw.rect(screen, (200, 200, 200), image_box, 2)
        if profile_image:
            screen.blit(profile_image, profile_image_rect)

        # name input
        pygame.draw.rect(screen, (255, 255, 255), input_box, 2)
        name_display = player_name if player_name else "Type name & press Enter"
        name_color = (200, 255, 200) if player_name_confirmed else (255, 255, 255)
        text = font_ui.render(name_display, True, name_color)
        screen.blit(text, (input_box.x + 8, input_box.y + 8))

        # buttons
        screen.blit(start_button, start_rect)
        screen.blit(menu_button, menu_rect)
        screen.blit(current_skeleton, left_skeleton_pos)
        screen.blit(current_skeleton, right_skeleton_pos)

        pygame.display.update()


#GAME OVER
def game_over_screen():
    pygame.mixer.music.stop()
    death_sound()
    WHITE = (255, 255, 255)
    GREEN = (0, 255, 0)


    clock = pygame.time.Clock()

    big_font = pygame.font.SysFont(None, int(72 * 1.5))     # 108
    small_font = pygame.font.SysFont(None, int(36 * 1.3))  # 46

 

    # Texts
    game_over_text = big_font.render("GAME OVER", True, (255, 255, 255))
    play_again_text = small_font.render("PLAY AGAIN", True, (30, 30, 30))
    menu_text = small_font.render("MAIN MENU", True, (30, 30, 30))
    quit_text = small_font.render("QUIT GAME", True, (30, 30, 30))
    


    game_over_rect = game_over_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 3))

    spacing = 240
    base_y = SCREEN_HEIGHT // 2 + 90

    play_rect = play_again_text.get_rect(center=(SCREEN_WIDTH // 2 - spacing, base_y))
    menu_rect = menu_text.get_rect(center=(SCREEN_WIDTH // 2, base_y))
    quit_rect = quit_text.get_rect(center=(SCREEN_WIDTH // 2 + spacing, base_y))
    # ---- RECTANGLES UNDER TEXT ----
    rect_padding_x = 20
    rect_padding_y = 10

    play_bg_rect = rectangle.get_rect(
        center=play_rect.center
    )
    menu_bg_rect = rectangle.get_rect(
        center=menu_rect.center
    )
    quit_bg_rect = rectangle.get_rect(
        center=quit_rect.center
)

    while True:
        clock.tick(60)
        for event in pygame.event.get():
            if event.type == QUIT:
                pygame.quit()
                exit()

            if event.type == MOUSEBUTTONDOWN and event.button == 1:
                if play_rect.collidepoint(event.pos):
                    click_sound()
                    return "restart"
                if quit_rect.collidepoint(event.pos):
                    click_sound()
                    pygame.quit()
                    exit()
                    sys.exit()
                # Return to main menu intentionally does nothing for now
                if menu_bg_rect.collidepoint(event.pos):
                    click_sound()
                    pygame.quit()
                    subprocess.Popen(["python", menumother])
                    sys.exit()

                


        screen.blit(gameoverimage, (0, 0))
        screen.blit(game_over_text, game_over_rect)
                # ---- draw backgrounds FIRST ----
        screen.blit(rectangle, play_bg_rect)
        screen.blit(rectangle, menu_bg_rect)
        screen.blit(rectangle, quit_bg_rect)

        screen.blit(play_again_text, play_rect)
        screen.blit(menu_text, menu_rect)
        screen.blit(quit_text, quit_rect)
        #new test



        pygame.display.update()

#VICTORY
def victory_screen():
    global skeleton_index
    pygame.mixer.music.stop()
    victory_sound()
    WHITE = (255, 255, 255)
    GREEN = (0, 255, 0)


    clock = pygame.time.Clock()

    big_font = pygame.font.SysFont(None, int(72 * 1.5))     # 108
    small_font = pygame.font.SysFont(None, int(36 * 1.3))  # 46

 

    # Texts
    game_over_text = big_font.render("VICTORY", True, (255, 255, 255))
    play_again_text = small_font.render("PLAY AGAIN", True, (30, 30, 30))
    menu_text = small_font.render("MAIN MENU", True, (30, 30, 30))
    quit_text = small_font.render("QUIT GAME", True, (30, 30, 30))
    


    game_over_rect = game_over_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 3))

    spacing = 240
    base_y = SCREEN_HEIGHT // 2 + 90

    play_rect = play_again_text.get_rect(center=(SCREEN_WIDTH // 2 - spacing, base_y))
    menu_rect = menu_text.get_rect(center=(SCREEN_WIDTH // 2, base_y))
    quit_rect = quit_text.get_rect(center=(SCREEN_WIDTH // 2 + spacing, base_y))
    left_skeleton_pos = (
        40,
        SCREEN_HEIGHT // 2 - skeleton_frames[0].get_height() // 2
    )

    right_skeleton_pos = (
        SCREEN_WIDTH - skeleton_frames[0].get_width() - 40,
        SCREEN_HEIGHT // 2 - skeleton_frames[0].get_height() // 2
    )
    # ---- TIME & SCORE TEXT ----
    elapsed_ms = game_end_time - game_start_time - total_paused_time
    elapsed_sec = elapsed_ms // 1000
    minutes = elapsed_sec // 60
    seconds = elapsed_sec % 60

    info_font = pygame.font.SysFont(None, 36)

    info_text = info_font.render(
        f"Time: {minutes:02}:{seconds:02}    Score: {player_score}",
        True,
        (255, 255, 255)
    )

    info_rect = info_text.get_rect(
        center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 20)
    )

    screen.blit(info_text, info_rect)

    # ---- RECTANGLES UNDER TEXT ----
    rect_padding_x = 20
    rect_padding_y = 10

    play_bg_rect = rectangle.get_rect(
        center=play_rect.center
    )
    menu_bg_rect = rectangle.get_rect(
        center=menu_rect.center
    )
    quit_bg_rect = rectangle.get_rect(
        center=quit_rect.center
)

    while True:
        clock.tick(60)
        skeleton_index += SKELETON_ANIM_SPEED
        if skeleton_index >= len(skeleton_frames):
            skeleton_index = 0

        current_skeleton = skeleton_frames[int(skeleton_index)]
        for event in pygame.event.get():
            if event.type == QUIT:
                pygame.quit()
                exit()

            if event.type == MOUSEBUTTONDOWN and event.button == 1:
                if play_rect.collidepoint(event.pos):
                    click_sound()
                    return "restart"
                if quit_rect.collidepoint(event.pos):
                    click_sound()
                    pygame.quit()
                    exit()
                    sys.exit()
                if menu_bg_rect.collidepoint(event.pos):
                    click_sound()
                    pygame.quit()
                    subprocess.Popen(["python", menumother])
                    sys.exit()
  


        screen.blit(victory_image, (0, 0))
        screen.blit(game_over_text, game_over_rect)
        # ---- draw backgrounds FIRST ----
        screen.blit(rectangle, play_bg_rect)
        screen.blit(rectangle, menu_bg_rect)
        screen.blit(rectangle, quit_bg_rect)

        screen.blit(play_again_text, play_rect)
        screen.blit(menu_text, menu_rect)
        screen.blit(quit_text, quit_rect)
        screen.blit(current_skeleton, left_skeleton_pos)
        screen.blit(current_skeleton, right_skeleton_pos)
        #new test



        pygame.display.update()
def can_trigger_quiz():
    now = pygame.time.get_ticks()
    return now - last_quiz_time >= QUIZ_COOLDOWN


def lazer_sound():
    play_sound('media/lazer.mp3',loops=0)
def dash_sound():
    play_sound('media/dash.mp3', loops=0)
def bullet_sound():
    play_sound('media/bulletimpact.mp3',loops=0)
def girlscream():
    play_sound('media/girlscream.mp3',loops=0)
def hitsound():
    play_sound('media/gethit.mp3',loops=0)
def bosshurt():
    play_sound('media/grunt-kill.mp3', loops=0)
def green_sound():
    play_sound('media/electricgreen.mp3', loops=0)
def wrong_answer_sound():
    play_sound('media/wrong.mp3',loops=0)
def lex_sound():
    play_sound('media/lex-wins.mp3',loops=0)
clock_sound = pygame.mixer.Sound('media/clock-tick.mp3')
bg_sound = pygame.mixer.music.load('media/bg_music.mp3')
def correct_sound():
    play_sound('media/correct.mp3',loops=0)
def click_sound():
    play_sound('media/minecraft_click.mp3',loops=0)
def ice_breath_sound():
    play_sound('media/ice_breath.mp3',loops=0)
pygame.mixer.music.set_volume(0.5)
#pygame.mixer.music.play(loops=-1)
def start_bg_music():
    if music_playing and not pygame.mixer.music.get_busy():
        pygame.mixer.music.play(loops=-1)

def stop_bg_music():
    pygame.mixer.music.stop()

SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 600

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.RESIZABLE)
pygame.display.set_caption("Final_Project")

clock = pygame.time.Clock()

# ---------------- LOAD IMAGES ----------------
background = pygame.image.load("media/sidegrass.png").convert()
gameoverimage = pygame.image.load("media/background2.jpg").convert()
character_original = pygame.image.load("media/hopesuperman2.jpg").convert_alpha()
boss_original = pygame.image.load("media/brainiac.jpg").convert_alpha()
lois_original = pygame.image.load("media/lois.jpg").convert_alpha()
victory_image = pygame.image.load("media/throne.png").convert()
drone_original = pygame.image.load("media/drones.jpg").convert_alpha()
rectangle_original = pygame.image.load("media/rectangle_button.jpg").convert_alpha()
pause_original = pygame.image.load("media/pause_button.png").convert_alpha()
quiz_original = pygame.image.load("media/bg6.jpg").convert_alpha()
menu_original = pygame.image.load("media/menu_button.png").convert_alpha()
music_original = pygame.image.load("media/music_button.jpg").convert_alpha()
back_original = pygame.image.load("media/backbutton_image.png").convert_alpha()
restart_original = pygame.image.load("media/replay2.jpg").convert_alpha()
quit_original = pygame.image.load("media/quit_button.png").convert_alpha()
start_original = pygame.image.load("media/start_button.png").convert_alpha()
hack_original = pygame.image.load("media/superbrain.jpg").convert_alpha()
# ---------------- SKELETON GIF (PROFILE ONLY) ----------------
skeleton_frames = load_gif_frames(
    "media/happy_skeleton.gif",
    scale=0.8
)

skeleton_index = 0
SKELETON_ANIM_SPEED = 0.2   

# ---------------- SCALE ----------------
scale = 0.075
scale2 = 0.45
scale3 = 0.4
scale4 = 2
scale5 = 1.5
scale6 = 0.6
character = pygame.transform.smoothscale(
    character_original,
    (int(character_original.get_width() * scale),
     int(character_original.get_height() * scale))
)

boss = pygame.transform.smoothscale(
    boss_original,
    (int(boss_original.get_width() * scale2),
     int(boss_original.get_height() * scale2))
)
lois = pygame.transform.smoothscale(
    lois_original,
    (int(lois_original.get_width() * scale2),
     int(lois_original.get_height() * scale2)))
drones = pygame.transform.smoothscale(
    drone_original,
    (int(drone_original.get_width() * scale2),
     int(drone_original.get_height() * scale2)))
rectangle = pygame.transform.smoothscale(
    rectangle_original,
    (int(rectangle_original.get_width() * scale3),
     int(rectangle_original.get_height() * scale3)))
pause_button = pygame.transform.smoothscale(
    pause_original,
    (int(pause_original.get_width() * scale3),
     int(pause_original.get_height() * scale3)))
quiz_background = pygame.transform.smoothscale(
    quiz_original,
    (int(quiz_original.get_width() * scale4),
     int(quiz_original.get_height() * scale4)))
quiz2_background = pygame.transform.smoothscale(
    hack_original,
    (int(hack_original.get_width() * 0.7),
     int(hack_original.get_height() * scale3)))
pause_background = pygame.transform.smoothscale(
    gameoverimage,
    (int(gameoverimage.get_width() * 0.2),
     int(gameoverimage.get_height() * scale6)))
menu_button = pygame.transform.smoothscale(
    menu_original,
    (int(menu_original.get_width() * scale5),
     int(menu_original.get_height() * scale5)))
music_button = pygame.transform.smoothscale(
    music_original,
    (int(music_original.get_width() * scale3),
     int(music_original.get_height() * scale3)))
back_button = pygame.transform.smoothscale(
    back_original,
    (int(back_original.get_width() * scale5),
     int(back_original.get_height() * scale5)))
replay_button = pygame.transform.smoothscale(
    restart_original,
    (int(restart_original.get_width() * 0.34),
     int(restart_original.get_height() * 0.45)))
quit_button = pygame.transform.smoothscale(
    quit_original,
    (int(quit_original.get_width() * 0.46),
     int(quit_original.get_height() * 0.46)))
start_button = pygame.transform.smoothscale(
    start_original,
    (int(start_original.get_width() * 0.23),
     int(start_original.get_height() * 0.23)))
#=======================================LOADING QUIZ=============================
def load_quiz_questions_json(filename):
    with open(filename, "r", encoding="utf-8") as f:
        return json.load(f)

quiz_questions = load_quiz_questions_json("questions/brain_questions.json")

##########################PAUSE MENU###############################
def draw_pause_menu(screen):
    # dark overlay
    overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 160))
    screen.blit(overlay, (0, 0))

    # background image
    screen.blit(
        pause_background,
        pause_background.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
    )

    # buttons (top → bottom)
    screen.blit(back_button, resume_rect)      # Resume
    screen.blit(menu_button, menu_rect_pm)       # Main Menu (inactive)
    screen.blit(replay_button, restart_rect)       # Restart
    screen.blit(quit_button, quit_rect_pm)          # Quit

    # button labels
    font_pm = pygame.font.SysFont(None, 36)

#######################################Quiz minigame 2################################
def quiz_minigame_2(screen):
    global player_score

    clock = pygame.time.Clock()
    font_q = pygame.font.SysFont(None, 48)
    font_ui = pygame.font.SysFont(None, 36)

    questions = random.sample(load_easy_questions(), 3)
    idx = 0
    correct = 0
    answered = 0
    start = pygame.time.get_ticks()

    clock_sound.play(loops=-1)

    while True:
        clock.tick(60)
        remaining = 10 - (pygame.time.get_ticks() - start) // 1000

        if remaining <= 0 or idx >= len(questions):
            clock_sound.stop()
            return correct >= 2

        for event in pygame.event.get():
            if event.type == QUIT:
                pygame.quit()
                sys.exit()

            if event.type == KEYDOWN and event.key in (K_y, K_n):
                user = "Y" if event.key == K_y else "N"
                if user.upper() == questions[idx][1]:
                    correct += 1
                    player_score += 3
                    correct_sound()
                else:
                    wrong_answer_sound()
                    log_wrong_answer(
                        player_image_path,   # already used elsewhere in your project
                        player_name,
                        questions[idx][0])
    
                answered += 1
                idx += 1

        screen.blit(quiz2_background, (0, 0))

        timer = font_ui.render(f"Time: {remaining}", True, (255, 220, 220))
        screen.blit(timer, (20, 20))

        counter = font_ui.render(
            f"{correct} / 3", True, (200, 255, 200)
        )
        screen.blit(counter, (20, 55))

        instr = font_ui.render("Press Y or N", True, (250, 250, 250))
        screen.blit(
            instr,
            instr.get_rect(center=(SCREEN_WIDTH // 2, 220))
        )

        #q = font_q.render(questions[idx][0], True, (250, 255, 255))
        #screen.blit(
            #q,
            #q.get_rect(center=(SCREEN_WIDTH // 2, 330))
        #)
        if idx < len(questions):
            q = font_q.render(questions[idx][0], True, (250, 250, 250))
            screen.blit(
                q,
                q.get_rect(center=(SCREEN_WIDTH // 2, 100))
    )


        pygame.display.update()

##############################QUIZ MINIGAME########################################
def quiz_minigame(screen):
    #stop_bg_music()
    global quiz_right, quiz_wrong, player_score
    clock = pygame.time.Clock()
    clock_sound.play(loops=-1)
    font_q = pygame.font.SysFont(None, 50)
    font_ui = pygame.font.SysFont(None, 40)
    valid_questions = [q for q in quiz_questions if is_valid_question(q)]
    questions = random.sample(valid_questions, min(3, len(valid_questions)))
    #questions = random.sample(quiz_questions, 3)
    current = 0
    correct = 0

    start_time = pygame.time.get_ticks()
    TIME_LIMIT = 20_000  # 10 seconds
    input_text = ""
    input_active = True

    while True:
        clock.tick(60)

        elapsed = pygame.time.get_ticks() - start_time
        remaining = max(0, (TIME_LIMIT - elapsed) // 1000)

        # ---- END CONDITIONS ----
        if remaining <= 0 or current >= 3:
            clock_sound.stop()
            return correct >= 2
            return False

        for event in pygame.event.get():
            if event.type == QUIT:
                clock_sound.stop()
                pygame.quit()
                sys.exit()

            if event.type == KEYDOWN:
                if event.key == K_BACKSPACE:
                    input_text = input_text[:-1]

                elif event.key == K_RETURN:
                    if input_text.strip() != "":
                        user_answer = input_text.strip().lower()
                        correct_answer = questions[current]["answer"].strip().lower()

                        if user_answer == correct_answer:
                            correct += 1
                            

                            quiz_right += 1
                            player_score += 3

                            correct_sound()
                        else:
                            quiz_wrong +=1
                            wrong_answer_sound()
                            log_wrong_answer(player_image_path,player_name,questions[current]["question"])

                        input_text = ""
                        current += 1   # ✅ ONLY advance question here

                else:
                    if event.unicode.isprintable() and len(input_text) < 20:
                        input_text += event.unicode


        # ---- DRAW ----
        screen.blit(quiz_background, (0, 0))

        # Timer
        t = font_ui.render(f"Time: {remaining}", True, (255, 220, 220))
        screen.blit(t, (20, 20))
        score_text = font_ui.render(
            f"Correct: {correct} / 3",
            True,
            (200, 255, 200)
        )
        screen.blit(score_text, (20, 50))

        # Question
        #q = font_q.render(questions[current]["question"], True, (255, 255, 255))
        #screen.blit(q, q.get_rect(center=(SCREEN_WIDTH // 2, 140)))
# Question (only if still answering)
        if current < len(questions):
            q = font_q.render(questions[current]["question"],True,(250, 255, 255))
            screen.blit(q, q.get_rect(center=(SCREEN_WIDTH // 2, 120)))
            options = questions[current]["options"]

            #options = questions[current]["options"]

            option_y = 230          # vertical position of the row
            spacing = 220           # horizontal spacing between options

            total_width = spacing * (len(options) - 1)
            start_x = SCREEN_WIDTH // 2 - total_width // 2

            for i, opt in enumerate(options):
                opt_text = font_ui.render(opt, True, (250, 255, 255))
                opt_rect = opt_text.get_rect(
                    center=(start_x + i * spacing, option_y)
                )
                screen.blit(opt_text, opt_rect)



        # Instruction
        instr = font_ui.render(
            'Type in the right answer',
            True,
            (250, 255, 255) #220 220 220
        )
        screen.blit(instr, instr.get_rect(center=(SCREEN_WIDTH // 2, 360)))
        box_rect = pygame.Rect(
            SCREEN_WIDTH // 2 - 200,
            390,
            400,
            40
        )

        pygame.draw.rect(screen, (40, 40, 40), box_rect)
        pygame.draw.rect(screen, (200, 200, 200), box_rect, 2)

        text_surface = font_ui.render(input_text, True, (255, 255, 255))
        screen.blit(text_surface, (box_rect.x + 8, box_rect.y + 8))
        #start_bg_music()
        pygame.display.update()

# ---------------- RECTS ----------------
character_rect = character.get_rect(topleft=(0, 0))
boss_rect = boss.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
lois_rect = lois.get_rect(center=(SCREEN_WIDTH // 3, SCREEN_HEIGHT // 3))
# ================= PAUSE MENU BUTTON RECTS =================
pause_menu_center_x = SCREEN_WIDTH // 2
pause_menu_start_y = SCREEN_HEIGHT // 2 - 120
pause_menu_spacing = 70

resume_rect = replay_button.get_rect(center=(pause_menu_center_x, pause_menu_start_y))
menu_rect_pm = menu_button.get_rect(center=(pause_menu_center_x, pause_menu_start_y + pause_menu_spacing))
restart_rect = back_button.get_rect(center=(pause_menu_center_x, pause_menu_start_y + pause_menu_spacing * 2))
quit_rect_pm = quit_button.get_rect(center=(pause_menu_center_x, pause_menu_start_y + pause_menu_spacing * 2.8))

# ---- PAUSE BUTTON RECT (top-right, inset) ----
PAUSE_MARGIN = 15
pause_rect = pause_button.get_rect(
    topright=(SCREEN_WIDTH - PAUSE_MARGIN, PAUSE_MARGIN)
)
MUSIC_MARGIN = 10
music_rect = music_button.get_rect(
    topright=(pause_rect.left - MUSIC_MARGIN, PAUSE_MARGIN)
)


### ICE STATS
ICE_MAX_TIME = 1.0          # seconds
ice_charge = 0.0
ice_ready = False
last_ice_time = pygame.time.get_ticks()
ice_bullets = []
boss_stunned = False
boss_stun_end = 0
###STUN FUNC
def stun_boss(seconds=5):
    global boss_stunned, boss_stun_end_time, boss_saved_speed, boss_speed

    if not boss_stunned:
        if boss_speed is not None:
            boss_saved_speed = boss_speed
        else:
            boss_saved_speed = 4  # fallback safety value

        boss_speed = 0
        boss_stunned = True
        boss_stun_end_time = pygame.time.get_ticks() + seconds * 1000


# ---------------- MOVEMENT ----------------
player_speed = 7
boss_speed = 6
lois_speed = 3
player_dx = 0
player_dy = 0
# ---------------- PLAYER FREEZE ----------------
player_frozen = False
freeze_start_time = 0
FREEZE_DURATION = 3000  # milliseconds (3 seconds)

original_player_speed = player_speed

boss_dx = random.choice([-boss_speed, boss_speed])
boss_dy = random.choice([-boss_speed, boss_speed])

lois_dx = random.choice([-lois_speed, lois_speed])
lois_dy = random.choice([-lois_speed, lois_speed])

def freeze_player():
    global player_frozen, freeze_start_time, player_speed

    if not player_frozen:
        player_frozen = True
        freeze_start_time = pygame.time.get_ticks()
        player_speed = 0
        player_dx = 0
        player_dy = 0
# -------- UNFREEZE PLAYER AFTER 5 SECONDS --------
def toggle_music():
    global music_playing
    if music_playing:
        pygame.mixer.music.stop()
        music_playing = False
    else:
        pygame.mixer.music.play(loops=-1)
        music_playing = True






# ---------------- DASH ----------------
dash_speed = 40
dash_duration = 8
dash_timer = 0
dash_dx = 0
dash_dy = 0
DASH_COOLDOWN = 60
dash_cooldown = 0
# ---------------- DRONE BATTERY ----------------
DRONE_COUNT = 3
DRONE_SPACING = 120
DRONE_Y_OFFSET = 40   # distance from bottom
DRONE_SHOOT_INTERVAL = 300  # frames = 5 seconds at 60 FPS
DRONE_BULLET_SPEED = 9

drone_timer = 0
drone_bullets = []

# ---------------- PROJECTILES ----------------
PROJECTILE_SPEED = 10
WAVE_AMPLITUDE = 18
WAVE_FREQUENCY = 0.15

projectiles = []

# ---------------- LASER SETTINGS ----------------
LASER_LENGTH = 1500
LASER_DURATION = 24
LASER_COOLDOWN = 180

laser_active = False
laser_timer = 0
laser_cooldown = 0
laser_start = (0, 0)
laser_end = (0, 0)

#----------------------BOSS Stun
boss_stunned = False
boss_stun_end_time = 0
boss_saved_speed = None
def update_boss_stun():
    global boss_stunned, boss_speed

    if boss_stunned and pygame.time.get_ticks() >= boss_stun_end_time:
        boss_speed = boss_saved_speed
        boss_stunned = False





#---------------------------Health_bar---------------------------
class hp():
    def __init__ (self,x,y,w,h,max_hp):
        self.x = x
        self.y = y
        self.w = w
        self.h = h
        self.hp = max_hp
        self.max_hp = max_hp
    def draw(self, surface):
        ratio = self.hp / self.max_hp
        pygame.draw.rect(surface, (120, 0, 0), (self.x, self.y, self.w, self.h))
        pygame.draw.rect(
            surface,
            (0, 200, 0),
            (self.x, self.y, self.w * ratio, self.h)
        )
class girl_hp:
    def __init__(self, max_hp):
        self.max_hp = max_hp
        self.hp = max_hp
lois_hp = girl_hp(100)
LOIS_HP_BAR_WIDTH = 150   # 3x shorter
LOIS_HP_BAR_HEIGHT = 14
# ---- LOIS HIT FEEDBACK ----
lois_flash_timer = 0
LOIS_FLASH_DURATION = 12


boss_hp = hp(
    SCREEN_WIDTH // 2 - 150,  # centered
    15,
    300,
    20,
    100
)

# ---------------- TIMERS ----------------
BOSS_CHANGE_DIR = pygame.USEREVENT + 1
BOSS_SHOOT = pygame.USEREVENT + 2

pygame.time.set_timer(BOSS_CHANGE_DIR, 800)
pygame.time.set_timer(BOSS_SHOOT, 900)

running = True
time_counter = 0

# =================================================================================
# ===== GAME LOOP ======== GAME LOOP =======================GAME LOOP==============
# =================================================================================
profile_screen(screen)

while running:
        #game_start_time = pygame.time.get_ticks()
    now = pygame.time.get_ticks()
    dt = (now - last_ice_time) / 1000
    last_ice_time = now

    if not ice_ready:
        ice_charge += dt
        if ice_charge >= ICE_MAX_TIME:
            ice_charge = ICE_MAX_TIME
            ice_ready = True

    clock.tick(60)
    time_counter += 1
    drone_timer += 1
    elapsed_ms = pygame.time.get_ticks() - game_start_time - total_paused_time
    elapsed_seconds = elapsed_ms // 1000
    
    minutes = elapsed_seconds // 60
    seconds = elapsed_seconds % 60
    if player_frozen:
        if pygame.time.get_ticks() - freeze_start_time >= FREEZE_DURATION:
            player_frozen = False
            player_speed = original_player_speed
    if drone_timer >= DRONE_SHOOT_INTERVAL:
        drone_timer = 0

        for dx, dy in drone_positions:
            # Two diagonal angles (V shape)
            angles = [-0.6, 0.6]  # radians

            for angle in angles:
                for i in range(3):  # 3 bullets per line
                    spread = i * 0.08
                    vx = math.sin(angle + spread)
                    vy = -math.cos(angle + spread)

                    drone_bullets.append({
                        "pos": [dx, dy],
                        "dir": (vx, vy),
                        "radius": 6
                    })

    if laser_cooldown > 0:
        laser_cooldown -= 1

    if dash_cooldown > 0:
        dash_cooldown -= 1

    for event in pygame.event.get():
        if event.type == QUIT:
            running = False
                # -------- FREEZE PLAYER (SPACE BAR) --------
        if event.type == KEYDOWN and event.key == K_SPACE:
            click_sound()
            freeze_player()
        if not running:
            break
       

# ---------- PAUSE BUTTON CLICK ----------
        if event.type == MOUSEBUTTONDOWN and event.button == 1:
            # -------- PAUSE MENU INPUT --------
            if paused and event.type == MOUSEBUTTONDOWN and event.button == 1:
                if resume_rect.collidepoint(event.pos):
                    click_sound()
                    resume_game()
                    
                elif restart_rect.collidepoint(event.pos):
                    click_sound()
                    player_score = 0
                    reset_game()
                    

                elif quit_rect_pm.collidepoint(event.pos):
                    click_sound()
                    pygame.quit()
                    sys.exit()

                elif menu_rect_pm.collidepoint(event.pos):
                    click_sound()
                    pygame.quit()
                    subprocess.Popen(["python", menumother])
                    sys.exit()
                continue


            if pause_rect.collidepoint(event.pos):
                toggle_pause()
                continue  # 🔥 stop click from firing laser 
        

        # -------- PLAYER MOVEMENT --------
        if event.type == KEYDOWN:
            if event.key == K_w:
                player_dy = -player_speed
            if event.key == K_s:
                player_dy = player_speed
            if event.key == K_a:
                player_dx = -player_speed
            if event.key == K_d:
                player_dx = player_speed
            if event.key in (K_LSHIFT, K_RSHIFT) and ice_ready:
                ice_breath_sound()

                px, py = character_rect.center
                mx, my = pygame.mouse.get_pos()

                dx = mx - px
                dy = my - py
                length = math.hypot(dx, dy) or 1
                dx /= length
                dy /= length

                for _ in range(3):
                    ice_bullets.append({
                        "pos": [px, py],
                        "dir": (dx, dy),
                        "radius": 6
                    })

                ice_charge = 0
                ice_ready = False

   # ESC toggles pause / resume
        if event.type == KEYDOWN and event.key == K_ESCAPE:
            if paused:
                click_sound()
                resume_game()
            else:
                click_sound()
                toggle_pause()
            # Pause button click
        if event.type == MOUSEBUTTONDOWN and event.button == 1:
            if music_rect.collidepoint(event.pos):
                click_sound()
                toggle_music()
                continue   # prevent other clicks



        if event.type == KEYUP:
            if event.key in (K_w, K_s):
                player_dy = 0
            if event.key in (K_a, K_d):
                player_dx = 0

        # -------- MOUSE INPUT (LASER) --------
        if event.type == MOUSEBUTTONDOWN and event.button == 1:

            

            if laser_cooldown == 0:
                px, py = character_rect.center
                mx, my = pygame.mouse.get_pos()

                vx = mx - px
                vy = my - py
                length = math.hypot(vx, vy)

                if length != 0:
                    lazer_sound()
                    dx = vx / length
                    dy = vy / length

                    laser_start = (px, py)
                    laser_end = (
                        px + dx * LASER_LENGTH,
                        py + dy * LASER_LENGTH
                    )

                    laser_active = True
                    laser_timer = LASER_DURATION
                    laser_cooldown = LASER_COOLDOWN
                    laser_hit = False   # <-- ADD THIS
        # -------- DASH --------
        if event.type == MOUSEBUTTONDOWN and event.button == 3 and dash_timer == 0 and dash_cooldown == 0:
            px, py = character_rect.center
            mx, my = pygame.mouse.get_pos()
            vx = mx - px
            vy = my - py
            length = math.hypot(vx, vy)
            if length != 0:
                dash_sound()
                dash_dx = (vx / length) * dash_speed
                dash_dy = (vy / length) * dash_speed
                dash_timer = dash_duration
                dash_cooldown = DASH_COOLDOWN
                dash_timer = dash_duration
                dash_cooldown = DASH_COOLDOWN
                dash_hit = False
        # -------- BOSS RANDOM MOVE --------
        if event.type == BOSS_CHANGE_DIR:
            boss_dx = random.choice([-boss_speed, 0, boss_speed])
            boss_dy = random.choice([-boss_speed, 0, boss_speed])
        #Lois moves
            lois_dx = random.choice([-lois_speed, lois_speed])
            lois_dy = random.choice([-lois_speed, lois_speed])
        # -------- BOSS SHOOT --------
        if event.type == BOSS_SHOOT:
            bullet_sound()
            cx, cy = boss_rect.center
            directions = [
                (1, 0), (-1, 0), (0, 1), (0, -1),
                (1, 1), (-1, 1), (1, -1), (-1, -1)
            ]

            for dx, dy in directions:
                length = math.hypot(dx, dy)
                dx /= length
                dy /= length

                projectiles.append({
                    "pos": [cx, cy],
                    "dir": (dx, dy),
                    "owner": "boss",
                    "radius": 12,
                    "phase": random.uniform(0, math.tau)
                })
    # =========================
    # ===== PAUSED STATE =====
    # =========================
# =========================
# ===== PAUSED STATE =====
# =========================
    if paused:
            screen.blit(background, (0, 0))
            screen.blit(character, character_rect)
            screen.blit(boss, boss_rect)

            for p in projectiles:
                pygame.draw.circle(screen, (255, 80, 80), p["pos"], p["radius"])

            for b in drone_bullets:
                pygame.draw.circle(screen, (0, 150, 0), b["pos"], b["radius"])

            boss_hp.draw(screen)

            # 🔥 DRAW PAUSE MENU OVERLAY
            draw_pause_menu(screen)

            pygame.display.update()
            continue





    # -------- UPDATE PLAYER --------
    if dash_timer > 0:
        character_rect.x += dash_dx
        character_rect.y += dash_dy
        dash_timer -= 1
    # ---- DASH vs BOSS (ONE HIT ONLY) ----
        if not dash_hit and character_rect.colliderect(boss_rect):
            bosshurt()
            boss_hp.hp -= boss_hp.max_hp * 0.05
            boss_hp.hp = max(boss_hp.hp, 0)
            dash_hit = True
            player_score +=1

    else:
        character_rect.x += player_dx
        character_rect.y += player_dy

    character_rect.clamp_ip(screen.get_rect())
 # -------- UPDATE LOIS --------
 # ---- LOIS AVOID BOSS ----
    distance = math.hypot(
        lois_rect.centerx - boss_rect.centerx,
        lois_rect.centery - boss_rect.centery
    )

    if distance < 220:
        vx = lois_rect.centerx - boss_rect.centerx
        vy = lois_rect.centery - boss_rect.centery
        length = math.hypot(vx, vy)
        if length != 0:
            lois_dx = (vx / length) * lois_speed
            lois_dy = (vy / length) * lois_speed

    lois_rect.x += lois_dx
    lois_rect.y += lois_dy
    # ---- KEEP LOIS INSIDE SCREEN (FIX EDGE PUSH BUG) ----
    if lois_rect.left < 0:
        lois_rect.left = 0
        lois_dx = abs(lois_dx)

    if lois_rect.right > SCREEN_WIDTH:
        lois_rect.right = SCREEN_WIDTH
        lois_dx = -abs(lois_dx)

    if lois_rect.top < 0:
        lois_rect.top = 0
        lois_dy = abs(lois_dy)

    if lois_rect.bottom > SCREEN_HEIGHT:
        lois_rect.bottom = SCREEN_HEIGHT
        lois_dy = -abs(lois_dy)

    # -------- UPDATE BOSS --------
    update_boss_stun()

    boss_rect.x += boss_dx
    boss_rect.y += boss_dy

    if boss_rect.left < 0 or boss_rect.right > SCREEN_WIDTH:
        boss_dx *= -1
    if boss_rect.top < 0 or boss_rect.bottom > SCREEN_HEIGHT:
        boss_dy *= -1

    if boss_rect.left < 0:
        boss_rect.left = 0
        boss_dx = abs(boss_dx)

    if boss_rect.right > SCREEN_WIDTH:
        boss_rect.right = SCREEN_WIDTH
        boss_dx = -abs(boss_dx)

    if boss_rect.top < 0:
        boss_rect.top = 0
        boss_dy = abs(boss_dy)

    if boss_rect.bottom > SCREEN_HEIGHT:
        boss_rect.bottom = SCREEN_HEIGHT
        boss_dy = -abs(boss_dy)
    if boss_stunned:
        if pygame.time.get_ticks() >= boss_stun_end:
            boss_stunned = False
        else:
            pass   # boss does nothing




    # ==========================================
    # ===== LASER vs BULLETS (EASY TO FIND) =====
    # ==========================================
    if laser_active:
        laser_timer -= 1
        if laser_timer <= 0:
            laser_active = False

        x1, y1 = laser_start
        x2, y2 = laser_end

        for p in projectiles[:]:
            if p["owner"] == "boss":
                px, py = p["pos"]

                num = abs((y2 - y1)*px - (x2 - x1)*py + x2*y1 - y2*x1)
                den = math.hypot(y2 - y1, x2 - x1)

                if den != 0 and num / den < p["radius"]:
                    projectiles.remove(p)
    for b in ice_bullets[:]:
        dx, dy = b["dir"]
        b["pos"][0] += dx * 12
        b["pos"][1] += dy * 12

        if boss_rect.collidepoint(int(b["pos"][0]), int(b["pos"][1])):
            boss_hp.hp -= boss_hp.max_hp * 0.15
            paused = True
            passed = quiz_minigame_2(screen)
            paused = False

            if passed:
                stun_boss(5)

            ice_bullets.clear()
            break


    # ---- LASER vs BOSS (FULL SEGMENT + THICKNESS) ----
    if laser_active and not laser_hit:
        x1, y1 = laser_start
        x2, y2 = laser_end
        bx, by = boss_rect.center

        lx = x2 - x1
        ly = y2 - y1
        laser_len_sq = lx * lx + ly * ly

        if laser_len_sq != 0:
            t = ((bx - x1) * lx + (by - y1) * ly) / laser_len_sq
            t = max(0, min(1, t))  # clamp to segment

            closest_x = x1 + t * lx
            closest_y = y1 + t * ly

            distance = math.hypot(bx - closest_x, by - closest_y)

            if distance <= (boss_rect.width // 2 + 5):
                bosshurt()
                boss_hp.hp -= boss_hp.max_hp * 0.99
                boss_hp.hp = max(boss_hp.hp, 0)
                laser_hit = True
                player_score +=2


    # -------- UPDATE PROJECTILES --------
    for p in projectiles[:]:
        dx, dy = p["dir"]

        if p["owner"] == "boss":
            wave = math.sin(time_counter * WAVE_FREQUENCY + p["phase"]) * WAVE_AMPLITUDE
            p["pos"][0] += dx * PROJECTILE_SPEED - dy * wave * 0.05
            p["pos"][1] += dy * PROJECTILE_SPEED + dx * wave * 0.05

            if character_rect.collidepoint(p["pos"]):
                projectiles.remove(p)
                hitsound()
                player_score +=1
                continue
            # ---- BULLET vs LOIS ----
            if lois_rect.collidepoint(p["pos"]):
                 projectiles.remove(p)
                 girlscream()
                 
                 lois_hp.hp -= lois_hp.max_hp * 0.1   # loses HP
                 lois_hp.hp = max(lois_hp.hp, 0)

                 lois_flash_timer = LOIS_FLASH_DURATION
                 girlscream()
                 continue

        if not screen.get_rect().collidepoint(p["pos"]):
            projectiles.remove(p)
    if lois_flash_timer > 0:
        lois_flash_timer -= 1
#D_-------------------Drone bullets----------------------
    for b in drone_bullets[:]:
        vx, vy = b["dir"]
        b["pos"][0] += vx * DRONE_BULLET_SPEED
        b["pos"][1] += vy * DRONE_BULLET_SPEED

        # ---- HIT PLAYER ----
        

        if not player_frozen and character_rect.collidepoint(b["pos"]):

            drone_bullets.remove(b)
            #hitsound()
            #drone_bullets.remove(b)
            #hitsound()
            #drone_bullets.remove(b)
            green_sound()
            now = pygame.time.get_ticks()

            if not player_frozen and can_trigger_quiz():
                last_quiz_time = now

                paused = True
                quiz_passed = quiz_minigame(screen)
                paused = False

                if not quiz_passed:
                    freeze_player()

        # ---- HIT LOIS (NO DAMAGE, JUST DISAPPEAR) ----
        if lois_rect.collidepoint(b["pos"]):
            drone_bullets.remove(b)
            continue

        # ---- OFF SCREEN ----
        if not screen.get_rect().collidepoint(b["pos"]):
            drone_bullets.remove(b)


    # -------- DRAW --------
    screen.blit(background, (0, 0))
    drone_positions = []
# ---- DRAW PLAYER PROFILE IMAGE (TOP-LEFT) ----
    if profile_image:
        screen.blit(profile_image, (20, 20))
    

    center_x = SCREEN_WIDTH // 2
    start_x = center_x - DRONE_SPACING

    for i in range(DRONE_COUNT):
        x = start_x + i * DRONE_SPACING
        y = SCREEN_HEIGHT - DRONE_Y_OFFSET
        drone_positions.append((x, y))
    for dx, dy in drone_positions:
        drone_rect = drones.get_rect(center=(dx, dy))
        screen.blit(drones, drone_rect)
    for b in drone_bullets:
        pygame.draw.circle(screen, (0, 150, 0), b["pos"], b["radius"])
        

    screen.blit(character, character_rect)
    screen.blit(boss, boss_rect)
    #screen.blit(lois, lois_rect)
    if lois_flash_timer % 4 < 2:
       screen.blit(lois, lois_rect)
    timer_font = pygame.font.SysFont(None, 28)

    timer_text = timer_font.render(
        f"{minutes:02}:{seconds:02}",
        True,
        (255, 255, 255)
    )
    timer_x = boss_hp.x - timer_text.get_width() - 20
    timer_y = boss_hp.y - 2
    screen.blit(timer_text, (timer_x, timer_y))



    boss_hp.draw(screen)
    screen.blit(pause_button, pause_rect)
    screen.blit(music_button, music_rect)

    boss_name_text = font.render("Brainiac", True, (255, 255, 255))
    screen.blit(
    boss_name_text,
    (boss_hp.x + boss_hp.w // 2 - boss_name_text.get_width() // 2,
     boss_hp.y + boss_hp.h + 5)
)
    score_text = font.render(f"Score: {player_score}", True, (255, 255, 255))
    screen.blit(
        score_text,
        (boss_hp.x + boss_hp.w + 20, boss_hp.y)
    )

    def draw_ice_bar(screen):
        if not profile_image:
            return

        # profile is drawn at (20, 20)
        bar_x = 20 + profile_image.get_width() + 12
        bar_y = 20 + profile_image.get_height() // 2 - 6

        # transparent background
        bar_bg = pygame.Surface((80, 10), pygame.SRCALPHA)
        bar_bg.fill((255, 255, 255, 70))
        screen.blit(bar_bg, (bar_x, bar_y))

        # fill
        fill_ratio = min(ice_charge / ICE_MAX_TIME, 1)
        fill_width = int(80 * fill_ratio)
        if fill_width > 0:
            pygame.draw.rect(
                screen,
                (120, 190, 255),
                (bar_x, bar_y, fill_width, 10)
            )

        label = pygame.font.SysFont(None, 20).render(
            "Ice Breath", True, (255, 255, 255)
        )
        screen.blit(
            label,
            (bar_x + 40 - label.get_width() // 2, bar_y + 12)
        )
    draw_ice_bar(screen)
    for b in ice_bullets:
        pygame.draw.circle(
            screen,
            (20, 60, 140),   # visible blue
            (int(b["pos"][0]), int(b["pos"][1])),
            b["radius"]
        )

        # ---- DRAW LOIS HP BAR ----
    bar_x = 20
    bar_y = SCREEN_HEIGHT - 60   # raised up from bottom

    hp_ratio = lois_hp.hp / lois_hp.max_hp
    # ---- DRAW LOIS HP NAME ----
    lois_name_font = pygame.font.SysFont(None, 24)
    lois_name_text = lois_name_font.render("Lois Lane", True, (20, 20, 20))

    name_x = bar_x + LOIS_HP_BAR_WIDTH // 2 - lois_name_text.get_width() // 2
    name_y = bar_y - 20   # slightly above the HP bar

    screen.blit(lois_name_text, (name_x, name_y))

    '''pygame.draw.rect(
        screen,
        (60, 60, 60),
        (bar_x, bar_y, LOIS_HP_BAR_WIDTH, LOIS_HP_BAR_HEIGHT)
    )

    pygame.draw.rect(
        screen,
        (20, 30, 60),
        (bar_x, bar_y, LOIS_HP_BAR_WIDTH * hp_ratio, LOIS_HP_BAR_HEIGHT)
    )'''
    # ---- LOIS HP COLOR CHANGE WHEN HIT ----
    if lois_flash_timer > 0:
        hp_color = (180, 40, 40)   # red when hit
    else:
        hp_color = (20, 30, 60)    # dark blue normally

    pygame.draw.rect(
        screen,
        hp_color,
        (bar_x, bar_y, LOIS_HP_BAR_WIDTH * hp_ratio, LOIS_HP_BAR_HEIGHT)
    )
    if lois_hp.hp <= 0:

        result = game_over_screen()
        if result == "restart":
            player_score = 0
            #pygame.quit()
            reset_game()

            #exec(open(mothergame_file).read())
    if boss_hp.hp <= 0:
        player_won = True
        game_end_time = pygame.time.get_ticks()
        
        save_highscore( )
        result = victory_screen()
        if result == "restart":
                #pygame.quit()
                player_score = 0
                reset_game()



    

    for p in projectiles:
        pygame.draw.circle(screen, (255, 80, 80), p["pos"], p["radius"])

    if laser_active:
        pygame.draw.line(screen, (80, 150, 255), laser_start, laser_end, 7)

    pygame.display.update()

pygame.quit()
sys.exit()


