"""Crtanje scene: pozadina, cijevi, tlo i ptica.

Ovdje je samo izgled. Pravila igre su u game.py i ova datoteka ih ne mijenja.
"""
import math
import random
import pygame
from settings import *

PIXEL = 3            # jedan "piksel" crteža = 3x3 piksela na ekranu
GROUND_HEIGHT = 100  # visina nacrtanog tla
WINDOW_HEIGHT = GROUND_Y + GROUND_HEIGHT  # prozor je viši od SCREEN_HEIGHT, igra to ne zna

PIPE_LIP = 4           # koliko rub cijevi viri sa svake strane (samo izgled)
PIPE_LIP_HEIGHT = 36
STRIPE = 24            # širina jednog uzorka pruga na travi

OUTLINE = (84, 56, 71)
SKY = (78, 192, 202)
CLOUD = (233, 252, 217)
BUILDING = (163, 220, 208)
WINDOW = (199, 236, 214)
BUSH = (130, 219, 122)
BUSH_EDGE = (99, 196, 112)
SAND = (222, 216, 149)
SAND_EDGE = (208, 184, 104)
GRASS_LIGHT = (156, 230, 89)
GRASS_DARK = (115, 191, 46)

# nijanse cijevi slijeva nadesno: (udio širine, boja)
PIPE_SHADES = [
    (0.10, (155, 227, 89)),
    (0.12, (228, 253, 139)),
    (0.38, (155, 227, 89)),
    (0.22, (115, 191, 46)),
    (0.18, (85, 128, 34)),
]

# crteži od znakova: svaki znak je jedan piksel, točka je prozirno
BIRD_COLORS = {
    'K': OUTLINE,
    'L': (250, 228, 140),
    'Y': (248, 200, 40),
    'O': (232, 134, 30),
    'W': (250, 250, 250),
    'R': (250, 90, 50),
}
BIRD = [
    "......KKKKKK.....",
    "....KKLLLKWWK....",
    "...KLLYYKWWWWK...",
    "..KLYYYYKWWWKWK..",
    ".KLYYYYYKWWWKWK..",
    ".KYYYYYYYKWWWWK..",
    ".KYYYYYYYYKKKKKK.",
    ".KYYYYYYYKRRRRRRK",
    ".KOYYYYYKRKKKKKK.",
    "..KOOOOOOKRRRRRK.",
    "...KKOOOOOKKKKK..",
    ".....KKKKK.......",
]
WING = [
    ".KKKKK.",
    "KWWWWLK",
    "KLLLLK.",
    ".KKKK..",
]
WING_ROWS = [3, 5, 7, 5]  # red u kojem je krilo: gore, sredina, dolje, sredina
FRAMES_PER_WING = 5


def from_text(rows, colors):
    """Pretvara crtež od znakova u sliku."""
    image = pygame.Surface((len(rows[0]), len(rows)), pygame.SRCALPHA)
    for y, row in enumerate(rows):
        for x, char in enumerate(row):
            if char != '.':
                image.set_at((x, y), colors[char])
    return image


def enlarge(image):
    """Povećava sliku bez zamućivanja, tako da pikseli ostanu vidljivi."""
    return pygame.transform.scale(image, (image.get_width() * PIXEL, image.get_height() * PIXEL))


def make_bird_frames():
    body = from_text(BIRD, BIRD_COLORS)
    wing = from_text(WING, BIRD_COLORS)
    frames = []
    for row in WING_ROWS:
        frame = body.copy()
        frame.blit(wing, (0, row))
        frames.append(enlarge(frame))
    return frames


def make_background():
    # crta se u malom pa se poveća, zato izgleda pikselizirano
    width = SCREEN_WIDTH // PIXEL + 1
    height = GROUND_Y // PIXEL + 1
    image = pygame.Surface((width, height))
    image.fill(SKY)

    # vlastiti generator: isti krajolik svaki put, a slučajne visine cijevi ostaju netaknute
    rng = random.Random(4)

    for x in range(0, width + 12, 12):
        pygame.draw.circle(image, CLOUD, (x, height - 46 + rng.randint(-5, 5)), rng.randint(9, 14))
    pygame.draw.rect(image, CLOUD, (0, height - 46, width, 46))

    x = 0
    while x < width:
        w, h = rng.randint(9, 15), rng.randint(26, 48)
        top = height - h
        pygame.draw.rect(image, BUILDING, (x, top, w, h))
        for wy in range(top + 3, height, 5):
            for wx in range(x + 2, x + w - 2, 4):
                pygame.draw.rect(image, WINDOW, (wx, wy, 2, 2))
        x += w + rng.randint(0, 6)

    bushes = [(x, height - 10 + rng.randint(-3, 3), rng.randint(7, 11)) for x in range(0, width + 10, 10)]
    for bx, by, r in bushes:
        pygame.draw.circle(image, BUSH_EDGE, (bx, by), r + 1)
    for bx, by, r in bushes:
        pygame.draw.circle(image, BUSH, (bx, by), r)
    pygame.draw.rect(image, BUSH, (0, height - 8, width, 8))

    return enlarge(image).convert()


def shaded_box(width, height):
    """Pravokutnik s tamnim rubom i okomitim nijansama, za tijelo i rub cijevi."""
    image = pygame.Surface((width, height))
    image.fill(OUTLINE)
    inner = width - 2 * PIXEL
    x = 0
    for share, color in PIPE_SHADES:
        # zadnja nijansa ide do kraja, da zaokruživanje ne ostavi rupu
        w = inner - x if color == PIPE_SHADES[-1][1] else round(inner * share)
        pygame.draw.rect(image, color, (PIXEL + x, PIXEL, w, height - 2 * PIXEL))
        x += w
    return image


def make_pipe():
    """Donja cijev pune visine, s rubom na vrhu. Gornja je ista slika okrenuta naopako."""
    image = pygame.Surface((PIPE_WIDTH + 2 * PIPE_LIP, GROUND_Y), pygame.SRCALPHA)
    image.blit(shaded_box(PIPE_WIDTH, GROUND_Y), (PIPE_LIP, 0))
    image.blit(shaded_box(PIPE_WIDTH + 2 * PIPE_LIP, PIPE_LIP_HEIGHT), (0, 0))
    return image.convert_alpha()


def make_ground():
    # jedan uzorak širi od ekrana, da se pri pomicanju ne vidi kraj
    width = SCREEN_WIDTH + STRIPE
    image = pygame.Surface((width, GROUND_HEIGHT))
    image.fill(SAND)
    pygame.draw.rect(image, GRASS_DARK, (0, 0, width, 21))
    for x in range(-STRIPE, width + STRIPE, STRIPE):
        # kose pruge od malih stepenica
        for step in range(6):
            pygame.draw.rect(image, GRASS_LIGHT, (x + 15 - step * PIXEL, 3 + step * PIXEL, 12, PIXEL))
    pygame.draw.rect(image, OUTLINE, (0, 0, width, PIXEL))
    pygame.draw.rect(image, GRASS_DARK, (0, 21, width, PIXEL))
    pygame.draw.rect(image, SAND_EDGE, (0, 24, width, PIXEL))
    return image.convert()


def bird_angle(velocity):
    """Nagib u stupnjevima: gore nakon skoka, zatim sve strmije prema dolje."""
    if velocity <= 2:
        return 20
    fall = (velocity - 2) / (MAX_FALL_SPEED - 2)  # 0 = tek počinje padati, 1 = najbrži pad
    return 20 - fall * 100


class Scene:
    """Slike se pripreme jednom, a zatim se u svakom frameu samo lijepe na ekran."""

    def __init__(self):
        self.background = make_background()
        self.pipe_bottom = make_pipe()
        self.pipe_top = pygame.transform.flip(self.pipe_bottom, False, True)
        self.ground = make_ground()
        self.bird_frames = make_bird_frames()

    def draw(self, screen, game, flying=True):
        screen.blit(self.background, (0, 0))
        for pipe in game.pipes:
            x = pipe.x - PIPE_LIP
            screen.blit(self.pipe_top, (x, pipe.top - GROUND_Y))
            screen.blit(self.pipe_bottom, (x, pipe.bottom))
        # tlo se pomiče istom brzinom kao cijevi i prekriva njihov donji kraj
        screen.blit(self.ground, (-(game.frames * PIPE_SPEED % STRIPE), GROUND_Y))
        self.draw_bird(screen, game, flying)

    def draw_bird(self, screen, game, flying):
        x, y = int(game.bird.x), int(game.bird.y)
        if flying:
            angle = bird_angle(game.bird.velocity)
            wing = game.frames // FRAMES_PER_WING % len(self.bird_frames)
        else:
            # na početnom ekranu igra stoji, pa lebdenje ide po satu, a ne po game.frames
            now = pygame.time.get_ticks()
            angle = 0
            wing = now // 90 % len(self.bird_frames)
            y += int(8 * math.sin(now / 200))
        if angle < -30:
            wing = 1  # u strmom padu ne maše krilima
        image = pygame.transform.rotate(self.bird_frames[wing], angle)
        screen.blit(image, image.get_rect(center=(x, y)))
