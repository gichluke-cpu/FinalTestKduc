import pygame, csv
from pygame.locals import *
import subprocess
import sys
pygame.init()

# ---------------- SCREEN ----------------
W, H = 1200, 600
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("High Scores")
clock = pygame.time.Clock()
menumother = "Main_Gameplay/menu.py"
# ---------------- BACKGROUND ----------------
bg = pygame.transform.smoothscale(
    pygame.image.load("media/retro_background.jpg").convert(),
    (W, H)
)
back_original = pygame.image.load("media/backbutton_image.png").convert_alpha()
back_button = pygame.transform.smoothscale(
    back_original,
    (int(back_original.get_width() * 1.2),
     int(back_original.get_height() * 1.2)))
# ---------------- BACK BUTTON ----------------
back_rect = back_button.get_rect()
back_rect.topright = (W - 20, 20)

# ---------------- FONTS ----------------
title_font  = pygame.font.SysFont(None, 60)
header_font = pygame.font.SysFont(None, 26)
row_font    = pygame.font.SysFont(None, 24)

WHITE  = (255, 255, 255)
YELLOW = (255, 220, 0)
GHOST  = "N/A"

def play_sound(path, loops=0):
    try:
        pygame.mixer.Sound(path).play(loops=loops)
    except Exception:
        pass
def button_sound():
    play_sound('media/minecraft_click.mp3', loops=0)
# ---------------- LOAD CSV ----------------
'''def load_scores(path="highscore.csv"):
    data = []
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        next(reader, None)  # skip header

        for r in reader:
            data.append({
                "image": r[0],
                "profile": r[1],
                "score": int(r[2]),
                "right": r[3],
                "wrong": r[4],
                "time": float(r[5])
            })

    data.sort(key=lambda x: (-x["score"], x["time"]))
    return data[:6]'''
def load_scores(path="highscore.csv"):
    data = []

    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        next(reader, None)  # skip header

        for r in reader:
            # 🚨 skip empty or broken rows
            if len(r) < 6:
                continue

            try:
                data.append({
                    "image": r[0].strip(),
                    "profile": r[1].strip(),
                    "score": int(r[2]),
                    "right": r[3],
                    "wrong": r[4],
                    "time": float(r[5])
                })
            except ValueError:
                continue  # skip invalid numbers

    data.sort(key=lambda x: (-x["score"], x["time"]))
    return data[:6]


scores = load_scores()

# ---------------- TABLE PANEL ----------------
def draw_panel(x, y, w, h):
    panel = pygame.Surface((w, h), pygame.SRCALPHA)
    panel.fill((0, 0, 0, 160))
    screen.blit(panel, (x, y))

# ---------------- DRAW TABLE ----------------
def draw_table(data):
    start_y = 175        # ⬇ drop rows slightly
    row_h   = 55
    cols    = 6

    table_w = 720
    col_w   = table_w // cols
    start_x = (W - table_w) // 2

    headers = ["    Image", "Profile", "Score", "Right", "Wrong", "Time"]

    # headers
    for i, h in enumerate(headers):
        txt = header_font.render(h, True, YELLOW)
        screen.blit(txt, (start_x + i * col_w + 10, start_y - 30))

    # rows
    for r, p in enumerate(data):
        y = start_y + r * row_h + 6  # ⬇ white text down

        # image / ghost
        try:
            img = pygame.image.load(p["image"]).convert_alpha()
            img = pygame.transform.smoothscale(img, (40, 40))
            screen.blit(img, (start_x + 30, y))
        except:
            g = row_font.render(GHOST, True, WHITE)
            screen.blit(g, (start_x + 30, y + 3))

        values = [
            p["profile"],
            str(p["score"]),
            str(p["right"]),
            str(p["wrong"]),
            str(p["time"])
        ]

        for i, v in enumerate(values):
            txt = row_font.render(v, True, WHITE)
            screen.blit(txt, (start_x + (i + 1) * col_w + 10, y + 3))

# ---------------- MAIN LOOP ----------------
run = True
while run:
    clock.tick(60)
    for e in pygame.event.get():
        if e.type == QUIT or (e.type == KEYDOWN and e.key == K_ESCAPE):
            run = False

    screen.blit(bg, (0, 0))
    if e.type == MOUSEBUTTONDOWN and e.button == 1:
        if back_rect.collidepoint(e.pos):
            #play_sound(loops=0)
            pygame.quit()
            subprocess.Popen(["python", menumother])
            sys.exit()

    title = title_font.render("HIGHSCORE TABLE", True, WHITE)
    screen.blit(title, title.get_rect(center=(W // 2, 70)))

    panel_w, panel_h = 760, 380
    panel_x = (W - panel_w) // 2
    panel_y = 135
    draw_panel(panel_x, panel_y, panel_w, panel_h)

    draw_table(scores)
    screen.blit(back_button, back_rect)

    pygame.display.update()

pygame.quit()
