# Tugas Besar Matematika Diskrit Lanjut: Case 11, Evakuasi Darurat Gedung H POLBAN

Repositori ini berisi simulasi pathfinding untuk kasus 11 (ledakan panel listrik Lantai 3 Gedung H, Politeknik Negeri Bandung). Dua algoritma dibandingkan: Dijkstra (baseline) dan D* Lite (algoritma SOTA). Kerangka kode berasal dari template dosen (matdis-tubes-2026-master).

## Identitas

- Kelompok: 06
- Mata kuliah: Matematika Diskrit Lanjut
- Kode mata kuliah: 25TI2102
- Kelas: 2D - D4
- Kategori kasus: Pathfinding (Dijkstra / D* Lite)

Anggota:

- Fathia Indira Salsabila, NIM 251524098
- Febiana Afra Nabila Rachman, NIM 251524099
- Fidella Rafida Ariani, NIM 251524100
- Muhammad Ziddan, NIM 251524117

Pembagian pekerjaan:
1. Dijkstra dan denah: Muhammad Ziddan
2. D* Lite dan Fishbone:  Fidella Rafida Ariani
3. Laporan dan denah: Fathia Indira Salsabila
4. YAML dan video: Febiana Afra Nabila Rachman

## Studi kasus

Penghuni ruang H-304 (Lantai 3) harus menuju titik kumpul di luar gedung. Panel listrik di koridor Lantai 3 meledak sehingga koridor utara, tangga utama, dan lift tertutup. Rute dialihkan lewat Tangga Darurat 1 turun ke Lantai 2, Lantai 1, lalu titik kumpul.

Model graf (berasal dari denah Gedung H Lantai 1, 2, dan 3):

- 48 node dan 53 edge, graf berarah. Bobot edge adalah jarak atau waktu tempuh.
- Node 300 adalah titik awal (H-304). Node 900 adalah titik kumpul.
- Penomoran node: 3xx untuk Lantai 3, 2xx untuk Lantai 2, 1xx untuk Lantai 1.
- 4 event DYNAMIC_EDGE_WEIGHT: edge (303,304), (304,305), (302,311), dan (303,312) berubah menjadi bobot 99, artinya tertutup dan sebaiknya dihindari.

Berkas skenario: cases/scenarios/case_11_korsleting_panel.yaml

## Algoritma

- Dijkstra (baseline, hitung ulang dari awal setiap event): algorithms/pathfinding/static_dijkstra.py, kunci registry static_dijkstra (alias pathfinding).
- D* Lite (pencarian mundur dari goal, hanya memperbaiki node yang berubah): algorithms/pathfinding/dstar_lite.py, kunci registry dstar_lite (alias dstar).

Kelas DStarLite menuruni StaticDijkstra, sesuai aturan template. Penjelasan lengkap D* Lite ada di berkas README_DSTAR_LITE.md.

## Cara menjalankan (Windows, Command Prompt)

Butuh Python 3.12 dan Git.

```
git clone https://github.com/febianaafra/CASE11_2D.git
cd CASE11_2D
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

Jalankan dari folder utama repo:

```
python -m scripts.run_simulation -a static_dijkstra
python -m scripts.run_simulation -a dstar_lite
python -m scripts.run_benchmark -a static_dijkstra
python -m scripts.run_benchmark -a dstar_lite
python -m pytest
```

Tanpa -a, simulasi dan benchmark memakai algoritma bawaan (pathfinding, yaitu Dijkstra) pada case_11. Jendela gambar graf akan muncul. Tutup jendelanya bila program menunggu.

Log trace tersimpan di folder output dengan nama output_[case_id]_[NamaAlgoritma].json, misalnya output_case_11_gedung_h_korsleting_panel_DStarLite.json.

## Hasil

Kedua algoritma memberi hasil yang sama:

- Rute awal: [300, 301, 302, 311, 202, 211, 107, 106, 102, 101, 900], biaya 14.
- Setelah event 1 dan 2, rute belum berubah (biaya tetap 14).
- Setelah event 3 (akses tangga utama tertutup): [300, 301, 313, 314, 315, 316, 317, 214, 215, 216, 217, 105, 104, 900], biaya 15, lewat Tangga Darurat 1. Event 4 tidak mengubah rute.

Benchmark jumlah langkah log: Dijkstra 153, D* Lite 53. Angka ini tidak setara langsung, karena Dijkstra mencatat setiap pembaruan jarak, sedangkan D* Lite mencatat setiap node yang diproses.

Tes otomatis: python -m pytest menjalankan 54 tes, semuanya lulus (termasuk 46 tes khusus D* Lite).

## Perubahan dari template dosen dan asumsi

- config/settings.py: skenario bawaan diganti ke case_11 karena berkas case_08 tidak ada di repo ini.
- core/simulation_observers.py: nama berkas output memuat nama algoritma agar hasil dua algoritma tidak saling menimpa. Ini berbeda dari format output_[case_id].json di TUTORIAL dosen.
- core/visualizer.py dan requirements.txt: tampilan graf dirapikan dan matplotlib ditambahkan.
- Graf memakai 48 node sesuai denah asli, sedangkan deskripsi kasus pada template menyebut N=5. Ini kami jadikan asumsi.
- Heuristik D* Lite bernilai nol, karena koordinat pos pada YAML hanya untuk visualisasi dan tidak sebanding dengan bobot edge.
- Folder algorithms/coloring, maxflow, spanning_tree dan YAML kasus lain tidak disertakan karena bukan bagian kasus ini.

## Struktur berkas yang relevan

```
README.md                         Dokumen ini
README_DSTAR_LITE.md              Penjelasan dan hasil D* Lite
TUTORIAL.md, GLOSSARY.md, CASESS.md   Dokumen dari dosen
requirements.txt
config/settings.py                Path dan skenario bawaan
core/                             Kelas dasar, runner, observer, visualizer
cases/scenario_loader.py
cases/scenarios/case_11_korsleting_panel.yaml
algorithms/registry.py
algorithms/pathfinding/static_dijkstra.py
algorithms/pathfinding/dstar_lite.py
tests/                            pytest, termasuk test_dstar_lite.py
scripts/                          run_simulation.py, run_benchmark.py
```
