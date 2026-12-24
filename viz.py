"""Visualisasi peta + rute dengan Matplotlib."""
import matplotlib
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch

COLORS = {"#": "#4a4a4a", ".": "#e8d9a8", ",": "#b9d98b", "f": "#3f7d4b", "m": "#c0392b"}
LABEL = {"#": "Rintangan", ".": "Jalan batu (1)", ",": "Padang (2)", "f": "Hutan/rawa (4)", "m": "Monster (6)"}


def draw_map(world, problem, sol, out="results/rute.png", show=True):
    if not show:
        matplotlib.use("Agg")
    keys = list(COLORS)
    idx = {k: i for i, k in enumerate(keys)}
    grid = [[idx["#"] if (ch not in world.cost_map or (r, c) in world.blocked) else idx[ch]
             for c, ch in enumerate(row)] for r, row in enumerate(world.rows)]
    fig, ax = plt.subplots(figsize=(9, 9))
    ax.imshow(grid, cmap=ListedColormap([COLORS[k] for k in keys]), vmin=0, vmax=len(keys) - 1)
    route = sol["route"]
    cmap = plt.cm.cool
    for k in range(len(route) - 1):
        seg = problem.segs[(route[k], route[k + 1])]
        ys, xs = zip(*seg.path)
        ax.plot(xs, ys, color=cmap(k / max(1, len(route) - 2)), lw=2.5, alpha=0.9)
    for order, i in enumerate(route):
        name, (r, c) = problem.nodes[i]
        if order == 0:
            ax.plot(c, r, "*", ms=20, color="gold", mec="black", zorder=5)
            ax.text(c + 0.4, r - 0.5, "Awal", fontsize=8, weight="bold")
        else:
            ax.plot(c, r, "o", ms=13, color="white", mec="black", zorder=5)
            ax.text(c, r, str(order), ha="center", va="center", fontsize=8, weight="bold", zorder=6)
            ax.text(c + 0.5, r - 0.6, name, fontsize=7, zorder=6,
                    bbox=dict(fc="white", ec="none", alpha=0.7, pad=0.5))
    for s in world.settlements:                      # pemukiman nonaktif
        if not s.get("aktif") and s["nama"] != world.end_name:
            ax.plot(s["pos"][1], s["pos"][0], "x", color="black", ms=8)
    ax.set_xticks(range(world.w)); ax.set_yticks(range(world.h))
    ax.tick_params(labelsize=6); ax.grid(color="black", alpha=0.08)
    ax.legend(handles=[Patch(color=COLORS[k], label=LABEL[k]) for k in keys],
              loc="upper center", bbox_to_anchor=(0.5, -0.04), ncol=5, fontsize=7)
    ax.set_title(f"{world.cfg.get('judul','Rute')}\nAlgoritma: {problem.algo.upper()} | "
                 f"biaya perjalanan: {sol['cost']} | fitness: {sol['fitness']:.1f}", fontsize=10)
    fig.tight_layout()
    fig.savefig(out, dpi=130)
    if show:
        plt.show()
    plt.close(fig)
