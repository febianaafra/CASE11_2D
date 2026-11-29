# D* Lite untuk Kasus 11: Evakuasi Darurat Gedung H

Bagian ini mendokumentasikan implementasi algoritma D* Lite (Koenig & Likhachev, 2002) pada kasus 11 (ledakan panel listrik Lantai 3 Gedung H POLBAN). Pembanding: Dijkstra (`StaticDijkstra`, template dosen).

## Berkas yang dikerjakan

| Berkas | Isi |
|---|---|
| `algorithms/pathfinding/dstar_lite.py` | Implementasi D* Lite, turun dari `StaticDijkstra`, terdaftar sebagai `dstar_lite` (alias `dstar`) |
| `tests/test_dstar_lite.py` | Tes khusus D* Lite: registry, rute awal dan akhir, kecocokan dengan Dijkstra, auditor scaffolding, dan graf acak |

Perubahan kecil di berkas bersama: `config/settings.py` (skenario default ke case_11), `core/simulation_observers.py` (nama berkas output memuat nama algoritma), `core/visualizer.py` (tampilan graf lebih terbaca), `requirements.txt` (menambah matplotlib).

## Cara menjalankan

Dari folder utama repo, dengan venv aktif:

```
python -m scripts.run_simulation -a dstar_lite
python -m scripts.run_simulation -a static_dijkstra
python -m scripts.run_benchmark
python -m pytest
```

Hasil trace JSON disimpan di folder `output/` dengan nama `output_<case_id>_<NamaKelas>.json`, misalnya `output_case_11_gedung_h_korsleting_panel_DStarLite.json` dan `output_case_11_gedung_h_korsleting_panel_StaticDijkstra.json`. Nama dibedakan per algoritma agar hasil keduanya tidak saling menimpa (template dosen memakai `output_<case_id>.json`).

## Hasil pada kasus 11

- Rute awal: `[300, 301, 302, 311, 202, 211, 107, 106, 102, 101, 900]`, biaya 14.
- Rute setelah ledakan: `[300, 301, 313, 314, 315, 316, 317, 214, 215, 216, 217, 105, 104, 900]`, biaya 15 (lewat Tangga Darurat 1). Sama dengan Dijkstra.
- Benchmark: D* Lite 53 langkah, Dijkstra 153 langkah. Keduanya menghitung jenis log berbeda (Dijkstra mencatat tiap relaksasi edge, D* Lite tiap node yang di-expand), jadi angka ini tidak sepenuhnya setara.

## Catatan

- Heuristik D* Lite bernilai nol (`h = 0`, fungsi `heuristic` di `dstar_lite.py`). Alasannya, koordinat `pos` di YAML hanya untuk visualisasi dan tidak sebanding dengan bobot edge. Secara teori heuristik nol sah (tidak negatif dan konsisten), dan hasil rute tetap benar.
- YAML kasus memakai denah asli Gedung H (48 node), sedangkan template dosen berdeskripsi N=5.
- Tiga tes lama (`test_dijkstra.py` dan `test_scenario_loader.py`) berisi angka khusus case_08 dan gagal pada case_11. Itu bukan bagian D* Lite.
