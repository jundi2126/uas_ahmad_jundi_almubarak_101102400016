## 1. Pencarian jalur (rata-rata 10 eksekusi)

| Pasangan | Algoritma | Langkah | Biaya | Simpul diperiksa | Waktu (ms) |
|---|---|---|---|---|---|
| Awal -> Kota Emas | ASTAR | 24 | 31 | 98 | 0.189 |
| Awal -> Kota Emas | BFS | 24 | 39 | 248 | 0.208 |
| Desa Elm -> Desa Rawa | ASTAR | 18 | 26 | 120 | 0.216 |
| Desa Elm -> Desa Rawa | BFS | 18 | 28 | 240 | 0.213 |
| Kota Pelabuhan Rin -> Menara Penyihir | ASTAR | 27 | 34 | 121 | 0.218 |
| Kota Pelabuhan Rin -> Menara Penyihir | BFS | 27 | 50 | 315 | 0.280 |
| Benteng Batu -> Desa Nelayan | ASTAR | 23 | 31 | 119 | 0.210 |
| Benteng Batu -> Desa Nelayan | BFS | 23 | 35 | 319 | 0.271 |
| Ibu Kota Aurelia -> Awal | ASTAR | 38 | 45 | 237 | 0.405 |
| Ibu Kota Aurelia -> Awal | BFS | 38 | 57 | 371 | 0.306 |
| Guild Petualang -> Kota Pelabuhan Rin | ASTAR | 20 | 28 | 69 | 0.129 |
| Guild Petualang -> Kota Pelabuhan Rin | BFS | 20 | 34 | 355 | 0.298 |

Kasus BFS berbiaya lebih besar daripada A*: Awal->Kota Emas (BFS 39 vs A* 31); Desa Elm->Desa Rawa (BFS 28 vs A* 26); Kota Pelabuhan Rin->Menara Penyihir (BFS 50 vs A* 34); Benteng Batu->Desa Nelayan (BFS 35 vs A* 31); Ibu Kota Aurelia->Awal (BFS 57 vs A* 45); Guild Petualang->Kota Pelabuhan Rin (BFS 34 vs A* 28)

## 2. Fuzzy (urgensi, bahaya) -> prioritas

| Urgensi | Bahaya | Prioritas | Keterangan |
|---|---|---|---|
| 0 | 0 | 18.4 | batas bawah |
| 0 | 10 | 18.4 | batas |
| 10 | 0 | 81.6 | batas |
| 10 | 10 | 50.0 | batas atas |
| 5 | 5 | 50.0 | titik tengah |
| 8 | 2 | 81.6 | urgen & aman |
| 8 | 9 | 50.0 | urgen tapi mematikan |

Bukti fuzzy mengubah perilaku (urutan singgah, seed sama):
- Kondisi A (default): Desa Elm > Desa Lembah > Kuil Kuno > Kota Emas > Guild Petualang > Menara Penyihir > Desa Rawa > Desa Nelayan > Benteng Batu > Kota Pelabuhan Rin  (biaya 129)
- Kondisi B (Desa Nelayan urgensi 10; Kota Emas urgensi 1, bahaya 9): Desa Elm > Desa Lembah > Desa Nelayan > Desa Rawa > Menara Penyihir > Guild Petualang > Kota Emas > Benteng Batu > Kota Pelabuhan Rin > Kuil Kuno  (biaya 117)
- Urutan berbeda: True

## 3. GA: 4 kombinasi parameter x 5 seed

| Kombinasi | Parameter | Terbaik | Rata-rata | Simpangan baku | Waktu rata-rata (s) |
|---|---|---|---|---|---|
| K1 | pop=30, gen=100, pc=0.8, pm=0.05, elit=1 | 468.9 | 490.8 | 27.46 | 0.01 |
| K2 | pop=60, gen=150, pc=0.9, pm=0.1, elit=2 | 457.6 | 474.5 | 12.40 | 0.04 |
| K3 | pop=100, gen=200, pc=0.9, pm=0.2, elit=2 | 457.6 | 474.9 | 10.92 | 0.10 |
| K4 | pop=150, gen=300, pc=0.95, pm=0.3, elit=4 | 457.6 | 463.4 | 11.62 | 0.24 |

## 4. GA vs brute force (8 tujuan = 40.320 permutasi)

- Brute force: fitness optimum = 335.2, waktu = 0.023 s

| Seed | Fitness GA (K3) | Selisih dari optimum | Waktu (s) |
|---|---|---|---|
| 1 | 335.2 | 0.00 | 0.09 |
| 2 | 340.2 | 5.02 | 0.09 |
| 3 | 336.0 | 0.77 | 0.09 |
| 4 | 335.2 | 0.00 | 0.09 |
| 5 | 335.2 | 0.00 | 0.10 |

GA menemukan optimum global pada 3 dari 5 seed.