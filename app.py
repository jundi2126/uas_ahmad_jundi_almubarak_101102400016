"""Antarmuka web (Flask). Semua logika (fuzzy, A*/BFS, GA) tetap dari modul Python yang sama.

Jalankan:  python app.py   lalu buka http://127.0.0.1:5000
"""
import copy
import json

from flask import Flask, jsonify, request, send_from_directory

from agent import build_problem, solve
from search import ALGOS
from world import World

app = Flask(__name__, static_folder="web", static_url_path="/static")
with open("config.json", encoding="utf-8") as f:
    BASE = json.load(f)


@app.get("/")
def index():
    return send_from_directory("web", "index.html")


@app.get("/api/config")
def get_config():
    return jsonify(BASE)


@app.post("/api/plan")
def plan():
    body = request.get_json(force=True)
    try:
        algo = body.get("algo", "astar")
        if algo not in ALGOS:
            raise ValueError("Algoritma tidak dikenal")
        cfg = copy.deepcopy(BASE)
        edits = {p["nama"]: p for p in body.get("pemukiman", [])}
        for s in cfg["pemukiman"]:
            e = edits.get(s["nama"])
            if e:
                s["aktif"] = bool(e.get("aktif", s["aktif"]))
                s["urgensi"] = min(max(float(e.get("urgensi", s["urgensi"])), 0), 10)
                s["bahaya"] = min(max(float(e.get("bahaya", s["bahaya"])), 0), 10)
        cfg["titik_akhir"] = body.get("akhir") or None
        cfg["rintangan_tambahan"] = [[int(r), int(c)] for r, c in body.get("blokir", [])]
        world = World(cfg)
        names = {s["nama"] for s in world.settlements}
        if world.end_name and world.end_name not in names:
            raise ValueError("Titik akhir tidak dikenal")
        if world.start in world.blocked:
            raise ValueError("Titik awal tidak boleh diblokir")
        if not any(s["aktif"] and s["nama"] != world.end_name for s in world.settlements):
            raise ValueError("Aktifkan minimal 1 pemukiman")
        problem = build_problem(world, algo)
        sol = solve(problem, world.params.get("bobot_prioritas", 1.0), int(body.get("seed", 42)),
                    **world.params["ga"])
    except (ValueError, KeyError, TypeError) as e:
        return jsonify({"error": str(e)}), 400

    route = sol["route"]
    segments = []
    for k in range(len(route) - 1):
        seg = problem.segs[(route[k], route[k + 1])]
        segments.append({"dari": problem.nodes[route[k]][0], "ke": problem.nodes[route[k + 1]][0],
                         "path": [list(p) for p in seg.path], "steps": seg.steps, "cost": seg.cost,
                         "expanded": seg.expanded, "time_ms": round(seg.time_ms, 3)})
    return jsonify({
        "algo": algo,
        "urutan": [problem.nodes[i][0] for i in route],
        "posisi": [list(problem.nodes[i][1]) for i in route],
        "segments": segments,
        "prioritas": [{"nama": s["nama"], "urgensi": s["urgensi"], "bahaya": s["bahaya"], "skor": round(p, 1)}
                      for s, p in zip(problem.stops, problem.prio)],
        "cost": sol["cost"], "fitness": round(sol["fitness"], 1),
        "total_steps": sum(s["steps"] for s in segments),
        "total_expanded": sum(s["expanded"] for s in segments),
        "total_time_ms": round(sum(s["time_ms"] for s in segments), 3),
        "history": [round(h, 1) for h in sol["history"]],
    })


if __name__ == "__main__":
    app.run(debug=False)
