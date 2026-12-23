"""Usporedba veličina skrivenog sloja iz results.csv: dvostrani test za svaki par, razina 0.05."""
import csv
from itertools import combinations
from pathlib import Path

import numpy as np

ALPHA = 0.05
SHUFFLES = 20000
RESULTS_FILE = Path(__file__).with_name("results.csv")


def load_results():
    """Vraća {veličina: niz generacija} i {veličina: broj neuspjelih treninga}."""
    samples, failed = {}, {}
    with open(RESULTS_FILE, newline="") as file:
        for row in csv.DictReader(file):
            size = int(row["hidden_size"])
            samples.setdefault(size, []).append(int(row["generations"]))
            failed[size] = failed.get(size, 0) + (row["reached"] == "0")
    return {size: np.array(samples[size]) for size in sorted(samples)}, failed


def standard_error(a, b):
    """Nesigurnost razlike prosjeka. Welch: grupe smiju imati različito rasipanje."""
    return np.sqrt(a.var(axis=-1, ddof=1) / a.shape[-1] + b.var(axis=-1, ddof=1) / b.shape[-1])


def welch_t(a, b):
    return (a.mean(axis=-1) - b.mean(axis=-1)) / standard_error(a, b)


def p_value(a, b, rng):
    """Dvostrani permutacijski t-test.

    Ako veličina sloja nije važna, svejedno je koji broj pripada kojoj grupi. Zato brojeve
    mnogo puta izmiješamo i gledamo koliko često slučajna podjela da barem jednako velik t.
    """
    observed = abs(welch_t(a, b))
    everything = np.tile(np.concatenate([a, b]), (SHUFFLES, 1))
    shuffled = rng.permuted(everything, axis=1)  # svaki redak je jedno miješanje
    random_t = np.abs(welch_t(shuffled[:, :len(a)], shuffled[:, len(a):]))
    # +1 broji i stvarnu podjelu, pa p nikad nije točno 0
    return (np.sum(random_t >= observed - 1e-12) + 1) / (SHUFFLES + 1)


def holm(p_values):
    """Ispravak za više testova: najmanji p množi s brojem testova, sljedeći s jedan manje..."""
    adjusted = [0.0] * len(p_values)
    largest = 0.0
    for rank, i in enumerate(np.argsort(p_values)):
        largest = max(largest, min(1.0, p_values[i] * (len(p_values) - rank)))
        adjusted[i] = largest
    return adjusted


def main():
    samples, failed = load_results()
    rng = np.random.default_rng(0)  # isti seed = isti ispis svaki put

    print("size |   n |  mean | median |   sd | not reached")
    for size, a in samples.items():
        print(f"{size:4} | {len(a):3} | {a.mean():5.1f} | {np.median(a):6.1f} | {a.std(ddof=1):4.1f} | {failed[size]}")

    pairs = list(combinations(samples, 2))
    p_values = [p_value(samples[x], samples[y], rng) for x, y in pairs]

    print("\n pair | difference | 95% interval    |     t |     p | p (Holm) | significant")
    for (x, y), p, p_holm in zip(pairs, p_values, holm(p_values)):
        a, b = samples[x], samples[y]
        difference, margin = a.mean() - b.mean(), 1.96 * standard_error(a, b)
        print(f"{x} - {y} | {difference:+10.1f} | {difference - margin:+6.1f} to {difference + margin:+5.1f} | "
              f"{welch_t(a, b):+5.2f} | {p:.3f} | {p_holm:8.3f} | {'yes' if p_holm < ALPHA else 'no'}")


if __name__ == "__main__":
    main()
