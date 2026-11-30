# SPRINT GOAL & DEFINITION OF DONE (DoD)
## 1. Sprint Goal per Siklus Pengerjaan
### Panel Gold, Basis Data SQL DuckDB, & Rekonsiliasi Nasional 
* **Tujuan Utama (*Sprint Goal*):**
  > *"Menyusun panel provinsi Gold 38 provinsi yang diperkaya transformasi logaritma dan upah riil, memuat seluruh lapisan data ke dalam basis data relasional DuckDB (`warehouse.duckdb`), menyusun tabel rekonsiliasi nasional BPS vs ILOSTAT tanpa menghapus selisih, serta membuktikan reproduksibilitas penuh dari klon bersih."*
* **Target Luaran (*Deliverables*):**
  * **Tahap 4 (`src/gold/panel.py`):** Berkas `data/gold/panel_provinsi_sdg8.parquet` (678 baris: 38 provinsi × periode × 2 indikator; 662 sel terisi, 16 sel pemekaran Papua ditandai `belum_disurvei` tanpa imputasi) dan `panel_provinsi_sdg8_lebar.parquet`, dilengkapi `log_upah_nominal` serta slot `upah_riil_rp_jam`.
  * **Tahap 5 (`sql/schema.sql`, `data/warehouse.duckdb`):** Basis data relasional DuckDB yang memuat 4 tabel ber-`PRIMARY KEY` (`silver_indikator`, `gold_panel`, `gold_tabel_nasional`, `gold_rekonsiliasi`) dengan kecocokan jumlah baris 100% (`MATCH`) terhadap Parquet.
  * **Tahap 6 (`src/gold/tabel_nasional.py`, `src/gold/__init__.py`):** Tabel rekonsiliasi `data/gold/rekonsiliasi_nasional.csv` dan `.parquet` (28 baris perbandingan agregat Indonesia `9999` vs ILOSTAT `IDN`) dengan klasifikasi selisih (`metode & vintage` untuk `var1172`; `cakupan & definisi` untuk `var2153`).
  * **Integrasi & Demo:** Seluruh alur terhubung dalam `python pipeline.py` (waktu eksekusi ~0,9–1,5 detik dari klon bersih), tervalidasi via `python -m src.gold.cek`, dan terdokumentasi dalam video Demo Sprint 2 (≤ 10 menit).

### Sprint 3: Analisis Skala Arsip WDI, Validasi Akhir, & Kesiapan Wawancara (Tahap 7–8)
* **Tujuan Utama (*Sprint Goal*):**
  > *"Menguji skalabilitas pemrosesan dengan seri pengganti dari arsip WDI (`SL.ISV.IFRM.ZS` dan `SL.EMP.WORK.ZS`) melalui perbandingan kinerja pandas vs DuckDB, melengkapi referensi deflator IHK dan seluruh aturan validasi otomatis, serta menuntaskan laporan tim, laporan individu, dan log AI."*
* **Target Luaran (*Deliverables*):**
  * **Tahap 7 (`src/skala/`):** Ekstraksi dan analisis bias cakupan seri pengganti WDI (informalitas non-pertanian vs total ekonomi), disertai laporan *benchmark* waktu eksekusi dan puncak konsumsi memori antara **pandas** dan **DuckDB**.
  * **Tahap 8 (`src/validasi/`):** Penambahan berkas referensi IHK tahunan resmi (`data/ref/ihk_tahunan.csv`) untuk mengisi `upah_riil_rp_jam`, serta pengujian aturan validasi akhir (rentang nilai upah positif, informalitas `0–100`, ketunggalan kunci primer, dan keutuhan *lineage*).
  * **Dokumentasi Final:** Kelengkapan `reports/tim.md`, `reports/individu/<nim>.md` untuk seluruh 5 anggota, `AI_LOG.md`, dan pembaruan akhir `log-keputusan.csv`.

## 2. Definition of Done (DoD)

Suatu tugas, komponen, atau *pull request* dinyatakan **Selesai (*Done*)** apabila memenuhi seluruh kriteria berikut:

### 2.1 Standar Kode & Reproduksibilitas (*Code & Reproducibility DoD*)
- [ ] **Eksekusi Klon Bersih:** Kode dapat dijalankan dari awal di direktori baru hasil `git clone` tanpa error (`python unduh_data.py --kasus 12` diikuti `python pipeline.py`).
- [ ] **Batas Waktu Eksekusi:** Seluruh *pipeline* dari ekstraksi hingga pemuatan SQL selesai dijalankan dalam waktu **< 15 menit** (target tim: **< 5 detik**).
- [ ] **Kompatibilitas Lintas OS:** Tidak ada *hardcoded path* lokal (seperti `C:\Users\...` atau `D:\...`) dan seluruh berkas teks/SQL menggunakan UTF-8 tanpa BOM agar berjalan mulus di Windows, Linux, dan macOS.
- [ ] **Keterlacakan Sumber (*Data Lineage*):** Setiap baris pada lapisan Silver dan Gold memuat metadata asal berkas (`_berkas_raw` / `silver_berkas_raw`) dan *hash* SHA-256 (`_sha256_raw` / `silver_sha256_raw`) yang cocok dengan `MANIFEST.csv`.

### 2.2 Standar Kualitas & Integritas Data (*Data Quality DoD*)
- [ ] **Kesesuaian Skema Silver:** `data/silver/silver.parquet` lolos pemeriksaan `python -m src.common.skema data/silver/silver.parquet` tanpa error.
- [ ] **Kesesuaian Panel Gold:** `data/gold/panel_provinsi_sdg8.parquet` lolos pemeriksaan `python -m src.gold.cek` (kunci tidak kembar, satuan tidak tercampur dalam satu kolom, 16 sel pemekaran Papua ditandai `belum_disurvei` tanpa imputasi).
- [ ] **Pelestarian Pencilan & Selisih:** Tidak ada penghapusan diam-diam terhadap observasi ekstrem (`24` *outlier* ditandai pada `outlier_ekstrem = True`) maupun terhadap baris selisih rekonsiliasi nasional (`28` baris tersimpan lengkap dengan kategori penjelasan).
- [ ] **Integritas Basis Data SQL:** Seluruh tabel di `data/warehouse.duckdb` memiliki definisi `PRIMARY KEY` pada `sql/schema.sql` dan jumlah barisnya 100% `MATCH` dengan berkas Parquet sumbernya.

### 2.3 Standar Dokumentasi & Kolaborasi Tim (*Documentation & Git DoD*)
- [ ] **Pencatatan Keputusan:** Setiap perubahan struktur tabel, pemetaan kode wilayah, koreksi satuan, dan aturan penyelarasan dicatat ke dalam `log-keputusan.csv` beserta alternatif yang ditolak.
- [ ] **Laporan & Artefak Terbarukan:** Output ringkasan di `reports/` (`profil_tahap2.md`, `kelengkapan_panel.csv`, `sel_kosong_grid.csv`, `rekonsiliasi_tahap6.md`) sinkron dengan versi terbaru data di `data/silver/` dan `data/gold/`.
- [ ] **Keterbukaan Penggunaan AI:** Setiap penggunaan asisten AI dalam perancangan kode atau dokumentasi dicatat secara jujur pada `AI_LOG.md` (meliputi *prompt*, bagian yang dipakai, dan bagian yang dimodifikasi/diverifikasi).
- [ ] **Pesan Commit & Tinjauan:** Kode telah di-*commit* ke repositori GitHub tim dengan pesan yang jelas dan tidak merusak hasil validasi komponen anggota lain.
