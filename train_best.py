"""Trening što pouzdanije mreže za AI način, i usporedba veličina skrivenog sloja po pouzdanosti.

train.py mjeri koliko brzo mreža prvi put dođe do 100. Ovdje je cilj da se mreža ne sruši,
pa se svaka ocjenjuje prosjekom na više staza: jedna laka staza više nije dovoljna.
"""
import os
os.environ["VECLIB_MAXIMUM_THREADS"] = "1"  # svaki proces koristi jednu jezgru, paralelno idu treninzi
os.environ["OPENBLAS_NUM_THREADS"] = "1"

import csv
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from fast_game import play
from network import INIT_SCALE, MUTATION_RATE, MUTATION_SIGMA, NeuralNetwork

HIDDEN_SIZES = [3, 4, 5, 6, 7, 8]
AI_HIDDEN_SIZE = 8  # veličina čija najbolja mreža igra u igri
TRAININGS = 6       # nezavisnih treninga po veličini
WORKERS = 6

POP_SIZE = 100
ELITE_SIZE = 10
GENERATIONS = 100
COURSES = 12           # staza po generaciji
TRAIN_MAX_SCORE = 100  # u treningu igra staje ovdje

# odvojene staze za svaki korak, da se mreža nikad ne ocjenjuje na onome po čemu je izabrana
SELECT_COURSES = range(700_000_000, 700_000_060)
TEST_COURSES = range(800_000_000, 800_000_300)
FINAL_COURSES = range(900_000_000, 900_000_300)
SELECT_MAX_SCORE = 300
TEST_MAX_SCORE = 1000

FOLDER = Path(__file__).parent
AI_FILE = FOLDER / "ai_network.npz"
RESULTS_FILE = FOLDER / "reliability.csv"


def evolve(hidden_size, seed):
    """Vraća težine najbolje mreže. Populacija su četiri niza, a prva dimenzija je broj mreže."""
    rng = np.random.default_rng([hidden_size, seed])
    shapes = [(4, hidden_size), (hidden_size,), (hidden_size, 1), (1,)]
    population = [rng.normal(0, INIT_SCALE, (POP_SIZE, *shape)) for shape in shapes]
    children = POP_SIZE - ELITE_SIZE

    for generation in range(GENERATIONS):
        # nove staze u svakoj generaciji i svakom treningu
        first = ((hidden_size * 100 + seed) * GENERATIONS + generation) * COURSES
        _, frames = play(population, range(first, first + COURSES), TRAIN_MAX_SCORE)
        fitness = frames.mean(axis=1)
        elite = np.argsort(-fitness)[:ELITE_SIZE]

        # dva različita roditelja za svako dijete
        parent1 = rng.integers(0, ELITE_SIZE, children)
        parent2 = (parent1 + rng.integers(1, ELITE_SIZE, children)) % ELITE_SIZE
        new_population = []
        for array in population:
            best = array[elite]
            from_first = rng.random((children, *array.shape[1:])) < 0.5
            child = np.where(from_first, best[parent1], best[parent2])
            mutated = rng.random(child.shape) < MUTATION_RATE
            child = child + mutated * rng.normal(0, MUTATION_SIGMA, child.shape)
            new_population.append(np.concatenate([best, child]))
        population = new_population

    # prvih ELITE_SIZE su roditelji zadnje generacije; među njima biramo na zasebnim stazama
    finalists = [array[:ELITE_SIZE] for array in population]
    _, frames = play(finalists, SELECT_COURSES, SELECT_MAX_SCORE)
    winner = int(frames.mean(axis=1).argmax())
    return [array[winner:winner + 1] for array in finalists]


def count_crashes(weights, courses):
    scores, _ = play(weights, courses, TEST_MAX_SCORE)
    return int((scores < TEST_MAX_SCORE).sum()), int(scores.sum())


def run_training(job):
    hidden_size, seed = job
    weights = evolve(hidden_size, seed)
    crashes, obstacles = count_crashes(weights, TEST_COURSES)
    return hidden_size, seed, crashes, obstacles, weights


def main():
    jobs = [(size, seed) for seed in range(TRAININGS) for size in HIDDEN_SIZES]
    results = []
    with Pool(WORKERS) as pool:
        for result in pool.imap_unordered(run_training, jobs):
            results.append(result)
            print(f"{len(results)}/{len(jobs)}: hidden {result[0]}, crashes {result[2]}", flush=True)
    results.sort(key=lambda result: result[:2])

    with open(RESULTS_FILE, "w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["hidden_size", "training", "crashes", "obstacles"])
        writer.writerows(result[:4] for result in results)

    print(f"\nCrashes in {len(TEST_COURSES)} new games of {TEST_MAX_SCORE} obstacles, one number per training")
    for size in HIDDEN_SIZES:
        crashes = sorted(result[2] for result in results if result[0] == size)
        print(f"hidden {size}: {crashes}, no crashes: {crashes.count(0)}/{TRAININGS}")

    # mreža za igru: najmanje sudara, a zatim još jedna provjera na dosad neviđenim stazama
    best = min((result for result in results if result[0] == AI_HIDDEN_SIZE), key=lambda result: result[2])
    weights = best[4]
    crashes, obstacles = count_crashes(weights, FINAL_COURSES)
    network = NeuralNetwork(4, AI_HIDDEN_SIZE, 1)
    (network.weights_input_hidden, network.bias_hidden,
     network.weights_hidden_output, network.bias_output) = [array[0] for array in weights]
    network.save(AI_FILE, obstacles)
    print(f"\nSaved {AI_FILE.name} (hidden {AI_HIDDEN_SIZE}, training {best[1]}): "
          f"{crashes} crashes in {len(FINAL_COURSES)} final games, {obstacles} obstacles passed")


if __name__ == "__main__":
    main()
