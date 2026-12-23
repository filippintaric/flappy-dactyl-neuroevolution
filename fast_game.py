"""Ista pravila kao game.py, ali tisuće ptica odjednom pomoću NumPyja, za brži trening.

Sve ptice lete istom brzinom, pa je u svakom frameu prepreka na istom mjestu za sve.
Razlikuju se samo visina i brzina ptice te visina otvora, a to su ovdje nizovi.
Ako se promijeni game.py, treba promijeniti i ovo. test_fast_game.py provjerava slažu li se.
"""
import random

import numpy as np
from game import next_height
from settings import *

BIRD_X = 200  # kao u Game.reset
START_Y = 300


def course(seed, length):
    """Visine otvora, iste kakve bi napravio Game(seed)."""
    rng = random.Random(seed)
    heights, height = [], 300
    for _ in range(length):
        height = next_height(height, rng)
        heights.append(height)
    return heights


def play(weights, seeds, max_score):
    """Svaka mreža odigra svaku stazu. Vraća dvije tablice [mreža, staza]: bodove i frameove.

    weights = (ulaz-skriveni, bias skrivenog, skriveni-izlaz, bias izlaza), a prva
    dimenzija svakog niza je redni broj mreže.
    """
    networks, courses = len(weights[0]), len(seeds)
    heights = np.array([course(seed, max_score + 2) for seed in seeds], dtype=float)
    scores = np.zeros((networks, courses), dtype=int)
    frames = np.zeros((networks, courses), dtype=int)

    # jedna ptica za svaki par (mreža, staza); mrtve se izbacuju iz svih nizova
    net, track = [index.ravel() for index in np.indices((networks, courses))]
    y = np.full(len(net), float(START_Y))
    velocity = np.zeros(len(net))
    w1, b1, w2, b2 = [array[net] for array in weights]

    frame = 0
    ahead = 0   # prepreka koju mreža gleda (kao Game.next_pipe)
    near = 0    # prepreka u koju se ptica trenutno može zabiti
    passed = 0

    def pipe_x(number):
        return FIRST_PIPE_X + number * PIPE_DISTANCE - frame * PIPE_SPEED

    while len(net) and passed < max_score:
        # odluka mreže: isti ulazi kao Game.get_inputs, isti račun kao NeuralNetwork.forward
        while pipe_x(ahead) + PIPE_WIDTH <= BIRD_X:
            ahead += 1
        inputs = np.stack([y / SCREEN_HEIGHT,
                           velocity / max(MAX_FALL_SPEED, abs(JUMP_VELOCITY)),
                           np.full(len(y), (pipe_x(ahead) - BIRD_X) / SCREEN_WIDTH),
                           (heights[track, ahead] - y) / SCREEN_HEIGHT], axis=1)
        hidden = np.tanh((inputs[:, None, :] @ w1)[:, 0] + b1)
        # sigmoid(x) > 0.5 je isto što i x > 0
        jump = (hidden * w2[:, :, 0]).sum(axis=1) + b2[:, 0] > 0

        # pomak ptice i prepreka
        velocity = np.where(jump, JUMP_VELOCITY, velocity)
        velocity = np.minimum(velocity + GRAVITY, MAX_FALL_SPEED)
        y = y + velocity
        frame += 1

        # sudar kruga i pravokutnika: dx je isti za sve, dy ovisi o ptici
        x = pipe_x(near)
        dx = BIRD_X - max(x, min(BIRD_X, x + PIPE_WIDTH))
        reach = BIRD_RADIUS ** 2 - dx ** 2
        gap = heights[track, near]
        to_top = np.maximum(0, y - (gap - PIPE_GAP // 2))
        to_bottom = np.maximum(0, (gap + PIPE_GAP // 2) - y)
        dead = (to_top ** 2 < reach) | (to_bottom ** 2 < reach)

        if passed == near and x + PIPE_WIDTH < BIRD_X:
            scores[net[~dead], track[~dead]] += 1
            passed += 1
        if x + PIPE_WIDTH < BIRD_X - BIRD_RADIUS:
            near += 1

        # strop zaustavlja pticu, a tlo je ruši
        ceiling = ~dead & (y - BIRD_RADIUS < 0)
        y = np.where(ceiling, BIRD_RADIUS, y)
        velocity = np.where(ceiling, 0, velocity)
        dead |= y + BIRD_RADIUS > GROUND_Y

        if dead.any():
            frames[net[dead], track[dead]] = frame
            alive = ~dead
            net, track, y, velocity = net[alive], track[alive], y[alive], velocity[alive]
            w1, b1, w2, b2 = w1[alive], b1[alive], w2[alive], b2[alive]

    frames[net, track] = frame
    return scores, frames
