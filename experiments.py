"""Eksperimen sesuai Bagian V: pencarian, fuzzy, GA, GA vs brute force. Hasil ke folder results/."""
import copy
import statistics as st
import time

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from world import load_world
from search import ALGOS
from fuzzy import prioritas, trap, IN_SETS, DANGER_SETS, OUT_SETS
from agent import build_problem, solve
from ga import brute_force

world = load_world()
LAM = world.params["bobot_prioritas"]
out = []


def log(s=""):
    print(s)
    out.append(s)


pos = {"Awal": world.start}
pos.update({s["nama"]: tuple(s["pos"]) for s in world.settlements})

# ---------------------------------------------------------------- 1. Pencarian
log("## 1. Pencarian jalur (rata-rata 10 eksekusi)\n")
pairs = [("Awal", "Kota Emas"), ("Desa Elm", "Desa Rawa"), ("Kota Pelabuhan Rin", "Menara Penyihir"),
         ("Benteng Batu", "Desa Nelayan"), ("Ibu Kota Aurelia", "Awal"), ("Guild Petualang", "Kota Pelabuhan Rin")]
log("| Pasangan | Algoritma | Langkah | Biaya | Simpul diperiksa | Waktu (ms) |")
log("|---|---|---|---|---|---|")
worse = []
for a, b in pairs:
    row = {}
    for name, fn in ALGOS.items():
        times, res = [], None
        for _ in range(10):
            res = fn(world, pos[a], pos[b])
            times.append(res.time_ms)
        row[name] = res
        log(f"| {a} -> {b} | {name.upper()} | {res.steps} | {res.cost} | {res.expanded} | {st.mean(times):.3f} |")
    if row["bfs"].cost > row["astar"].cost:
        worse.append((a, b, row["bfs"].cost, row["astar"].cost))
log("\nKasus BFS berbiaya lebih besar daripada A*: " +
    "; ".join(f"{a}->{b} (BFS {x} vs A* {y})" for a, b, x, y in worse) + "\n")

# ---------------------------------------------------------------- 2. Fuzzy
log("## 2. Fuzzy (urgensi, bahaya) -> prioritas\n")
log("| Urgensi | Bahaya | Prioritas | Keterangan |")
log("|---|---|---|---|")
for u, b, note in [(0, 0, "batas bawah"), (0, 10, "batas"), (10, 0, "batas"), (10, 10, "batas atas"),
                   (5, 5, "titik tengah"), (8, 2, "urgen & aman"), (8, 9, "urgen tapi mematikan")]:
    log(f"| {u} | {b} | {prioritas(u, b):.1f} | {note} |")

fig, axs = plt.subplots(1, 3, figsize=(13, 3.2))
for ax, (title, sets, hi) in zip(axs, [("Urgensi misi", IN_SETS, 10), ("Bahaya wilayah", DANGER_SETS, 10),
                                       ("Prioritas singgah", OUT_SETS, 100)]):
    xs = [i * hi / 200 for i in range(201)]
    for k, v in sets.items():
        ax.plot(xs, [trap(x, *v) for x in xs], label=k)
    ax.set_title(title); ax.legend(fontsize=7); ax.set_ylim(-0.05, 1.05)
fig.tight_layout(); fig.savefig("results/fuzzy_membership.png", dpi=130); plt.close(fig)

log("\nBukti fuzzy mengubah perilaku (urutan singgah, seed sama):")
prob = build_problem(world, "astar")
base = solve(prob, LAM, 7, **world.params["ga"])
w2 = copy.deepcopy(world)
for s in w2.settlements:
    if s["nama"] == "Desa Nelayan":
        s["urgensi"], s["bahaya"] = 10, 1       # kondisi B: Desa Nelayan jadi sangat mendesak
    if s["nama"] == "Kota Emas":
        s["urgensi"], s["bahaya"] = 1, 9
prob2 = build_problem(w2, "astar")
alt = solve(prob2, LAM, 7, **w2.params["ga"])
names = lambda p, s: " > ".join(p.nodes[i][0] for i in s["route"][1:])
log(f"- Kondisi A (default): {names(prob, base)}  (biaya {base['cost']})")
log(f"- Kondisi B (Desa Nelayan urgensi 10; Kota Emas urgensi 1, bahaya 9): {names(prob2, alt)}  (biaya {alt['cost']})")
log(f"- Urutan berbeda: {base['route'] != alt['route']}\n")

# ---------------------------------------------------------------- 3. GA
log("## 3. GA: 4 kombinasi parameter x 5 seed\n")
combos = {
    "K1": dict(pop_size=30, generations=100, pc=0.8, pm=0.05, elitism=1, tournament_k=3),
    "K2": dict(pop_size=60, generations=150, pc=0.9, pm=0.10, elitism=2, tournament_k=3),
    "K3": dict(pop_size=100, generations=200, pc=0.9, pm=0.20, elitism=2, tournament_k=3),
    "K4": dict(pop_size=150, generations=300, pc=0.95, pm=0.30, elitism=4, tournament_k=3),
}
log("| Kombinasi | Parameter | Terbaik | Rata-rata | Simpangan baku | Waktu rata-rata (s) |")
log("|---|---|---|---|---|---|")
plt.figure(figsize=(7, 4))
for name, prm in combos.items():
    fs, hs, ts = [], [], []
    for seed in range(1, 6):
        t0 = time.perf_counter()
        s = solve(prob, LAM, seed, **prm)
        ts.append(time.perf_counter() - t0)
        fs.append(s["fitness"]); hs.append(s["history"])
    mean_curve = [st.mean(h[g] for h in hs) for g in range(len(hs[0]))]
    plt.plot(mean_curve, label=name)
    desc = f"pop={prm['pop_size']}, gen={prm['generations']}, pc={prm['pc']}, pm={prm['pm']}, elit={prm['elitism']}"
    log(f"| {name} | {desc} | {min(fs):.1f} | {st.mean(fs):.1f} | {st.pstdev(fs):.2f} | {st.mean(ts):.2f} |")
plt.xlabel("Generasi"); plt.ylabel("Fitness terbaik (rata-rata 5 seed)"); plt.title("Kurva konvergensi GA")
plt.legend(); plt.tight_layout(); plt.savefig("results/ga_konvergensi.png", dpi=130); plt.close()

# ---------------------------------------------------------------- 4. GA vs brute force (8 tujuan)
log("\n## 4. GA vs brute force (8 tujuan = 40.320 permutasi)\n")
w8 = copy.deepcopy(world)
active = [s for s in w8.settlements if s["aktif"]]
for s in active[8:]:
    s["aktif"] = False
p8 = build_problem(w8, "astar")
fit8 = solve(p8, LAM, 0, **combos["K1"])["fit"]
t0 = time.perf_counter()
bperm, bf = brute_force(fit8, 8)
tb = time.perf_counter() - t0
log(f"- Brute force: fitness optimum = {bf:.1f}, waktu = {tb:.3f} s\n")
log("| Seed | Fitness GA (K3) | Selisih dari optimum | Waktu (s) |")
log("|---|---|---|---|")
hit = 0
for seed in range(1, 6):
    t0 = time.perf_counter()
    s = solve(p8, LAM, seed, **combos["K3"])
    dt = time.perf_counter() - t0
    hit += abs(s["fitness"] - bf) < 1e-9
    log(f"| {seed} | {s['fitness']:.1f} | {s['fitness'] - bf:.2f} | {dt:.2f} |")
log(f"\nGA menemukan optimum global pada {hit} dari 5 seed.")

open("results/hasil_eksperimen.md", "w", encoding="utf-8").write("\n".join(out))
