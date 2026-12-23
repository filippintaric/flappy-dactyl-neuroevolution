"""Crtanje svega što stoji ispred scene: bodovi, početni ekran i kraj igre."""
from functools import lru_cache
import pygame
from settings import *
from sprites import OUTLINE, PIXEL, SAND, SAND_EDGE, WINDOW_HEIGHT, from_text

WHITE = (255, 255, 255)
YELLOW = (250, 210, 60)

# sve po čemu se ekrani dvaju izgleda razlikuju; ključ je vrijednost theme iz main.py
STYLES = {
    'bird': {
        'title': "FLAPPY BIRD",
        'title_size': 8,
        'button': (240, 120, 40),
        'button_hover': (255, 150, 60),
        'hint': OUTLINE,              # sitni tekst na početnom ekranu
        'panel': SAND,
        'panel_edge': SAND_EDGE,
        'panel_label': (240, 120, 40),
        'medal_slot': (206, 198, 130),  # prazno mjesto za medalju
    },
    'cave': {
        'title': "FLAPPY DACTYL",
        'title_size': 7,              # dulji naslov, pa manja slova
        'button': (28, 128, 138),
        'button_hover': (40, 156, 166),
        'hint': (214, 204, 226),
        'panel': (92, 76, 98),
        'panel_edge': (138, 116, 126),
        'panel_label': (240, 184, 120),
        'medal_slot': (72, 58, 80),
    },
}

CENTER_X = SCREEN_WIDTH // 2
BUTTON = pygame.Rect(0, 0, 210, 56)
BUTTON.center = (CENTER_X, 420)
THEME_BUTTON = pygame.Rect(SCREEN_WIDTH - 110, 14, 96, 38)  # gore desno, za promjenu izgleda
AI_BUTTON = THEME_BUTTON.move(-106, 0)  # lijevo od njega, za izbor tko igra

FLASH_MS = 250  # trajanje bijelog bljeska nakon sudara, u milisekundama

# najmanji broj bodova za medalju, od najbolje prema najslabijoj
MEDALS = [
    (40, (225, 240, 240)),  # platina
    (30, (250, 200, 50)),   # zlato
    (20, (190, 195, 200)),  # srebro
    (10, (205, 125, 60)),   # bronca
]

# slova 5x7 zapisana kao u sprites.py, samo ona koja igra koristi
FONT = {
    'A': [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    'B': ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    'C': [".####", "#....", "#....", "#....", "#....", "#....", ".####"],
    'D': ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    'E': ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    'F': ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    'G': [".####", "#....", "#....", "#..##", "#...#", "#...#", ".####"],
    'I': ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"],
    'L': ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    'M': ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    'O': [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    'P': ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    'R': ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    'S': [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    'T': ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    'U': ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    'V': ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    'Y': ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    '0': [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    '1': ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."],
    '2': ["####.", "....#", "....#", ".###.", "#....", "#....", "#####"],
    '3': ["####.", "....#", "....#", ".###.", "....#", "....#", "####."],
    '4': ["#...#", "#...#", "#...#", "#####", "....#", "....#", "....#"],
    '5': ["#####", "#....", "#....", "####.", "....#", "....#", "####."],
    '6': [".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."],
    '7': ["#####", "....#", "....#", "...#.", "..#..", "..#..", "..#.."],
    '8': [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
    '9': [".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."],
    ' ': ["....."] * 7,
}


@lru_cache(maxsize=64)
def text_image(text, size, color, outlined):
    """Tekst, po želji s tamnim obrubom. Pamti gotove slike da se ne crtaju iznova svaki frame."""
    # sedam redova cijelog teksta: isti red svakog slova, s praznim stupcem između
    rows = [".".join(FONT[char][y] for char in text) for y in range(7)]

    def letters(c):
        small = from_text(rows, {'#': c})
        return pygame.transform.scale(small, (small.get_width() * size, small.get_height() * size))

    front = letters(color)
    if not outlined:
        return front

    dark = letters(OUTLINE)
    image = pygame.Surface((front.get_width() + 2 * PIXEL, front.get_height() + 3 * PIXEL), pygame.SRCALPHA)
    # obrub: tamna kopija pomaknuta u svim smjerovima, a dolje još malo za sjenu
    for dx in (0, PIXEL, 2 * PIXEL):
        for dy in (0, PIXEL, 2 * PIXEL, 3 * PIXEL):
            image.blit(dark, (dx, dy))
    image.blit(front, (PIXEL, PIXEL))
    return image


def draw_text(screen, text, size, center, color=WHITE):
    image = text_image(text, size, color, True)
    screen.blit(image, image.get_rect(center=center))


def draw_label(screen, text, size, center, color):
    """Sitni tekst bez obruba: obrub bi mu popunio razmake između slova."""
    image = text_image(text, size, color, False)
    screen.blit(image, image.get_rect(center=center))


def draw_box(screen, rect, color, edge):
    """Okvir u stilu igre: tamni rub, svijetla crta i ispuna."""
    pygame.draw.rect(screen, OUTLINE, rect, border_radius=6)
    pygame.draw.rect(screen, edge, rect.inflate(-6, -6), border_radius=4)
    pygame.draw.rect(screen, color, rect.inflate(-12, -12), border_radius=2)


def draw_button(screen, label, style, rect=BUTTON, size=4):
    hovered = rect.collidepoint(pygame.mouse.get_pos())
    draw_box(screen, rect, style['button_hover'] if hovered else style['button'], WHITE)
    draw_label(screen, label, size, rect.center, WHITE)


def draw_theme_button(screen, other_theme, style):
    """Na gumbu piše izgled na koji se prelazi, a ne trenutni."""
    draw_button(screen, other_theme.upper(), style, THEME_BUTTON, 3)


def draw_ai_button(screen, ai_on, style):
    """Kao i kod izgleda, piše tko će igrati nakon klika."""
    draw_button(screen, "YOU" if ai_on else "AI", style, AI_BUTTON, 3)


def medal_color(score):
    for minimum, color in MEDALS:
        if score >= minimum:
            return color
    return None


def draw_medal(screen, score, center, slot_color):
    color = medal_color(score)
    if color is None:
        pygame.draw.circle(screen, slot_color, center, 30)
        return
    pygame.draw.circle(screen, OUTLINE, center, 33)
    pygame.draw.circle(screen, color, center, 30)
    pygame.draw.circle(screen, WHITE, center, 24, width=3)


def draw_score(screen, score):
    draw_text(screen, str(score), 7, (CENTER_X, 60))


def draw_start(screen, style, ai_on):
    draw_text(screen, style['title'], style['title_size'], (CENTER_X, 140))
    draw_text(screen, "GET READY", 5, (CENTER_X, 300), YELLOW)
    draw_button(screen, "START", style)
    hint = "AI PLAYS FOR YOU" if ai_on else "SPACE OR TAP TO FLAP"
    draw_label(screen, hint, 3, (CENTER_X, 480), style['hint'])


def draw_game_over(screen, score, best, elapsed, style):
    """elapsed = koliko je milisekundi prošlo od sudara."""
    draw_text(screen, "GAME OVER", 8, (CENTER_X, 140), YELLOW)

    panel = pygame.Rect(0, 0, 330, 170)  # dovoljno uzak da ne prekrije pticu
    panel.center = (CENTER_X, 290)
    draw_box(screen, panel, style['panel'], style['panel_edge'])
    left, right = panel.left + 90, panel.right - 90
    draw_label(screen, "MEDAL", 3, (left, panel.top + 34), style['panel_label'])
    draw_medal(screen, score, (left, panel.top + 100), style['medal_slot'])
    draw_label(screen, "SCORE", 3, (right, panel.top + 34), style['panel_label'])
    draw_text(screen, str(score), 4, (right, panel.top + 65))
    draw_label(screen, "BEST", 3, (right, panel.top + 106), style['panel_label'])
    draw_text(screen, str(best), 4, (right, panel.top + 137))

    draw_button(screen, "RESTART", style)

    if elapsed < FLASH_MS:
        flash = pygame.Surface((SCREEN_WIDTH, WINDOW_HEIGHT))
        flash.fill(WHITE)
        flash.set_alpha(int(255 * (1 - elapsed / FLASH_MS)))  # sve prozirnije
        screen.blit(flash, (0, 0))
