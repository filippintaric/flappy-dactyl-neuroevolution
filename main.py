# paketi za verziju u pregledniku (pygbag); na računalu ovo je običan komentar
# /// script
# dependencies = ["numpy"]
# ///
import asyncio
from pathlib import Path
import pygame
from settings import *
from game import Game
from network import NeuralNetwork
from sprites import Scene, WINDOW_HEIGHT
from cave import CaveScene
import screens

AI_FILE = Path(__file__).with_name("ai_network.npz")  # najpouzdanija mreža iz train_best.py
OTHER_THEME = {'cave': 'bird', 'bird': 'cave'}


async def main():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption("Flappy Dactyl")
    clock = pygame.time.Clock()

    theme = 'cave'  # početni izgled: 'cave' (pterodaktil u špilji) ili 'bird' (Flappy Bird)
    state = 'start' # start, playing, game_over

    #inicijalizacija igre
    game = Game()
    scenes = {'cave': CaveScene(), 'bird': Scene()}  # oba izgleda spremna, pa je promjena trenutna
    running = True
    ai_network, _ = NeuralNetwork.load(AI_FILE)
    ai_on = False    # igra li trenutno mreža
    ai_helped = False  # je li mreža igrala u ovoj rundi; takav rezultat ne ulazi u best
    best = 0      # najbolji rezultat dok je prozor otvoren
    died_at = 0   # vrijeme sudara, za bljesak

    while running:

        #provjera događaja
        jump = False
        start = False
        for event in pygame.event.get():
            #button 1 je lijeva tipka; bez toga bi i kotačić miša klikao gumbe
            clicked = event.type == pygame.MOUSEBUTTONDOWN and event.button == 1
            if event.type == pygame.QUIT:
                running = False
            elif event.type==pygame.KEYDOWN and event.key == pygame.K_SPACE and state == "playing":
                jump = True
            elif clicked and screens.THEME_BUTTON.collidepoint(event.pos):
                theme = OTHER_THEME[theme]
            elif clicked and screens.AI_BUTTON.collidepoint(event.pos):
                ai_on = not ai_on
            elif clicked and state == "playing":
                jump = True  # klik bilo gdje drugdje, jer mobitel nema razmaknicu
            elif clicked and screens.BUTTON.collidepoint(event.pos):
                start = True
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN:
                start = True

        #nova runda, bilo klikom na gumb ili tipkom Enter
        if start and state != "playing":
            game.reset()
            ai_helped = False
            state = "playing"

        #logika igre
        if (state == 'playing'):

            if ai_on:
                #mreža dobiva ista četiri broja kao u treningu, a razmaknica se zanemaruje
                jump = ai_network.decide(game.get_inputs())
                ai_helped = True

            game.step(jump)

            if game.done:
                state = 'game_over'
                if not ai_helped:
                    best = max(best, game.score)
                died_at = pygame.time.get_ticks()

        #crtanje
        style = screens.STYLES[theme]
        scenes[theme].draw(screen, game, flying=state != 'start')

        #prikazivanje početnog ekrana, bodova ili ekrana završene igre
        if state == 'start':
            screens.draw_start(screen, style, ai_on)
        elif state == 'playing':
            screens.draw_score(screen, game.score)
        elif state == 'game_over':
            screens.draw_game_over(screen, game.score, best, pygame.time.get_ticks() - died_at, style)
        screens.draw_theme_button(screen, OTHER_THEME[theme], style)
        screens.draw_ai_button(screen, ai_on, style)

        pygame.display.flip()

        clock.tick(60)
        await asyncio.sleep(0)  # u pregledniku svaki frame mora vratiti kontrolu stranici

    pygame.quit()


asyncio.run(main())
