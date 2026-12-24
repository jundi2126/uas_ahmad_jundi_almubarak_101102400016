"""Genetic Algorithm (ditulis sendiri) untuk urutan singgah. Kromosom = permutasi."""
import random
from itertools import permutations


def make_fitness(D, prio, has_end, lam):
    """Fitness (diminimalkan) = total biaya + lam * sum(prioritas_i/100 * waktu_tiba_i).
    Index D: 0 = titik awal, 1..n = pemukiman, n+1 = titik akhir (bila ada)."""
    n = len(prio)

    def fit(perm):
        t, prev, pen = 0, 0, 0.0
        for g in perm:
            t += D[prev][g + 1]
            pen += prio[g] / 100.0 * t          # prioritas tinggi tiba terlambat -> penalti besar
            prev = g + 1
        if has_end:
            t += D[prev][n + 1]
        return t + lam * pen, t
    return fit


def order_crossover(p1, p2, rng):
    """Order Crossover (OX): selalu menghasilkan permutasi valid."""
    n = len(p1)
    a, b = sorted(rng.sample(range(n), 2))
    child = [None] * n
    child[a:b + 1] = p1[a:b + 1]
    seg = set(p1[a:b + 1])
    fill = [g for g in p2[b + 1:] + p2[:b + 1] if g not in seg]
    for i, g in zip([(b + 1 + k) % n for k in range(n - (b - a + 1))], fill):
        child[i] = g
    return child


def swap_mutation(ind, rng):
    i, j = rng.sample(range(len(ind)), 2)
    ind[i], ind[j] = ind[j], ind[i]


def tournament(scored, k, rng):
    return min(rng.sample(scored, k), key=lambda x: x[0])[1]


def run_ga(fit, n, pop_size=100, generations=200, pc=0.9, pm=0.2, elitism=2,
           tournament_k=3, seed=0):
    rng = random.Random(seed)
    if n <= 1:
        perm = list(range(n))
        return perm, fit(perm)[0], [fit(perm)[0]]
    pop = [rng.sample(range(n), n) for _ in range(pop_size)]
    history, best = [], None
    for _ in range(generations + 1):
        scored = sorted(((fit(p)[0], p) for p in pop), key=lambda x: x[0])
        history.append(scored[0][0])
        if best is None or scored[0][0] < best[0]:
            best = (scored[0][0], scored[0][1][:])
        new = [p[:] for _, p in scored[:elitism]]                    # elitism
        while len(new) < pop_size:
            a, b = tournament(scored, tournament_k, rng), tournament(scored, tournament_k, rng)
            if rng.random() < pc:
                c1, c2 = order_crossover(a, b, rng), order_crossover(b, a, rng)
            else:
                c1, c2 = a[:], b[:]
            for c in (c1, c2):
                if rng.random() < pm:
                    swap_mutation(c, rng)
            new.extend([c1, c2])
        pop = new[:pop_size]
    return best[1], best[0], history


def brute_force(fit, n):
    best = min(permutations(range(n)), key=lambda p: fit(p)[0])
    return list(best), fit(best)[0]
