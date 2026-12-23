"""Provjera da fast_game.py igra točno po pravilima iz game.py. Pokretanje: python test_fast_game.py"""
from pathlib import Path

import numpy as np
from fast_game import play
from game import Game
from network import NeuralNetwork

MAX_SCORE = 40


def play_real_game(network, seed):
    game = Game(seed)
    while not game.done and game.score < MAX_SCORE:
        game.step(network.decide(game.get_inputs()))
    return game.score, game.frames


def as_population(network):
    return [array[None] for array in (network.weights_input_hidden, network.bias_hidden,
                                      network.weights_hidden_output, network.bias_output)]


def test_same_result_as_real_game():
    np.random.seed(0)
    # slučajne mreže brzo padnu na tlo ili udare u strop, a istrenirane prolaze prepreke
    networks = [NeuralNetwork(4, size, 1) for size in (3, 5, 8) for _ in range(20)]
    folder = Path(__file__).parent
    networks += [NeuralNetwork.load(path)[0] for path in sorted(folder.glob("*.npz"))]

    seeds = range(12)
    for network in networks:
        scores, frames = play(as_population(network), seeds, MAX_SCORE)
        for i, seed in enumerate(seeds):
            assert (scores[0, i], frames[0, i]) == play_real_game(network, seed)
    print(f"{len(networks) * len(seeds)} games identical")


if __name__ == "__main__":
    test_same_result_as_real_game()
