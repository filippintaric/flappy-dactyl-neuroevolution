"""Prozor za gledanje treninga: crta sve žive ptice jedne generacije zajedno."""
import pygame
from settings import *
from sprites import Scene, WINDOW_HEIGHT
import screens


class Spectator:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, WINDOW_HEIGHT))
        self.clock = pygame.time.Clock()
        self.scene = Scene()

    def start_generation(self, number):
        """Zove se i za generacije koje se ne gledaju, da prozor ne djeluje zamrznuto."""
        pygame.display.set_caption(f"Generation {number}")
        self.handle_events()

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                raise SystemExit  # zatvaranje prozora prekida trening

    def draw(self, games):
        self.handle_events()
        # sve igre imaju iste cijevi, pa scenu crtamo jednom, a zatim samo ostale ptice
        self.scene.draw(self.screen, games[0])
        for game in games[1:]:
            self.scene.draw_bird(self.screen, game, True)
        screens.draw_score(self.screen, games[0].score)
        pygame.display.flip()
        self.clock.tick(60)
