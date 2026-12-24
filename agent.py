"""Menghubungkan modul: Fuzzy -> Pencarian (matriks biaya) -> GA -> rute detail."""
from search import ALGOS
from fuzzy import prioritas
from ga import make_fitness, run_ga


class Problem:
    pass


def build_problem(world, algo="astar"):
    stops = [s for s in world.settlements if s.get("aktif") and s["nama"] != world.end_name]
    end = next((s for s in world.settlements if s["nama"] == world.end_name), None)
    nodes = [("Titik Awal", world.start)] + [(s["nama"], tuple(s["pos"])) for s in stops]
    if end:
        nodes.append((end["nama"], tuple(end["pos"])))
    m = len(nodes)
    D = [[0] * m for _ in range(m)]
    segs = {}
    for i in range(m):
        for j in range(m):
            if i != j:
                res = ALGOS[algo](world, nodes[i][1], nodes[j][1])
                if not res.found:
                    raise ValueError(f"{nodes[j][0]} tidak terjangkau dari {nodes[i][0]} (terhalang rintangan)")
                D[i][j] = res.cost
                segs[(i, j)] = res
    p = Problem()
    p.world, p.algo, p.stops, p.end = world, algo, stops, end
    p.nodes, p.D, p.segs = nodes, D, segs
    p.prio = [prioritas(s["urgensi"], s["bahaya"]) for s in stops]   # keluaran fuzzy
    p.has_end = end is not None
    return p


def solve(problem, lam=1.0, seed=0, **ga_params):
    n = len(problem.stops)
    fit = make_fitness(problem.D, problem.prio, problem.has_end, lam)
    perm, f, hist = run_ga(fit, n, seed=seed, **ga_params)
    route = [0] + [g + 1 for g in perm] + ([n + 1] if problem.has_end else [])
    return {"perm": perm, "route": route, "fitness": f, "cost": fit(perm)[1],
            "history": hist, "fit": fit}
