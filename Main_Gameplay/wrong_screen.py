import pygame, csv
from pygame.locals import *
import sys
import subprocess
pygame.init()

# ---------------- SCREEN ----------------
W, H = 1200, 600
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("Wrong Answers")
clock = pygame.time.Clock()

# ---------------- BACKGROUND ----------------
bg = pygame.transform.smoothscale(
    pygame.image.load("media/retro_background.jpg").convert(),
    (W, H)
)

back_img = pygame.image.load("media/backbutton_image.png").convert_alpha()
back_button = pygame.transform.smoothscale(back_img, (120, 50))
back_rect = back_button.get_rect(topright=(W - 20, 20))

# ---------------- FONTS ----------------
title_font  = pygame.font.SysFont(None, 60)
header_font = pygame.font.SysFont(None, 26)
row_font    = pygame.font.SysFont(None, 22)
menumother = "Main_Gameplay/menu.py"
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
def load_wrongs(path="wrong_answers.csv"):
    data = []
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        next(reader, None)

        for r in reader:
            if len(r) < 4:
                continue
            data.append({
                "image": r[0].strip(),
                "name": r[1].strip(),
                "question": r[2].strip(),
                "date": r[3].strip()
            })

    return data[-5:]   # ✅ 10 MOST RECENT ONLY

wrongs = load_wrongs()

# ---------------- HELPERS ----------------
def draw_panel(x, y, w, h):
    s = pygame.Surface((w, h), pygame.SRCALPHA)
    s.fill((0, 0, 0, 160))
    screen.blit(s, (x, y))

def draw_wrapped(text, x, y, max_w):
    words = text.split()
    line = ""
    lines = []

    for w in words:
        test = line + w + " "
        if row_font.size(test)[0] <= max_w:
            line = test
        else:
            lines.append(line)
            line = w + " "
    lines.append(line)

    for i, l in enumerate(lines):
        screen.blit(row_font.render(l, True, WHITE), (x, y + i * 22))

# ---------------- DRAW TABLE ----------------
def draw_table(data):
    start_y = 170
    row_h   = 85

    # ✅ CENTERED COLUMN LAYOUT
    table_w = 900
    table_x = (W - table_w) // 2

    col = {
        "image":   table_x + 40,
        "profile": table_x + 140,
        "wrong":   table_x + 300,
        "time":    table_x + 700
    }

    # headers
    for label, x in zip(
        ["Image", "Profile", "                  Wrong", "Time"],
        col.values()
    ):
        screen.blit(
            header_font.render(label, True, YELLOW),
            (x, start_y - 35)
        )

    # rows
    for i, p in enumerate(data):
        y = start_y + i * row_h

        # image
        try:
            img = pygame.image.load(p["image"]).convert_alpha()
            img = pygame.transform.smoothscale(img, (42, 42))
            screen.blit(img, (col["image"], y))
        except:
            screen.blit(row_font.render(GHOST, True, WHITE), (col["image"], y + 10))

        # profile
        screen.blit(row_font.render(p["name"], True, WHITE),
                    (col["profile"], y + 10))

        # question (wrapped)
        draw_wrapped(p["question"], col["wrong"], y, 360)

        # time
        screen.blit(row_font.render(p["date"], True, WHITE),
                    (col["time"], y + 10))

# ---------------- MAIN LOOP ----------------
run = True
while run:
    clock.tick(60)

    for e in pygame.event.get():
        if e.type == QUIT or (e.type == KEYDOWN and e.key == K_ESCAPE):
            run = False
        if e.type == MOUSEBUTTONDOWN and e.button == 1:
            if back_rect.collidepoint(e.pos):
                run = False
    if e.type == MOUSEBUTTONDOWN and e.button == 1:
        if back_rect.collidepoint(e.pos):
            
            pygame.quit()
            subprocess.Popen(["python", menumother])
          
            sys.exit()
    screen.blit(bg, (0, 0))

    title = title_font.render("WRONG ANSWER TABLE", True, WHITE)
    screen.blit(title, title.get_rect(center=(W // 2, 70)))

    panel_w, panel_h = 980, 480
    panel_x = (W - panel_w) // 2
    panel_y = 120
    draw_panel(panel_x, panel_y, panel_w, panel_h)

    draw_table(wrongs)
    screen.blit(back_button, back_rect)

    pygame.display.flip()

pygame.quit()
