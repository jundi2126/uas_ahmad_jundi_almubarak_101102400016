"""Model lingkungan: grid berbobot dengan rintangan, dimuat dari config.json."""
import json


class World:
    def __init__(self, cfg):
        self.cfg = cfg
        self.rows = cfg["peta"]
        self.h, self.w = len(self.rows), len(self.rows[0])
        assert all(len(r) == self.w for r in self.rows), "Semua baris peta harus sama panjang"
        self.cost_map = cfg["biaya_medan"]          # karakter tidak ada di sini = rintangan
        self.blocked = {tuple(p) for p in cfg.get("rintangan_tambahan", [])}
        self.min_cost = min(self.cost_map.values())
        self.start = tuple(cfg["titik_awal"])
        self.settlements = cfg["pemukiman"]
        self.end_name = cfg.get("titik_akhir")
        self.params = cfg.get("parameter", {})

    def passable(self, p):
        r, c = p
        return (0 <= r < self.h and 0 <= c < self.w
                and self.rows[r][c] in self.cost_map and p not in self.blocked)

    def cost(self, p):
        """Biaya masuk ke sel p."""
        return self.cost_map[self.rows[p[0]][p[1]]]

    def neighbors(self, p):
        r, c = p
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):   # 4 arah
            q = (r + dr, c + dc)
            if self.passable(q):
                yield q


def load_world(path="config.json"):
    with open(path, encoding="utf-8") as f:
        return World(json.load(f))
