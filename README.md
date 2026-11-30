# Tugas Besar Matematika Diskrit Lanjut: Case 11, Evakuasi Darurat Gedung H POLBAN

Tugas Besar Matematika Diskrit Lanjut, Case 11. Repositori ini berisi simulasi pathfinding saat panel listrik Lantai 3 Gedung H, Politeknik Negeri Bandung, meledak dan menutup jalur evakuasi utama. Dua algoritma dibandingkan: **Dijkstra** (klasik, baseline) dan **D\* Lite** (lanjut, SOTA). Kerangka kode berasal dari template dosen (matdis-tubes-2026-master).

## Identitas

- Kelompok: 06
- Mata kuliah: Matematika Diskrit Lanjut
- Kode mata kuliah: 25TI2102
- Kelas: 2D - D4, Politeknik Negeri Bandung
- Kategori kasus: Pathfinding (Dijkstra / D* Lite)

Anggota dan pembagian pekerjaan:

| Nama | NIM | Peran |
|---|---|---|
| Fathia Indira Salsabila | 251524098 | Menggambar vertex dan edge, laporan, fishbone |
| Febiana Afra Nabila Rachman | 251524099 | YAML dan video |
| Fidella Rafida Ariani | 251524100 | Fishbone dan D* Lite |
| Muhammad Ziddan | 251524117 | Dijkstra dan README |

## Latar belakang isu

Pada 30 Oktober 2025, Polban bersama Damkar Bandung Barat menggelar Pelatihan dan Simulasi Tanggap Darurat Kebakaran dengan ajakan "Siaga Kebakaran, Siaga Kampus!". Pelatihan melatih penghuni bertindak cepat. Pertanyaan yang kami angkat berikutnya: saat bencana benar-benar terjadi dan sebagian jalur sudah tertutup, ke mana rute evakuasi terbaik di Gedung H? Rute yang dipilih sebelum kejadian bisa mendadak tidak layak, sehingga dibutuhkan algoritma yang menghitung ulang rute saat jalur tertutup.

## Studi kasus

Penghuni ruang H-304 (Lantai 3) harus menuju titik kumpul di luar gedung. Panel listrik di koridor Lantai 3 meledak sehingga koridor utara, tangga utama, dan lift tertutup. Rute dialihkan lewat Tangga Darurat 1 turun ke Lantai 2, Lantai 1, lalu titik kumpul.

### Analisis fishbone
![Diagram fishbone evakuasi Lantai 3 Gedung H](docs/fishbone.jpeg) 
Penyebab terhambatnya evakuasi Lantai 3 dikelompokkan dalam 6 kategori: Manusia, Metode, Mesin (panel), Material, Infrastruktur, dan Lingkungan. Empat akar masalah dipilih untuk dimodelkan ke graf karena bisa diterjemahkan menjadi struktur graf atau bobot edge:

| Akar masalah | Wujud di model graf |
|---|---|
| Panel di samping tangga utama dan lift | Bobot edge 303→304, 304→305, 302→311, 303→312 naik menjadi 99 |
| Koridor linear tunggal | Topologi koridor Lantai 3: satu sumbu 300→301→…→305 |
| Tangga Darurat 2 jauh, hanya lewat sisi panel | TD-2 (306 sampai 310) hanya terjangkau lewat 305, sehingga praktis terputus |
| Rute evakuasi statis tanpa rerouting | Alasan memakai algoritma yang menghitung ulang rute: Dijkstra dan D* Lite |

Sengaja tidak dimodelkan: perawatan panel tidak rutin dan penghuni tidak hafal jalur atau panik. Keduanya soal pencegahan dan perilaku, bukan pemilihan rute, sehingga tidak bisa dijadikan bobot edge.

## Model graf

Gedung H tiga lantai diubah menjadi graf berarah berbobot dan disimpan sebagai berkas YAML.

- **Vertex**: titik penting (ruang, persimpangan, tangga, lift, pintu keluar).
- **Edge**: jalur yang bisa dilalui antar dua titik. Arah edge mengikuti arah evakuasi menuju titik kumpul (tangga dipakai turun).
- **Bobot**: ukuran jarak atau waktu tempuh edge.
- Titik awal: node **300** (H-304, Lantai 3). Tujuan: node **900** (titik kumpul).
- Penomoran: 3xx untuk Lantai 3, 2xx untuk Lantai 2, 1xx untuk Lantai 1, 900 untuk titik kumpul.
![Denah Lantai 3 Gedung H](docs/LANTAI_3.png)
![Denah Lantai 2 Gedung H](docs/LANTAI_2.png) 
![Denah Lantai 1 Gedung H](docs/LANTAI_1.png) 

### Ukuran graf: 48 vertex dan 53 edge

Syarat minimal tugas adalah 20 vertex.

| Bagian | Kode node | Vertex | Edge dalam lantai |
|---|---|---|---|
| Lantai 3 | 3xx | 18 | 17 |
| Lantai 2 | 2xx | 17 | 16 |
| Lantai 1 | 1xx | 12 | 10 |
| Titik kumpul | 900 | 1 | - |
| Antar-lantai / menuju pintu keluar | | | 10 |

Total edge: 17 + 16 + 10 + 10 = 53. Dari jumlah itu, 43 edge berada dalam lantai dan 10 edge antar-lantai atau menuju keluar (6 sambungan ujung tangga ke lantai di bawahnya dan 4 dari pintu keluar ke titik kumpul).

### Bobot edge

- Bobot di YAML bernilai 1 sampai 6, dibaca langsung dari denah Gedung H Lantai 1, 2, dan 3. Tidak ada rumus hitung otomatis.
- Dasar pemilihan: supaya rute hasil algoritma bisa dicocokkan langsung dengan denah. Belum ada regulasi atau pengukuran lapangan.
- Bobot bersifat tetap, kecuali saat event (menjadi 99).
- **Bobot 99** adalah konstanta model untuk menandai jalur tertutup, bukan hasil pengukuran. Edge yang tertutup tidak dihapus supaya graf tetap utuh. Karena 99 jauh di atas biaya rute alternatif (15), jalur tertutup selalu kalah dan tersingkir dari rute terpilih.

## Skenario gangguan

Berkas skenario: `cases/scenarios/case_11_korsleting_panel.yaml`. Empat event `DYNAMIC_EDGE_WEIGHT` dijalankan berurutan dalam satu skenario:

| Event | Edge (YAML) | Bagian koridor / akses | Bobot baru |
|---|---|---|---|
| 1 | 303 → 304 | Koridor depan panel listrik | 99 |
| 2 | 304 → 305 | Ujung koridor utara | 99 |
| 3 | 302 → 311 | Akses tangga utama | 99 |
| 4 | 303 → 312 | Akses lift | 99 |

Contoh potongan YAML:

```yaml
execution_plan:
  start_node: 300
  goal_node: 900
  events:
    - step: 1
      target_edge: [302, 311]
      new_weight: 99.0
```

## Algoritma

### Dijkstra (baseline)

Kode: `algorithms/pathfinding/static_dijkstra.py`, kunci registry `static_dijkstra` (alias `pathfinding`).

1. Ambil titik dengan jarak sementara terkecil.
2. Periksa tetangganya, perbarui jarak bila lebih pendek.
3. Ulangi sampai tujuan terambil.

Bobot tidak negatif, sehingga hasilnya pasti terpendek. Kompleksitas O((V+E) log V). Kelemahannya: tidak mengingat hasil sebelumnya, jadi setiap event dihitung ulang dari nol.

### D* Lite (SOTA)

Kode: `algorithms/pathfinding/dstar_lite.py`, kunci registry `dstar_lite` (alias `dstar`). Kelas `DStarLite` menuruni `StaticDijkstra`, sesuai aturan template. Algoritma ini dikembangkan oleh Koenig dan Likhachev. Penjelasan lengkap ada di `DSTAR_LITE.md`.

Ide utamanya: ingat hasil sebelumnya, lalu saat ada perubahan, perbaiki hanya bagian yang terdampak.

1. **Mencari mundur dari titik kumpul.** Yang disimpan di tiap titik adalah jarak titik itu ke tujuan. Tujuan tidak berpindah, jadi jarak ke tujuan tetap berguna dan saat jalan tertutup hanya titik di sekitarnya yang perlu dibenahi.
2. **Dua angka per titik.**
   - `g`: jarak ke tujuan yang sudah dipercayai.
   - `rhs`: jarak ke tujuan yang dihitung ulang dari tetangga satu langkah ke depan (bobot edge + `g` tetangga, ambil yang terkecil).
   - `g = rhs`: konsisten. `g > rhs`: ada jalan lebih pendek, ambil nilai baru. `g < rhs`: nilai lama terlalu optimis (jalan tertutup), buang lalu hitung ulang.
   - Titik yang tidak konsisten masuk antrean prioritas (`key`). Titik terdekat tujuan dikerjakan lebih dulu.

Contoh kecil (S, A, B, G dengan S-A 1, A-G 1, S-B 2, B-G 2): awalnya rute S → A → G biaya 2. Saat edge A → G menjadi 99, hanya A dan S yang dihitung ulang (tiga langkah perbaikan), titik B tidak disentuh, dan rute baru S → B → G berbiaya 4.

Dua catatan implementasi:

- **`km = 0`**: di algoritma asli, `km` menyesuaikan key bila titik awal bergerak (misalnya robot). Pada simulasi kami titik awal tetap, jadi `km` selalu nol.
- **Heuristik `h = 0`**: koordinat `pos` pada YAML hanya untuk visualisasi dan skalanya tidak sebanding dengan bobot edge. Heuristik nol tetap sah dan hasilnya tetap optimal. Algoritmanya mirip Dijkstra yang bisa memperbaiki dirinya sendiri.

## Alur program (pipeline)

- **Input**: berkas YAML kasus (node berisi label dan posisi, edge berisi bobot, rencana eksekusi berisi titik awal, tujuan, dan event). Dibaca menjadi graf berarah (adjacency list, NetworkX).
- **Proses**: algoritma menghitung rute awal, runner menyuntikkan event satu per satu, rute dihitung ulang tiap event (D* Lite melakukannya secara inkremental).
- **Output**: gambar graf dengan rute aktif, metrik (jumlah langkah dan waktu), berkas JSON jejak kerja algoritma, dan fungsi objektif berupa total biaya rute.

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

Tanpa `-a`, simulasi dan benchmark memakai algoritma bawaan (`pathfinding`, yaitu Dijkstra) pada case_11. Setiap simulasi membuka 5 jendela gambar graf (kondisi normal dan 4 event). Tutup jendelanya agar program lanjut berjalan.

Log trace tersimpan di folder `output` dengan nama `output_[case_id]_[NamaAlgoritma].json`, misalnya `output_case_11_gedung_h_korsleting_panel_DStarLite.json`.

## Hasil

Kedua algoritma memberi rute dan biaya yang sama di setiap event, jadi D* Lite tidak mengorbankan ketepatan.

| Fase | Dijkstra | D* Lite |
|---|---|---|
| Rute awal | 14 | 14 |
| Event 1 (303-304) | 14 | 14 |
| Event 2 (304-305) | 14 | 14 |
| Event 3 (302-311) | 15 | 15 |
| Event 4 (303-312) | 15 | 15 |

- Rute awal (biaya 14, lewat tangga utama): `[300, 301, 302, 311, 202, 211, 107, 106, 102, 101, 900]`.
- Event 1 dan 2 tidak mengubah rute, karena koridor yang tertutup tidak dipakai rute tersebut.
- Event 3 (akses tangga utama tertutup) memindahkan rute ke Tangga Darurat 1 dengan biaya 15: `[300, 301, 313, 314, 315, 316, 317, 214, 215, 216, 217, 105, 104, 900]`.
- Event 4 (lift) tidak mengubah rute.
- Bila rute lama tidak dihitung ulang, biayanya menjadi 112 karena melewati edge yang tertutup, dibanding rute optimal 15 setelah dihitung ulang.

### Benchmark

Pekerjaan D* Lite per fase, dihitung dari log `EXPAND_VERTEX` pada `output/output_case_11_gedung_h_korsleting_panel_DStarLite.json`:

| Fase | Titik dikerjakan D* Lite |
|---|---|
| Rute awal | 36 (sama seperti Dijkstra, belum ada hasil yang bisa dipakai ulang) |
| Event 1 | 0 |
| Event 2 | 0 |
| Event 3 | 7 (edge yang tertutup tepat dipakai rute) |
| Event 4 | 0 |
| **Total** | **43** |

Dijkstra menghitung ulang dari awal di setiap event, totalnya sekitar 130 titik (hitungan Dijkstra standar pada graf yang sama). Jumlah langkah log bawaan (Dijkstra 153, D* Lite 53) tidak setara langsung, karena Dijkstra mencatat setiap pembaruan jarak sedangkan D* Lite mencatat setiap node yang diproses. Karena itu perbandingan utama memakai jumlah titik yang dikerjakan.

**Overkill atau optimal?** Keunggulan D* Lite muncul saat event, karena sebagian besar event tidak menyentuh titik yang relevan. Namun graf ini hanya 48 vertex dan selisih waktu absolutnya hanya milidetik, sehingga untuk graf sekecil ini Dijkstra sudah cukup. D* Lite unggul pada graf besar atau gangguan yang sering.

### Pengujian

`python -m pytest` menjalankan 54 tes, semuanya lulus, termasuk 46 tes khusus D* Lite. Tes memastikan hasil D* Lite sama dengan Dijkstra di setiap event dan sama dengan NetworkX pada 40 graf acak.

## Asumsi dan batasan model

1. **Bobot statis**: bobot hanya berubah lewat event, tidak mengikuti kondisi nyata.
2. **Kepadatan dan kapasitas** orang, tangga, dan lift belum dimodelkan, padahal datanya ada di YAML.
3. **Satu agen**: YAML mencatat 5 penghuni (`evacuees`), tetapi simulasi hanya memakai satu orang.
4. **Titik awal tetap**: titik awal tidak berpindah, sehingga fitur `km` pada D* Lite belum teruji.
5. **Heuristik nol**: posisi pada data hanya untuk gambar, tidak sebanding dengan bobot. Hasil tetap benar.
6. **Dasar bobot**: bobot berasal dari denah, bukan pengukuran atau data lapangan.

Asumsi lain: event dijalankan berurutan (koridor yang tertutup di event sebelumnya tetap tertutup), dan graf memakai 48 node sesuai denah asli sedangkan deskripsi kasus pada template menyebut N=5.

## Temuan utama

- Ledakan membuat rute utama tidak bisa dipakai. Rute aman lewat Tangga Darurat 1 hanya menambah biaya dari 14 menjadi 15.
- Dijkstra dan D* Lite sama-sama optimal dan menghasilkan rute identik.
- D* Lite menghemat pekerjaan saat event (43 titik vs sekitar 130), tetapi pada graf 48 vertex manfaat praktisnya terbatas.

## Rencana tindak lanjut

- **Variasi algoritma dan model (prioritas usulan)**: titik awal bergerak agar `km` berfungsi, heuristik dari posisi, serta kapasitas dan jumlah orang dengan Max-Flow.
- **Kualitas dan akuisisi data**: sensor atau data real-time untuk mengurangi asumsi bobot.

## Perubahan dari template dosen

- `config/settings.py`: skenario bawaan diganti ke case_11 karena berkas case_08 tidak ada di repo ini.
- `core/simulation_observers.py`: nama berkas output memuat nama algoritma agar hasil dua algoritma tidak saling menimpa. Ini berbeda dari format `output_[case_id].json` di TUTORIAL dosen.
- `core/visualizer.py` dan `requirements.txt`: tampilan graf dirapikan dan matplotlib ditambahkan.
- Folder `algorithms/coloring`, `maxflow`, `spanning_tree` dan YAML kasus lain tidak disertakan karena bukan bagian kasus ini.

## Struktur berkas yang relevan

```
README.md                         Dokumen ini
DSTAR_LITE.md                     Penjelasan dan hasil D* Lite
TUTORIAL.md, GLOSSARY.md, CASESS.md   Dokumen dari dosen
requirements.txt
docs/Presentasi_Final_Kelompok06.pptx   Slide presentasi
config/settings.py                Path dan skenario bawaan
core/                             Kelas dasar, runner, observer, visualizer
cases/scenario_loader.py
cases/scenarios/case_11_korsleting_panel.yaml
algorithms/registry.py
algorithms/pathfinding/static_dijkstra.py
algorithms/pathfinding/dstar_lite.py
tests/                            pytest, termasuk test_dstar_lite.py
scripts/                          run_simulation.py, run_benchmark.py
output/                           Log trace JSON
```

## Referensi

- Koenig, S. dan Likhachev, M. *D\* Lite*. Algoritma pencarian ulang inkremental untuk graf yang berubah.
- Unggahan Polban dan Damkar Bandung Barat, Pelatihan dan Simulasi Tanggap Darurat Kebakaran, 30 Oktober 2025.
