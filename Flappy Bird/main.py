import random
import sys
import sqlite3
import os
import pygame
from pygame.locals import *

# ------------------ DATABASE SETUP ------------------
DB_NAME = "flappy_bird.db"

def init_db():
    db_path = os.path.join(os.path.dirname(__file__), DB_NAME)
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS scores (
            player_name TEXT PRIMARY KEY,
            high_score INTEGER
        )
    ''')
    conn.commit()
    conn.close()
    print(f"[DEBUG] Database ready at: {db_path}")

def get_high_score(player_name):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT high_score FROM scores WHERE player_name=?", (player_name,))
    row = cursor.fetchone()
    conn.close()
    return row[0] if row else 0

def save_high_score(player_name, score):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("INSERT OR REPLACE INTO scores (player_name, high_score) VALUES (?, ?)",
                   (player_name, score))
    conn.commit()
    conn.close()

# ------------------ GAME VARIABLES ------------------
FPS = 32
SCREENWIDTH = 289
SCREENHEIGHT = 511
SCREEN = pygame.display.set_mode((SCREENWIDTH, SCREENHEIGHT))
GROUNDY = SCREENHEIGHT * 0.8

GAME_SPRITES = {}
GAME_SOUNDS = {}
PLAYER = 'gallery/sprites/bird.png'
BACKGROUND = 'gallery/sprites/background.png'
PIPE = 'gallery/sprites/pipe.png'

HIGH_SCORE = 0
LEVELS = ['Easy', 'Medium', 'Hard']
current_level = 0
player_name = ""  # store user input

def draw_centered_text(text, font, color, y):
    """Helper to draw text centered on screen"""
    text_surface = font.render(text, True, color)
    text_rect = text_surface.get_rect(center=(SCREENWIDTH / 2, y))
    SCREEN.blit(text_surface, text_rect)
    return text_rect

def nameInputScreen():
    """Screen to input player name before welcome screen"""
    global player_name, HIGH_SCORE
    font = pygame.font.SysFont(None, 40)
    player_name = ""
    while True:
        SCREEN.blit(GAME_SPRITES['background'], (0, 0))
        draw_centered_text("Flappy Bird", pygame.font.SysFont(None, 50), (0, 0, 0), SCREENHEIGHT * 0.2)
        draw_centered_text("Enter Name:", font, (0, 0, 0), SCREENHEIGHT * 0.4)

        input_box = pygame.Rect(SCREENWIDTH/2 - 100, SCREENHEIGHT * 0.45, 200, 40)
        pygame.draw.rect(SCREEN, (255, 255, 255), input_box)
        pygame.draw.rect(SCREEN, (0, 0, 0), input_box, 2)
        name_surface = font.render(player_name, True, (0, 0, 0))
        SCREEN.blit(name_surface, (input_box.x + 10, input_box.y + 5))

        draw_centered_text("Press ENTER to Start", font, (0, 0, 0), SCREENHEIGHT * 0.6)
        pygame.display.update()

        for event in pygame.event.get():
            if event.type == QUIT:
                pygame.quit()
                sys.exit()
            if event.type == KEYDOWN:
                if event.key == K_RETURN:
                    if player_name.strip():
                        HIGH_SCORE = get_high_score(player_name)
                        save_high_score(player_name, HIGH_SCORE)
                        return
                elif event.key == K_BACKSPACE:
                    player_name = player_name[:-1]
                else:
                    if len(player_name) < 12:
                        player_name += event.unicode

def draw_button(text, x, y, w, h, color, font_size=30):
    font = pygame.font.SysFont(None, font_size)
    pygame.draw.rect(SCREEN, color, (x, y, w, h), border_radius=10)
    text_surface = font.render(text, True, (0, 0, 0))
    text_rect = text_surface.get_rect(center=(x + w/2, y + h/2))
    SCREEN.blit(text_surface, text_rect)
    return pygame.Rect(x, y, w, h)

def welcomeScreen():
    global current_level
    playerx = int(SCREENWIDTH / 5)
    playery = int((SCREENHEIGHT - GAME_SPRITES['player'].get_height()) / 2)
    messagex = int((SCREENWIDTH - GAME_SPRITES['message'].get_width()) / 2)
    messagey = int(SCREENHEIGHT * 0.13)
    basex = 0
    font = pygame.font.SysFont(None, 28)

    while True:
        SCREEN.blit(GAME_SPRITES['background'], (0, 0))
        SCREEN.blit(GAME_SPRITES['player'], (playerx, playery))
        SCREEN.blit(GAME_SPRITES['message'], (messagex, messagey))
        SCREEN.blit(GAME_SPRITES['base'], (basex, GROUNDY))

        draw_centered_text(f"Player: {player_name}", font, (255, 255, 255), 20)
        draw_centered_text(f"High Score: {HIGH_SCORE}", font, (255, 255, 255), 40)

        button_y = SCREENHEIGHT * 0.65
        easy_btn = draw_button("Easy", 40, button_y, 60, 35, (0, 200, 0) if current_level == 0 else (180, 180, 180))
        med_btn = draw_button("Medium", 115, button_y, 80, 35, (0, 200, 0) if current_level == 1 else (180, 180, 180))
        hard_btn = draw_button("Hard", 210, button_y, 60, 35, (0, 200, 0) if current_level == 2 else (180, 180, 180))

        pygame.display.update()
        FPSCLOCK.tick(FPS)

        for event in pygame.event.get():
            if event.type == QUIT or (event.type == KEYDOWN and event.key == K_ESCAPE):
                pygame.quit()
                sys.exit()
            if event.type == MOUSEBUTTONDOWN:
                if easy_btn.collidepoint(event.pos):
                    current_level = 0
                elif med_btn.collidepoint(event.pos):
                    current_level = 1
                elif hard_btn.collidepoint(event.pos):
                    current_level = 2
            if event.type == KEYDOWN and (event.key == K_SPACE or event.key == K_UP):
                return

def gameOverScreen():
    """Show Game Over with Restart and Quit buttons"""
    font = pygame.font.SysFont(None, 40)
    restart_btn = pygame.Rect(SCREENWIDTH/2 - 70, SCREENHEIGHT * 0.55, 140, 40)
    quit_btn = pygame.Rect(SCREENWIDTH/2 - 70, SCREENHEIGHT * 0.65, 140, 40)

    while True:
        SCREEN.blit(GAME_SPRITES['background'], (0, 0))
        draw_centered_text("GAME OVER", font, (255, 0, 0), SCREENHEIGHT * 0.3)

        pygame.draw.rect(SCREEN, (0, 200, 0), restart_btn, border_radius=10)
        pygame.draw.rect(SCREEN, (200, 0, 0), quit_btn, border_radius=10)

        restart_text = font.render("Restart", True, (0, 0, 0))
        quit_text = font.render("Quit", True, (0, 0, 0))
        SCREEN.blit(restart_text, (restart_btn.x + 20, restart_btn.y + 5))
        SCREEN.blit(quit_text, (quit_btn.x + 40, quit_btn.y + 5))

        pygame.display.update()

        for event in pygame.event.get():
            if event.type == QUIT:
                pygame.quit()
                sys.exit()
            if event.type == MOUSEBUTTONDOWN:
                if restart_btn.collidepoint(event.pos):
                    return
                if quit_btn.collidepoint(event.pos):
                    pygame.quit()
                    sys.exit()
            if event.type == KEYDOWN:
                if event.key in (K_SPACE, K_RETURN):
                    return
                if event.key == K_q:
                    pygame.quit()
                    sys.exit()

def mainGame():
    global HIGH_SCORE
    score = 0
    playerx = int(SCREENWIDTH / 5)
    playery = int(SCREENWIDTH / 2)
    basex = 0
    pipe_gap = {0: 140, 1: 120, 2: 100}[current_level]
    pipeVelX = [-4, -5, -6][current_level]

    newPipe1 = getRandomPipe(pipe_gap)
    newPipe2 = getRandomPipe(pipe_gap)
    upperPipes = [{'x': SCREENWIDTH + 200, 'y': newPipe1[0]['y']},
                  {'x': SCREENWIDTH + 200 + (SCREENWIDTH / 2), 'y': newPipe2[0]['y']}]
    lowerPipes = [{'x': SCREENWIDTH + 200, 'y': newPipe1[1]['y']},
                  {'x': SCREENWIDTH + 200 + (SCREENWIDTH / 2), 'y': newPipe2[1]['y']}]

    playerVelY = -9
    playerMaxVelY = 10
    playerAccY = 1
    playerFlapAccv = -8
    playerFlapped = False

    font = pygame.font.SysFont(None, 24)

    while True:
        for event in pygame.event.get():
            if event.type == QUIT or (event.type == KEYDOWN and event.key == K_ESCAPE):
                pygame.quit()
                sys.exit()
            if event.type == KEYDOWN and (event.key == K_SPACE or event.key == K_UP):
                if playery > 0:
                    playerVelY = playerFlapAccv
                    playerFlapped = True
                    GAME_SOUNDS['wing'].play()

        crashTest = isCollide(playerx, playery, upperPipes, lowerPipes)
        if crashTest:
            save_high_score(player_name, HIGH_SCORE)
            gameOverScreen()
            return

        playerMidPos = playerx + GAME_SPRITES['player'].get_width() / 2
        for pipe in upperPipes:
            pipeMidPos = pipe['x'] + GAME_SPRITES['pipe'][0].get_width() / 2
            if pipeMidPos <= playerMidPos < pipeMidPos + 4:
                score += 1
                if score > HIGH_SCORE:
                    HIGH_SCORE = score
                GAME_SOUNDS['point'].play()

        if playerVelY < playerMaxVelY and not playerFlapped:
            playerVelY += playerAccY
        if playerFlapped:
            playerFlapped = False
        playerHeight = GAME_SPRITES['player'].get_height()
        playery = playery + min(playerVelY, GROUNDY - playery - playerHeight)

        for upperPipe, lowerPipe in zip(upperPipes, lowerPipes):
            upperPipe['x'] += pipeVelX
            lowerPipe['x'] += pipeVelX

        if 0 < upperPipes[0]['x'] < 5:
            newpipe = getRandomPipe(pipe_gap)
            upperPipes.append(newpipe[0])
            lowerPipes.append(newpipe[1])
        if upperPipes[0]['x'] < -GAME_SPRITES['pipe'][0].get_width():
            upperPipes.pop(0)
            lowerPipes.pop(0)

        SCREEN.blit(GAME_SPRITES['background'], (0, 0))
        for upperPipe, lowerPipe in zip(upperPipes, lowerPipes):
            SCREEN.blit(GAME_SPRITES['pipe'][0], (upperPipe['x'], upperPipe['y']))
            SCREEN.blit(GAME_SPRITES['pipe'][1], (lowerPipe['x'], lowerPipe['y']))
        SCREEN.blit(GAME_SPRITES['base'], (basex, GROUNDY))
        SCREEN.blit(GAME_SPRITES['player'], (playerx, playery))

        myDigits = [int(x) for x in list(str(score))]
        width = 0
        for digit in myDigits:
            width += GAME_SPRITES['numbers'][digit].get_width()
        Xoffset = (SCREENWIDTH - width) / 2
        for digit in myDigits:
            SCREEN.blit(GAME_SPRITES['numbers'][digit], (Xoffset, SCREENHEIGHT * 0.12))
            Xoffset += GAME_SPRITES['numbers'][digit].get_width()

        high_score_text = font.render(f"High Score: {HIGH_SCORE}", True, (255, 255, 255))
        SCREEN.blit(high_score_text, (10, 10))

        level_text = font.render(f"Level: {LEVELS[current_level]}", True, (255, 255, 0))
        SCREEN.blit(level_text, (10, 30))

        pygame.display.update()
        FPSCLOCK.tick(FPS)

def isCollide(playerx, playery, upperPipes, lowerPipes):
    if playery > GROUNDY - 25 or playery < 0:
        GAME_SOUNDS['hit'].play()
        return True
    for pipe in upperPipes:
        pipeHeight = GAME_SPRITES['pipe'][0].get_height()
        if playery < pipeHeight + pipe['y'] and abs(playerx - pipe['x']) < GAME_SPRITES['pipe'][0].get_width():
            GAME_SOUNDS['hit'].play()
            return True
    for pipe in lowerPipes:
        if (playery + GAME_SPRITES['player'].get_height() > pipe['y']) and abs(playerx - pipe['x']) < GAME_SPRITES['pipe'][0].get_width():
            GAME_SOUNDS['hit'].play()
            return True
    return False

def getRandomPipe(pipe_gap):
    pipeHeight = GAME_SPRITES['pipe'][0].get_height()
    offset = pipe_gap
    y2 = offset + random.randrange(0, int(SCREENHEIGHT - GAME_SPRITES['base'].get_height() - 1.2 * offset))
    pipeX = SCREENWIDTH + 10
    y1 = pipeHeight - y2 + offset
    pipe = [{'x': pipeX, 'y': -y1}, {'x': pipeX, 'y': y2}]
    return pipe

if __name__ == "__main__":
    pygame.init()
    FPSCLOCK = pygame.time.Clock()
    pygame.display.set_caption('Flappy Bird by Mansi (with DB & Restart/Quit)')
    GAME_SPRITES['numbers'] = tuple(pygame.image.load(f'gallery/sprites/{i}.png').convert_alpha() for i in range(10))
    GAME_SPRITES['message'] = pygame.image.load('gallery/sprites/message.png').convert_alpha()
    GAME_SPRITES['base'] = pygame.image.load('gallery/sprites/base.png').convert_alpha()
    GAME_SPRITES['pipe'] = (pygame.transform.rotate(pygame.image.load(PIPE).convert_alpha(), 180),
                            pygame.image.load(PIPE).convert_alpha())
    GAME_SOUNDS['die'] = pygame.mixer.Sound('gallery/audio/die.wav')
    GAME_SOUNDS['hit'] = pygame.mixer.Sound('gallery/audio/hit.wav')
    GAME_SOUNDS['point'] = pygame.mixer.Sound('gallery/audio/point.wav')
    GAME_SOUNDS['swoosh'] = pygame.mixer.Sound('gallery/audio/swoosh.wav')
    GAME_SOUNDS['wing'] = pygame.mixer.Sound('gallery/audio/wing.wav')
    GAME_SPRITES['background'] = pygame.image.load(BACKGROUND).convert()
    GAME_SPRITES['player'] = pygame.image.load(PLAYER).convert_alpha()

    init_db()
    nameInputScreen()  # Ask name only once per run

    while True:
        welcomeScreen()
        mainGame()
