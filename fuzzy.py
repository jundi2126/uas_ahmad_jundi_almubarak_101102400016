"""Logika fuzzy Mamdani (ditulis sendiri): urgensi misi + bahaya wilayah -> prioritas singgah."""

# himpunan trapesium (a, b, c, d)
IN_SETS = {"rendah": (0, 0, 2, 5), "sedang": (2, 5, 5, 8), "tinggi": (5, 8, 10, 10)}
DANGER_SETS = {"aman": (0, 0, 2, 5), "waspada": (2, 5, 5, 8), "mematikan": (5, 8, 10, 10)}
OUT_SETS = {"rendah": (0, 0, 20, 50), "sedang": (20, 50, 50, 80), "tinggi": (50, 80, 100, 100)}

# 9 aturan: (urgensi, bahaya) -> prioritas
RULES = {
    ("rendah", "aman"): "rendah",  ("rendah", "waspada"): "rendah",  ("rendah", "mematikan"): "rendah",
    ("sedang", "aman"): "sedang",  ("sedang", "waspada"): "sedang",  ("sedang", "mematikan"): "rendah",
    ("tinggi", "aman"): "tinggi",  ("tinggi", "waspada"): "tinggi",  ("tinggi", "mematikan"): "sedang",
}


def trap(x, a, b, c, d):
    if x < a or x > d:
        return 0.0
    if b <= x <= c:
        return 1.0
    if x < b:
        return (x - a) / (b - a)
    return (d - x) / (d - c)


def prioritas(urgensi, bahaya, step=0.5):
    """Skor prioritas 0-100 (defuzzifikasi centroid)."""
    u = min(max(urgensi, 0), 10)
    b = min(max(bahaya, 0), 10)
    mu_u = {k: trap(u, *v) for k, v in IN_SETS.items()}
    mu_b = {k: trap(b, *v) for k, v in DANGER_SETS.items()}
    strength = {k: 0.0 for k in OUT_SETS}
    for (su, sb), out in RULES.items():
        strength[out] = max(strength[out], min(mu_u[su], mu_b[sb]))   # min-max
    num = den = 0.0
    y = 0.0
    while y <= 100:
        mu = max(min(strength[k], trap(y, *OUT_SETS[k])) for k in OUT_SETS)
        num += y * mu
        den += mu
        y += step
    return num / den if den else 50.0
