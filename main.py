"""Program utama: Gerobak Kuda Isekai (BFS/A* + Fuzzy + GA).

Contoh:
  python main.py
  python main.py --algo bfs
  python main.py --akhir "Ibu Kota Aurelia" --toggle "Ibu Kota Aurelia"
  python main.py --set "Desa Nelayan:urgensi=10,bahaya=1"
  python main.py --blokir 10,12 --blokir 10,13
  python main.py --interaktif
"""
import argparse
import sys

from world import load_world
from agent import build_problem, solve
from viz import draw_map


def find(world, name):
    for s in world.settlements:
        if s["nama"].lower() == name.lower():
            return s
    sys.exit(f"Pemukiman '{name}' tidak ada. Pilihan: " + ", ".join(s["nama"] for s in world.settlements))


def apply_overrides(world, args):
    for name in args.toggle or []:
        s = find(world, name)
        s["aktif"] = not s["aktif"]
    for spec in args.set or []:
        name, vals = spec.split(":")
        s = find(world, name)
        for kv in vals.split(","):
            k, v = kv.split("=")
            if k not in ("urgensi", "bahaya"):
                sys.exit("Yang bisa diubah: urgensi, bahaya (0-10)")
            s[k] = float(v)
    for b in args.blokir or []:
        r, c = map(int, b.split(","))
        world.blocked.add((r, c))
    if args.akhir is not None:
        world.end_name = None if args.akhir.lower() in ("", "none", "bebas") else find(world, args.akhir)["nama"]


def interactive(world, args):
    print("\n=== Mode interaktif ===")
    algo = input(f"Algoritma pencarian [astar/bfs] (sekarang {args.algo}): ").strip().lower()
    if algo in ("astar", "bfs"):
        args.algo = algo
    print("\nNo | Pemukiman            | Aktif | Urgensi | Bahaya")
    for i, s in enumerate(world.settlements, 1):
        print(f"{i:2d} | {s['nama']:<20} | {'ya' if s['aktif'] else '-':^5} | {s['urgensi']:^7} | {s['bahaya']:^6}")
    print("\nPerintah: 'a NO' (aktif/nonaktif), 'u NO NILAI' (urgensi), 'b NO NILAI' (bahaya), kosong = jalankan")
    while True:
        cmd = input("> ").split()
        if not cmd:
            break
        try:
            s = world.settlements[int(cmd[1]) - 1]
            if cmd[0] == "a":
                s["aktif"] = not s["aktif"]
            elif cmd[0] == "u":
                s["urgensi"] = float(cmd[2])
            elif cmd[0] == "b":
                s["bahaya"] = float(cmd[2])
            print(f"  {s['nama']}: aktif={s['aktif']} urgensi={s['urgensi']} bahaya={s['bahaya']}")
        except (ValueError, IndexError):
            print("  perintah tidak valid")


def report(problem, sol):
    print(f"\nAlgoritma pencarian: {problem.algo.upper()}   |   titik akhir: {problem.end['nama'] if problem.end else 'bebas'}")
    print("\nSkor prioritas fuzzy:")
    for s, p in sorted(zip(problem.stops, problem.prio), key=lambda x: -x[1]):
        print(f"  {s['nama']:<20} urgensi={s['urgensi']:<4} bahaya={s['bahaya']:<4} -> prioritas {p:5.1f}")
    print("\nRute terbaik (GA):")
    route = sol["route"]
    tot = {"steps": 0, "cost": 0, "exp": 0, "ms": 0.0}
    for k in range(len(route) - 1):
        seg = problem.segs[(route[k], route[k + 1])]
        print(f"  {k+1:2d}. {problem.nodes[route[k]][0]:<20} -> {problem.nodes[route[k+1]][0]:<20} "
              f"langkah={seg.steps:3d} biaya={seg.cost:3d} diperiksa={seg.expanded:4d} waktu={seg.time_ms:.3f} ms")
        tot["steps"] += seg.steps; tot["cost"] += seg.cost; tot["exp"] += seg.expanded; tot["ms"] += seg.time_ms
    print(f"  TOTAL: langkah={tot['steps']} biaya={tot['cost']} diperiksa={tot['exp']} waktu pencarian={tot['ms']:.2f} ms")
    print(f"  Fitness GA (biaya + penalti prioritas) = {sol['fitness']:.1f}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default="config.json")
    ap.add_argument("--algo", choices=["astar", "bfs"], default="astar")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--akhir", help="nama pemukiman sebagai titik akhir tetap, atau 'bebas'")
    ap.add_argument("--toggle", action="append", help="aktif/nonaktifkan pemukiman (boleh berulang)")
    ap.add_argument("--set", action="append", help='ubah masukan fuzzy, mis. "Kota Emas:urgensi=9,bahaya=2"')
    ap.add_argument("--blokir", action="append", help="blokir sel 'baris,kolom' (mis. jembatan runtuh)")
    ap.add_argument("--interaktif", action="store_true")
    ap.add_argument("--no-show", action="store_true", help="simpan gambar saja, tanpa membuka jendela")
    ap.add_argument("--out", default="results/rute.png")
    args = ap.parse_args()

    world = load_world(args.config)
    apply_overrides(world, args)
    if args.interaktif:
        interactive(world, args)
    try:
        problem = build_problem(world, args.algo)
    except ValueError as e:
        sys.exit(f"Gagal: {e}")
    if len(problem.stops) < 1:
        sys.exit("Aktifkan minimal 1 pemukiman")
    sol = solve(problem, world.params.get("bobot_prioritas", 1.0), args.seed, **world.params["ga"])
    report(problem, sol)
    draw_map(world, problem, sol, args.out, show=not args.no_show)
    print(f"\nGambar disimpan di {args.out}")


if __name__ == "__main__":
    main()
