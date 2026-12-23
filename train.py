import random
from pathlib import Path
from game import Game
from network import NeuralNetwork

POP_SIZE = 100
ELITE_SIZE = 10
GENERATIONS = 200
WATCH = False             # True otvara prozor u kojem se vidi kako ptice uče
WATCH_EVERY = 10          # gleda se svaka deseta generacija
TARGET_SCORE = 100        # broj cijevi nakon kojeg je trening gotov
HIDDEN_SIZES = [3, 4, 5, 6]  # veličine skrivenog sloja koje se uspoređuju

#svaka veličina ima svoju datoteku, u istoj mapi kao train.py
def best_file(hidden_size):
    return Path(__file__).with_name(f"best_network_h{hidden_size}.npz")

#sve ptice igraju istovremeno na istim cijevima, pa ih se može gledati zajedno
def evaluate_population(networks, seed, spectator=None):
    games = [Game(seed) for _ in networks]
    alive = list(zip(games, networks))
    while alive and alive[0][0].score < TARGET_SCORE:
        for game, network in alive:
            game.step(network.decide(game.get_inputs()))
        alive = [(game, network) for game, network in alive if not game.done]
        if spectator and alive:
            spectator.draw([game for game, _ in alive])

    fitness = [game.frames + game.score * 100 for game in games]
    return fitness, max(game.score for game in games)

#cijeli trening za jednu veličinu skrivenog sloja
#vraća generaciju koja je došla do TARGET_SCORE, ili None ako nijedna nije
#first_course bira staze (svaki broj daje druge cijevi), save=False ne dira spremljene mreže
def evolve(hidden_size, spectator=None, first_course=0, save=True):
    population = [NeuralNetwork(4, hidden_size, 1) for _ in range(POP_SIZE)]

    #nastavi od rezultata iz prijašnjeg treninga, da ga slabija mreža ne prebriše
    path = best_file(hidden_size)
    best_ever = NeuralNetwork.load(path)[1] if path.exists() else 0

    for generation in range(1, GENERATIONS + 1):
        watch = spectator is not None and (generation - 1) % WATCH_EVERY == 0
        if spectator:
            spectator.start_generation(generation)

        fitness, best_score = evaluate_population(population, first_course + generation, spectator if watch else None)
        elite_indices = sorted(range(len(fitness)), key=lambda i: fitness[i], reverse=True)[:ELITE_SIZE]
        elite_networks = [population[i] for i in elite_indices]

        best_network = elite_networks[0]
        best_fitness = fitness[elite_indices[0]]
        print(f"Hidden {hidden_size}, generation {generation}: score = {best_score}, fitness = {best_fitness}")

        #sprema se odmah, pa ostaje i ako se trening prekine; kod istog rezultata novija mreža ima prednost
        if save and best_fitness >= best_ever:
            best_ever = best_fitness
            best_network.save(path, best_fitness)
            print(f"  Saved to {path.name}")

        if best_score >= TARGET_SCORE:
            return generation

        new_population = elite_networks.copy()

        while len(new_population) < POP_SIZE:
            parent1, parent2 = random.sample(elite_networks, 2)
            child = parent1.crossover(parent2)
            child.mutate()
            new_population.append(child)

        population = new_population

    return None

#ovo se izvodi samo kad se pokrene train.py, a ne kad netko napiše "from train import evolve"
if __name__ == "__main__":
    spectator = None
    if WATCH:
        from spectate import Spectator  # tek ovdje, jer sam trening ne treba pygame
        spectator = Spectator()

    results = {}
    for hidden_size in HIDDEN_SIZES:
        results[hidden_size] = evolve(hidden_size, spectator)

    print("\nHidden size | generations to reach the target")
    for hidden_size, generation in results.items():
        print(f"{hidden_size:11} | {generation or 'not reached'}")
