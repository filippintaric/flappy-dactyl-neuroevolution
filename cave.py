"""Špiljski izgled igre: pterodaktil umjesto ptice, stalaktiti i stalagmiti umjesto cijevi.

Kao i sprites.py, ovo je samo crtanje. Sudari i dalje koriste iste pravokutnike iz game.py.
Sve mjere u crtežima su u "pikselima crteža"; enlarge() ih na kraju poveća PIXEL puta.
"""
import random
import pygame
from settings import *
from sprites import GROUND_HEIGHT, PIXEL, Scene, enlarge

INK = (30, 22, 40)  # tamni obrub
WHITE = (255, 255, 255)

# pterodaktil
SKIN = (214, 128, 72)
SKIN_DARK = (160, 84, 56)
SKIN_LIGHT = (240, 184, 120)
CREST = (220, 70, 60)

# stijene, od svijetle (lijevo) prema tamnoj (desno): (dokle seže nijansa, boja)
ROCK_SHADES = [
    (0.16, (178, 156, 154)),
    (0.45, (138, 116, 126)),
    (0.74, (106, 86, 102)),
    (1.00, (76, 60, 80)),
]
ROCK_CRACK = (88, 70, 88)
ROCK_WIDTH = 28   # širina slike; sama stijena je uža, otprilike kao PIPE_WIDTH
MOUND_WIDTH = 42  # proširenje gdje stijena izlazi iz stropa ili poda
MOUND_HEIGHT = 12
SPIKES_HEIGHT = 45  # koliko piksela na ekranu zauzimaju šiljci prije nego stijena dosegne punu širinu

# pozadina
CAVE_BANDS = [(38, 32, 58), (44, 38, 68), (52, 46, 80), (60, 56, 92), (52, 46, 80), (44, 38, 68)]
FAR_ROCKS = (50, 43, 74)
NEAR_ROCKS = (40, 34, 60)
CRYSTALS = [(90, 220, 220), (190, 120, 240)]

# tlo
FLOOR = (66, 52, 70)
FLOOR_TOP = (110, 90, 106)
FLOOR_SHADOW = (48, 38, 54)
FLOOR_LINE = (86, 70, 90)
FLOOR_PEBBLE = (140, 118, 130)
FLOOR_PATTERN = 80  # nakon koliko se piksela crteža uzorak tla ponavlja

# krila kao mnogokuti: gore, sredina, dolje. Prve dvije točke su na tijelu.
FAR_WING = [
    [(13, 11), (17, 11), (17, 3), (14, 4)],
    [(13, 11), (17, 11), (12, 7), (10, 8)],
    [(13, 13), (17, 13), (16, 19), (13, 18)],
]
NEAR_WING = [
    [(10, 11), (16, 11), (10, 1), (3, 3), (8, 6)],
    [(9, 11), (16, 11), (7, 7), (1, 9), (7, 11)],
    [(10, 12), (16, 12), (10, 21), (4, 20), (8, 17)],
]
WING_ORDER = [0, 1, 2, 1]  # gore, sredina, dolje, sredina


def add_outline(image):
    """Dodaje tamni obrub oko svega što na slici nije prozirno."""
    shape = pygame.mask.from_surface(image).to_surface(setcolor=INK, unsetcolor=(0, 0, 0, 0))
    result = pygame.Surface(image.get_size(), pygame.SRCALPHA)
    for offset in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        result.blit(shape, offset)
    result.blit(image, (0, 0))
    return result


def make_pterodactyl(pose):
    """Crta se odostraga prema naprijed: dalje krilo, tijelo, glava, bliže krilo."""
    image = pygame.Surface((30, 24), pygame.SRCALPHA)
    pygame.draw.polygon(image, SKIN_DARK, FAR_WING[pose])

    pygame.draw.polygon(image, SKIN, [(4, 13), (10, 10), (10, 14)])            # rep
    pygame.draw.ellipse(image, SKIN, (8, 9, 11, 6))                            # tijelo
    pygame.draw.line(image, SKIN_LIGHT, (10, 14), (16, 14))                    # trbuh
    pygame.draw.polygon(image, SKIN, [(16, 10), (19, 7), (21, 9), (18, 13)])   # vrat
    pygame.draw.rect(image, SKIN, (18, 6, 5, 4))                               # glava
    pygame.draw.polygon(image, CREST, [(19, 6), (12, 3), (18, 8)])             # kresta
    pygame.draw.polygon(image, SKIN_LIGHT, [(22, 6), (28, 9), (22, 9)])        # kljun
    pygame.draw.line(image, SKIN_DARK, (22, 10), (26, 10))

    wing = NEAR_WING[pose]
    pygame.draw.polygon(image, SKIN_LIGHT, wing)
    pygame.draw.line(image, SKIN_DARK, wing[1], wing[2])

    pygame.draw.rect(image, WHITE, (20, 6, 2, 2))                              # oko
    pygame.draw.line(image, INK, (21, 6), (21, 7))
    return enlarge(add_outline(image))


def draw_spike(image, rng, center, tip, half_width, slope):
    """Jedan šiljak: od vrha (red tip) se širi do half_width, pa ide ravno do dna slike."""
    height = image.get_height()
    wobble = 0
    for y in range(tip, height):
        if y % 5 == 0:
            wobble = rng.randint(-1, 1)  # mali pomak, da rub ne bude savršeno ravan
        half = min(half_width, 1 + (y - tip) * slope)
        middle = center + (wobble if half > 3 else 0)
        left, right = max(2, int(middle - half)), min(25, int(middle + half))
        for x in range(left, right + 1):
            position = (x - left) / max(1, right - left)  # 0 = lijevi rub, 1 = desni
            color = next(color for limit, color in ROCK_SHADES if position <= limit)
            image.set_at((x, y), color)
    for y in range(tip + 14, height, 13):
        pygame.draw.line(image, ROCK_CRACK, (center - 1, y), (center + 2, y + 1))


def make_rock(seed):
    """Stalagmit pune visine: dva bočna šiljka i glavni ispred njih.

    Skupina šiljaka ispunjava gotovo cijeli pravokutnik sudara, pa se ptica
    ne sudara s praznim prostorom kao što bi kod jednog tankog šiljka.
    """
    rng = random.Random(seed)
    image = pygame.Surface((ROCK_WIDTH, GROUND_Y // PIXEL + 1), pygame.SRCALPHA)
    main_center = rng.choice((12, 14, 15))
    draw_spike(image, rng, 6, 5 + rng.randint(0, 3), 5, 0.45)
    draw_spike(image, rng, 21, 4 + rng.randint(0, 4), 5, 0.45)
    draw_spike(image, rng, main_center, 1, 7, 0.5)  # red 0 ostaje za obrub
    return enlarge(add_outline(image)).convert_alpha()


def make_mound():
    """Proširenje na dnu stalagmita."""
    rng = random.Random(5)
    image = pygame.Surface((MOUND_WIDTH, MOUND_HEIGHT), pygame.SRCALPHA)
    middle = MOUND_WIDTH // 2
    for y in range(MOUND_HEIGHT):
        # kvadrat daje zaobljen prijelaz: gore se jedva širi, pri dnu naglo
        half = 13 + int((y / (MOUND_HEIGHT - 1)) ** 2 * 7) + rng.randint(0, 1)
        pygame.draw.line(image, ROCK_SHADES[2][1], (middle - half, y), (middle - 1 + half, y))
        pygame.draw.line(image, ROCK_SHADES[1][1], (middle - half, y), (middle - half // 3, y))
    return enlarge(add_outline(image)).convert_alpha()


def draw_distant_rocks(image, rng, color, count, lengths, width):
    """Red dalekih šiljaka na stropu i na podu."""
    w, h = image.get_size()
    for i in range(count + 1):
        for on_ceiling in (False, True):
            x = i * w // count + rng.randint(-5, 5)
            length = rng.randint(*lengths)
            half = rng.randint(width // 2, width)
            base, tip = (0, length) if on_ceiling else (h, h - length)
            pygame.draw.polygon(image, color, [(x - half, base), (x + half, base), (x + 1, tip), (x - 1, tip)])


def draw_crystal(image, x, y, color):
    # tri prozirna kruga jedan preko drugog: sredina ispadne najsvjetlija
    glow = pygame.Surface((30, 30), pygame.SRCALPHA)
    for radius in (14, 10, 6):
        pygame.draw.circle(glow, (*color, 22), (15, 15), radius)
    image.blit(glow, (x - 15, y - 18))
    for dx, length in ((-3, 5), (0, 10), (3, 7)):
        pygame.draw.polygon(image, color, [(x + dx - 2, y), (x + dx + 2, y), (x + dx + dx // 2, y - length)])


def make_cave_background():
    w, h = SCREEN_WIDTH // PIXEL + 1, GROUND_Y // PIXEL + 1
    # 24 bita = bez kanala za prozirnost. Inače bi prozirni sjaj kristala i pozadinu
    # označio kao prozirnu, pa bi se iza ptice i stijena vidjeli crni pravokutnici.
    image = pygame.Surface((w, h), depth=24)
    # vlastiti generator, da se ne troše slučajni brojevi kojima igra bira visine
    rng = random.Random(9)

    band = h // len(CAVE_BANDS) + 1
    for i, color in enumerate(CAVE_BANDS):
        pygame.draw.rect(image, color, (0, i * h // len(CAVE_BANDS), w, band))

    draw_distant_rocks(image, rng, FAR_ROCKS, 13, (35, 80), 13)
    draw_distant_rocks(image, rng, NEAR_ROCKS, 17, (14, 48), 10)
    for _ in range(9):
        x, y = rng.randint(4, w - 4), h - rng.randint(4, 20)
        draw_crystal(image, x, y, rng.choice(CRYSTALS))
    return enlarge(image).convert()


def make_cave_floor():
    # jedan uzorak širi od ekrana, da se pri pomicanju ne vidi kraj
    width = SCREEN_WIDTH // PIXEL + 1 + FLOOR_PATTERN
    image = pygame.Surface((width, GROUND_HEIGHT // PIXEL + 1))
    image.fill(FLOOR)
    pygame.draw.rect(image, FLOOR_TOP, (0, 0, width, 5))
    pygame.draw.rect(image, INK, (0, 0, width, 1))
    pygame.draw.rect(image, FLOOR_SHADOW, (0, 5, width, 1))

    rng = random.Random(3)
    lines = [(rng.randint(0, 68), rng.randint(9, 30), rng.randint(4, 10)) for _ in range(16)]
    pebbles = [rng.randint(0, 74) for _ in range(9)]
    # isti detalji u svakom ponavljanju, zato je skok natrag na početak nevidljiv
    for start in range(0, width, FLOOR_PATTERN):
        for x, y, length in lines:
            pygame.draw.line(image, FLOOR_LINE, (start + x, y), (start + x + length, y))
        for x in pebbles:
            pygame.draw.rect(image, FLOOR_PEBBLE, (start + x, 1, 3, 2))
    return enlarge(image).convert()


class CaveScene(Scene):
    """Isto sučelje kao Scene. Nagib, mahanje i lebdenje (draw_bird) nasljeđuje bez promjene."""

    def __init__(self):
        self.background = make_cave_background()
        self.ground = make_cave_floor()
        self.bird_frames = [make_pterodactyl(pose) for pose in WING_ORDER]
        self.stalagmites = [make_rock(seed) for seed in (1, 2, 3)]
        self.stalactites = [pygame.transform.flip(rock, False, True) for rock in self.stalagmites]
        self.floor_mound = make_mound()
        self.ceiling_mound = pygame.transform.flip(self.floor_mound, False, True)

    def draw(self, screen, game, flying=True):
        screen.blit(self.background, (0, 0))
        for pipe in game.pipes:
            self.draw_rocks(screen, pipe)
        shift = game.frames * PIPE_SPEED % (FLOOR_PATTERN * PIXEL)
        screen.blit(self.ground, (-shift, GROUND_Y))
        self.draw_bird(screen, game, flying)

    def draw_rocks(self, screen, pipe):
        # visina se ne mijenja dok je prepreka na ekranu, pa ni njezin oblik
        shape = pipe.height % len(self.stalagmites)
        top, bottom = self.stalactites[shape], self.stalagmites[shape]
        middle = pipe.x + PIPE_WIDTH // 2

        x = middle - bottom.get_width() // 2
        screen.blit(top, (x, pipe.top - top.get_height()))
        screen.blit(bottom, (x, pipe.bottom))

        # kod kratkih stijena proširenje se povuče u strop ili pod, da ne prekrije šiljke
        x = middle - self.floor_mound.get_width() // 2
        height = self.floor_mound.get_height()
        screen.blit(self.ceiling_mound, (x, min(0, pipe.top - SPIKES_HEIGHT - height)))
        # jedan red niže, da obrub donjeg kraja ostane skriven iza tla
        screen.blit(self.floor_mound, (x, max(GROUND_Y - height + PIXEL, pipe.bottom + SPIKES_HEIGHT)))
