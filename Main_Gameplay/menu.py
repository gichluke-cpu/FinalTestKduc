import pygame
from pygame.locals import *
import subprocess #Escape game
import sys
import imageio #PLAY GIF

pygame.init()
clock = pygame.time.Clock()
run = True

def play_sound(path, loops=0):
    pygame.mixer.Sound(path).play(loops=loops)


# ---------------- SCREEN ----------------
screen = pygame.display.set_mode((1200, 600))
SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 600
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Final_Project-Menu")

# ---------------- FONT ----------------
title_font = pygame.font.SysFont(None, 80)
# ---------------- LOAD MEDIA ----------------
menubg_original = pygame.image.load("media/retro_background.jpg").convert_alpha()
quit_original = pygame.image.load("media/quit_button.png").convert_alpha()
start_original = pygame.image.load("media/start_button.png").convert_alpha()
highscore_original = pygame.image.load("media/highscore_button.jpg").convert_alpha()
wrong_original = pygame.image.load("media/wrongbutton.jpg").convert_alpha()

menubg = pygame.transform.smoothscale(
    menubg_original,
    (int(menubg_original.get_width() * 0.6),
     int(menubg_original.get_height() * 0.6))
)

startbg = pygame.transform.smoothscale(
    start_original,
    (int(start_original.get_width() * 0.4),
     int(start_original.get_height() * 0.3))
)

highscorebg = pygame.transform.smoothscale(
    highscore_original,
    (int(highscore_original.get_width() * 1.0),
     int(highscore_original.get_height() * 1.6))
)

wrongbg = pygame.transform.smoothscale(
    wrong_original,
    (int(wrong_original.get_width() * 0.26),
     int(wrong_original.get_height() * 0.35))
)

quitbg = pygame.transform.smoothscale(
    quit_original,
    (int(quit_original.get_width() * 0.75),
     int(quit_original.get_height() * 0.8))
)

def play_sound(path, loops=0):
    try:
        pygame.mixer.Sound(path).play(loops=loops)
    except Exception:
        pass
def button_sound():
    play_sound('media/minecraft_click.mp3', loops=0)

#-----------------------------------Load GIF---------------------------------
'''def load_gif_frames(path):
    frames = []
    gif = pygame.image.load(path)
    width, height = gif.get_size()

    try:
        while True:
            frame = gif.copy()
            frames.append(frame.convert_alpha())
            gif.scroll(0, -height)
    except pygame.error:
        pass

    return frames'''
'''def load_gif_frames(path):
    frames = []
    gif = imageio.mimread(path)
    for frame in gif:
        surface = pygame.image.frombuffer(
            frame.tobytes(),
            frame.shape[1::-1],
            "RGBA"
        )
        frames.append(surface.convert_alpha())
    return frames'''
def load_gif_frames(path):
    frames = []
    gif = imageio.mimread(path)

    for frame in gif:
        if frame.shape[2] == 4:
            mode = "RGBA"
        else:
            mode = "RGB"

        surface = pygame.image.frombuffer(
            frame.tobytes(),
            frame.shape[1::-1],
            mode
        ).convert_alpha()

        frames.append(surface)

    return frames

skeleton_frames = load_gif_frames("media/happy_skeleton.gif")
skeleton_index = 0
SKELETON_ANIM_SPEED = 0.15  # smaller = slower


# ---------------- BUTTON POSITIONS ----------------
center_x = SCREEN_WIDTH // 2

title_surf = title_font.render("SUPERMAN GAME", True, (255, 255, 255))
title_rect = title_surf.get_rect(center=(center_x, SCREEN_HEIGHT // 2 - 120))

start_rect = startbg.get_rect(center=(center_x, SCREEN_HEIGHT // 2 - 20))
highscore_rect = highscorebg.get_rect(center=(center_x, SCREEN_HEIGHT // 2 + 60))
wrong_rect = wrongbg.get_rect(center=(center_x, SCREEN_HEIGHT // 2 + 220))
quit_rect = quitbg.get_rect(center=(center_x, SCREEN_HEIGHT // 2 + 140))
left_skeleton_pos = (30, SCREEN_HEIGHT // 2 - skeleton_frames[0].get_height() // 2)
right_skeleton_pos = (
    SCREEN_WIDTH - skeleton_frames[0].get_width() - 30,
    SCREEN_HEIGHT // 2 - skeleton_frames[0].get_height() // 2
)

# ---------------- MAIN LOOP ----------------
while run:
    clock.tick(60)

    for event in pygame.event.get():
        if event.type == QUIT:
            run = False

        if event.type == MOUSEBUTTONDOWN:
            if quit_rect.collidepoint(event.pos):
                run = False
        if event.type == MOUSEBUTTONDOWN and event.button == 1:
            if start_rect.collidepoint(event.pos):
                pygame.quit()
                subprocess.Popen(["python", "Main_Gameplay/gameplay.py"])
                sys.exit()

            if highscore_rect.collidepoint(event.pos):
                pygame.quit()
                subprocess.Popen(["python", "Main_Gameplay/highscore_screen.py"])
                sys.exit()

            if wrong_rect.collidepoint(event.pos):
                pygame.quit()
                subprocess.Popen(["python", "Main_Gameplay/wrong_screen.py"])
                sys.exit()

    skeleton_index += SKELETON_ANIM_SPEED
    if skeleton_index >= len(skeleton_frames):
        skeleton_index = 0

    current_skeleton = skeleton_frames[int(skeleton_index)]

    # ---------------- DRAW ----------------
    screen.blit(menubg, (0, 0))
    screen.blit(title_surf, title_rect)

    screen.blit(startbg, start_rect)
    screen.blit(highscorebg, highscore_rect)
    screen.blit(wrongbg, wrong_rect)
    screen.blit(quitbg, quit_rect)
    screen.blit(current_skeleton, left_skeleton_pos)
    screen.blit(current_skeleton, right_skeleton_pos)


    pygame.display.update()

pygame.quit()
