# Gerobak Kuda Isekai: Agen Pedagang Menuju Negeri Aurelia

Tugas Besar Praktikum Kecerdasan Buatan (karya bebas).
Kamu adalah NPC pedagang di dunia isekai yang berkeliling dengan gerobak kuda dan singgah di
beberapa kota/desa. Program memutuskan **desa mana didahulukan** dan **lewat jalan mana**.

## Modul yang dipakai (4 dari 6)
| Modul | Peran | File |
|---|---|---|
| BFS | pembanding pencarian (langkah minimum, abaikan biaya) | `search.py` |
| A* | pencarian jalur biaya minimum, heuristik Manhattan x biaya terkecil (admissible) | `search.py` |
| Logika Fuzzy | urgensi misi + bahaya wilayah -> skor prioritas singgah (9 aturan, Mamdani, centroid) | `fuzzy.py` |
| Genetic Algorithm | urutan singgah terbaik (permutasi, OX, swap, tournament, elitism) | `ga.py` |

Semua algoritma ditulis sendiri (tanpa NetworkX dan tanpa scikit-fuzzy).

## Alur
config.json -> Fuzzy (skor tiap pemukiman) -> A*/BFS (matriks biaya antar titik) -> GA (urutan) -> jalur detail -> visualisasi

Fitness GA (diminimalkan) = total biaya perjalanan + `bobot_prioritas` x jumlah(prioritas_i/100 x biaya kumulatif saat tiba di i).
Jadi pemukiman berprioritas tinggi yang dikunjungi terlambat dihukum, dan perubahan masukan fuzzy mengubah urutan rute.

## Menjalankan versi web (disarankan untuk demo)
```
pip install -r requirements.txt
python app.py          # lalu buka http://127.0.0.1:5000
```
Di halaman web: pilih A*/BFS, ubah titik akhir, geser slider urgensi dan bahaya, aktifkan/nonaktifkan
pemukiman, dan klik peta untuk memasang rintangan. Rute dihitung ulang otomatis dan gerobak berjalan di peta.
Semua logika tetap berasal dari modul Python yang sama (`search.py`, `fuzzy.py`, `ga.py`, `agent.py`);
`app.py` dan `web/index.html` hanya lapisan tampilan.

## Menjalankan versi terminal + Matplotlib
```
pip install -r requirements.txt
python main.py                      # A*, jendela peta terbuka
python main.py --algo bfs           # ganti algoritma pencarian
python main.py --set "Desa Nelayan:urgensi=10,bahaya=1"   # ubah masukan fuzzy
python main.py --toggle "Desa Gunung" --toggle "Desa Elm" # aktif/nonaktifkan tujuan
python main.py --akhir "Ibu Kota Aurelia" --toggle "Ibu Kota Aurelia"   # titik akhir tetap
python main.py --blokir 10,12 --blokir 10,13              # jembatan runtuh / rintangan baru
python main.py --interaktif         # menu interaktif
python main.py --no-show            # simpan gambar saja (results/rute.png)
python experiments.py               # semua eksperimen -> results/
```

## Mengubah peta tanpa membongkar kode (`config.json`)
- `peta`: 20x20 karakter. `.`=1, `,`=2, `f`=4, `m`=6, `#`=rintangan (biaya di `biaya_medan`).
- `pemukiman`: nama, posisi `[baris, kolom]`, `aktif`, `urgensi` (0-10), `bahaya` (0-10).
- `titik_awal`, `titik_akhir` (`null` = bebas), `rintangan_tambahan`, `parameter` (GA dan bobot).

## Keluaran
`results/rute.png`, `results/fuzzy_membership.png`, `results/ga_konvergensi.png`, `results/hasil_eksperimen.md`.

## Sumber dan bantuan AI
Isi bagian ini sebelum dikumpulkan: tuliskan bantuan AI (Claude) dan referensi yang dipakai,
sesuai Bagian VI tugas. Link video demo: (isi di sini).
