"""Mjerenje: koliko generacija treba svakoj veličini skrivenog sloja do TARGET_SCORE cijevi.

Svaki trening je jedan redak u results.csv. Ako se prekine, ponovno pokretanje nastavlja gdje je stalo.
Rezultate zatim uspoređuje analyze.py.
"""
import os
os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"  # inače svaki proces ispiše pozdrav

import contextlib
import csv
import io
import random
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from train import GENERATIONS, HIDDEN_SIZES, evolve

RUNS = 60    # broj treninga po veličini, određen prije mjerenja
WORKERS = 6  # koliko treninga ide istovremeno
RESULTS_FILE = Path(__file__).with_name("results.csv")


def run_once(job):
    hidden_size, run = job
    # svaki trening ima vlastiti seed: ponovljiv je, a neovisan o ostalima
    seed = hidden_size * 1000 + run
    random.seed(seed)
    np.random.seed(seed)
    with contextlib.redirect_stdout(io.StringIO()):  # bez ispisa svake generacije
        # razmak od 1000 je veći od GENERATIONS, pa dva treninga nikad nemaju istu stazu
        _, generation = evolve(hidden_size, first_course=seed * 1000, save=False)
    return hidden_size, run, generation


def finished_jobs():
    if not RESULTS_FILE.exists():
        return set()
    with open(RESULTS_FILE, newline="") as file:
        return {(int(row["hidden_size"]), int(row["run"])) for row in csv.DictReader(file)}


def main():
    done = finished_jobs()
    # redom po rundama, a ne po veličinama: ako se prekine, sve veličine imaju podjednako mjerenja
    jobs = [(size, run) for run in range(RUNS) for size in HIDDEN_SIZES if (size, run) not in done]
    print(f"{len(done)} done, {len(jobs)} to go")

    new_file = not RESULTS_FILE.exists()
    with open(RESULTS_FILE, "a", newline="") as file, Pool(WORKERS) as pool:
        writer = csv.writer(file)
        if new_file:
            writer.writerow(["hidden_size", "run", "generations", "reached"])
        for count, (size, run, generation) in enumerate(pool.imap_unordered(run_once, jobs), start=1):
            # trening koji nije uspio bilježi se kao GENERATIONS, s oznakom reached = 0
            writer.writerow([size, run, generation or GENERATIONS, int(generation is not None)])
            file.flush()  # odmah na disk, da prekid ne izgubi rezultate
            if count % 20 == 0 or count == len(jobs):
                print(f"{count}/{len(jobs)}", flush=True)


if __name__ == "__main__":
    main()
