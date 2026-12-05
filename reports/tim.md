# Laporan tim — Kelompok 12 · Semoga bisa, kasus 12 Upah dan pekerjaan informal

Satu dokumen bersama, enam bagian. Angka harus dapat ditarik ulang dari `data/silver`, `data/gold`,
dan `log-keputusan.csv` yang sudah di-*commit*.

## Ringkasan
Kasus 12 menangani integrasi indikator tingkat provinsi BPS — **Upah Rata-Rata Per Jam Pekerja (`var1172`)** dan **Proporsi Lapangan Kerja Informal (`var2153`)** — dengan pembanding nasional ILOSTAT (`SDG_0851_SEX_OCU_NB` dan `SDG_0831_SEX_ECO_RT`), menghasilkan lapisan Silver sebanyak **1.362 baris** tervalidasi dengan **16 celah panel pemekaran provinsi** dan **24 observasi ekstrem** yang ditandai secara eksplisit tanpa penghapusan data.

## Data dan lineage
Data mentah berasal dari **10 berkas** (`data/raw/MANIFEST.csv`) yang mencakup **2 format BPS** (CSV dan JSON snapshot `2026-10-17` untuk `var1172` dan `var2153`) serta **seri pembanding ILOSTAT** (`SDG_0851_SEX_OCU_NB` dan `SDG_0831_SEX_ECO_RT`, snapshot `2026-10-20`), dengan total **681 kunci observasi BPS** (**393** baris `var1172` dan **288** baris `var2153` per format). Setiap baris pada lapisan Silver menyimpan jejak asal berkas melalui kolom `_berkas_raw` (jalur relatif berkas di `data/raw/`) dan `_sha256_raw` (hash SHA-256 berkas sumber yang diverifikasi terhadap `MANIFEST.csv` saat `unduh_data.py --kasus 12` dan `pipeline.py` dijalankan). Tidak dilakukan penarikan ulang API di luar snapshot resmi karena reproduksibilitas dijaga pada berkas mentah yang terverifikasi.

### Penyimpanan SQL (DuckDB) vs Dokumen JSON Mentah

<<<<<<< HEAD
Pada Tahap 5, skema relasional dari Sprint 1 (`sql/schema_silver.sql`) diperluas menjadi `sql/schema.sql` dan dimuat otomatis oleh `pipeline.py` ke dalam basis data analitik **DuckDB** (`data/warehouse.duckdb`, dikecualikan dari Git) yang mencakup empat tabel ber-PRIMARY KEY dan tipe kolom eksplisit: `silver_indikator` (2.265 baris), `gold_panel` (681 baris), `gold_tabel_nasional` (28 baris), dan `gold_rekonsiliasi` (28 baris).

- **Perbandingan dengan JSON mentah (penyimpanan dokumen):** Menyimpan respons JSON mentah sebagai dokumen (*schema-on-read*) mempertahankan struktur bersarang asli dari API BPS dan ILOSTAT tanpa risiko kehilangan atribut saat ekstraksi awal, tetapi kurang efisien untuk analitik karena tidak menegakkan tipe data numerik/kunci primer, memakan ruang penyimpanan lebih besar, serta lambat untuk agregasi lintas provinsi dan periode.
- **Alasan pemilihan pendekatan per lapisan:**
  - **Lapisan Bronze (`data/raw/`):** Menggunakan berkas **JSON/CSV mentah** beserta verifikasi hash `_sha256_raw` agar bukti audit sumber asli tetap utuh dan tahan terhadap perubahan struktur respons API.
  - **Lapisan Silver & Gold (`data/silver/`, `data/gold/`, dan DuckDB):** Menggunakan format kolumnar **Parquet** yang dimuat ke **DuckDB** (*schema-on-write*). DuckDB dipilih karena bersifat *embedded* (tanpa server terpisah sehingga reproduktif dalam satu perintah `python pipeline.py`), membaca Parquet secara langsung tanpa *overhead* serialisasi, serta menegakkan integritas entitas lewat PRIMARY KEY komposit dan tipe data ketat untuk kueri panel maupun rekonsiliasi nasional.
=======
Pada Tahap 5, skema relasional dari Sprint 1 (`sql/schema_silver.sql`) diperluas menjadi `sql/schema.sql` dan dimuat otomatis oleh `pipeline.py` ke dalam basis data analitik **DuckDB** (`data/warehouse.duckdb`, dikecualikan dari Git) yang mencakup empat tabel ber-*PRIMARY KEY* dan tipe kolom eksplisit (`silver_indikator` 2.265 baris, `gold_panel` 681 baris, `gold_tabel_nasional` 28 baris, dan `gold_rekonsiliasi` 28 baris).

- **Perbandingan dengan JSON mentah (penyimpanan dokumen):** Menyimpan respons JSON mentah sebagai dokumen (*schema-on-read*) mempertahankan struktur bersarang asli dari API BPS dan ILOSTAT tanpa risiko kehilangan atribut saat ekstraksi awal, tetapi kurang efisien untuk analitik karena tidak menegakkan tipe data numerik/kunci primer, memakan ruang penyimpanan lebih besar, serta lambat untuk agregasi lintas provinsi dan periode.
- **Alasan pemilihan pendekatan per lapisan:**
  - **Lapisan Bronze (`data/raw/`):** Menggunakan berkas **JSON/CSV mentah** beserta verifikasi hash `_sha256_raw` terhadap `MANIFEST.csv` agar bukti audit sumber asli tetap utuh dan tahan terhadap perubahan struktur respons API.
  - **Lapisan Silver & Gold (`data/silver/`, `data/gold/`, dan DuckDB):** Menggunakan format kolumnar **Parquet** yang dimuat ke **DuckDB** (*schema-on-write*). DuckDB dipilih karena bersifat *embedded* (tanpa server terpisah sehingga reproduktif dalam satu perintah `python pipeline.py`), membaca Parquet secara langsung tanpa *overhead* serialisasi, serta menegakkan integritas entitas lewat *PRIMARY KEY* komposit dan tipe data ketat untuk kueri panel maupun rekonsiliasi nasional.
>>>>>>> 9a22b9d5e4b8971fdfdb6d2f82beaee31d9f12e5

## Masalah data dan penanganannya

Seluruh temuan pada bagian ini ditarik langsung dari lapisan Silver (`data/silver/silver.parquet`, **1.362 baris**; `results/124450097/metrics.json` baris 3), laporan kelengkapan panel (`reports/kelengkapan_panel.csv` baris 2–17), hasil profil Tahap 2 (`reports/profil-tahap2.md`), serta tercatat pada `log-keputusan.csv` (`K-001` s.d. `K-019` dan aturan `gold`).

| Kategori Masalah | Temuan Utama & Angka Terverifikasi (Sumber Berkas & Baris) | Penanganan & Keputusan | Rujukan Log |
| :--- | :--- | :--- | :--- |
| **Celah panel (Missing)** | Ditemukan **16 sel grid kosong** (`results/124450097/metrics.json` baris 5; `reports/kelengkapan_panel.csv` baris 2–17) pada susunan 38 provinsi × periode, yang menurunkan kelengkapan panel dari **100,0%** menjadi **89,5%** pada tahun 2022–2023 di `var1172` dan `var2153` (`reports/profil-tahap2.md` baris 14–22). Seluruh celah berasal dari 4 provinsi baru hasil pemekaran Papua (`9200` Papua Barat Daya, `9500` Papua Pegunungan, `9600` Papua Tengah, `9700` Papua Selatan) yang baru diterbitkan BPS mulai 2024. | Dibiarkan kosong (**tidak diimputasi** dan tidak digabung kembali ke provinsi induk) agar tidak menciptakan angka observasi buatan (`dampak_baris = 16`). | `K-001`, `K-008` |
| **Outlier asli** | Distribusi upah menceng kanan dan terdapat **24 observasi ekstrem** lintas provinsi (`results/124450097/metrics.json` baris 4; `reports/profil-tahap2.md` baris 25–34), seperti tingkat upah per jam DKI Jakarta pada uji $1{,}5 \times \text{IQR}$ (skala log untuk `var1172`, nilai asli untuk `var2153`). | **Ditandai, tidak dihapus atau di-winsorize.** Baris diberi penanda pada kolom `outlier_ekstrem` dengan mempertahankan nilai sumber apa adanya. | `K-007`, `K-011` |
| **Patahan seri** | Pada seri pembanding ILOSTAT (`SDG_0851_SEX_OCU_NB`), terdapat patahan seri resmi pada **2021** (`OBS_STATUS=B`) serta transisi klasifikasi jabatan ISCO-88 ($\le 2015$) ke ISCO-08 ($\ge 2017$) (`reports/profil-tahap2.md` baris 36–44), dan baris tanpa pasangan pada rekonsiliasi nasional (`8` baris `var1172`, `8` baris `var2153`). Pada seri BPS (`var1172`, `var2153`), tidak ditemukan patahan serentak lintas provinsi. | **Ditandai dan dijelaskan** pada metadata/kategori rekonsiliasi tanpa mengubah angka mentah atau menghapus baris tanpa pasangan. | `K-002`, `K-003`, `K-004`, `K-011`, `K-013`, `K-018`, `K-019` |
| **Revisi & deduplikasi** | Uji silang pada **681 kunci** BPS (**393** baris `var1172` dan **288** baris `var2153`) antara format CSV dan JSON snapshot `2026-10-17` menghasilkan **0 perbedaan nilai** dan **0 nilai tak terbaca** (`reports/profil-tahap2.md` baris 46–54), diikuti deduplikasi panel & snapshot ke **681** baris. | Ditetapkan aturan kunci `(seri_kode, wilayah_kode, periode, rincian)`: nilai identik memakai sumber kanonik CSV, sedangkan nilai berbeda antar-snapshot diperlakukan sebagai revisi dengan memilih snapshot terbaru. | `K-002`, `K-005`, `K-010`, aturan `gold` |
| **Koreksi katalog & struktur** | (1) Satuan `var2153` pada katalog awal belum eksplisit (`docs/katalog_seri.csv` baris 3); (2) Baris agregat **Indonesia (`9999`)** tercampur dalam tabel wilayah; (3) Upah `var1172` masih dalam satuan **nominal (Rupiah/Jam)** (`docs/katalog_seri.csv` baris 2); (4) Seri ILOSTAT memuat rincian sub-populasi dan duplikat agregat (`ECO_AGGREGATE_TOTAL`), serta DDL `sql/schema.sql` diselaraskan ke **18** kolom. | (1) Satuan `var2153` ditetapkan sebagai **persen** dan `var1172` sebagai **rupiah_per_jam**; (2) Indonesia (`9999`) dipisahkan dari grid 38 provinsi; (3) Deflasi inflasi ditunda ke lapisan Gold; (4) Rincian ILOSTAT dikunci pada agregat total (`SEX_T + OCU_SKILL_TOTAL` dan `SEX_T + ECO_SECTOR_TOTAL`). | `K-001`, `K-002`, `K-003`, `K-004`, `K-006`, `K-009`, `K-014`, `K-015`, `K-016`, `K-017` |

## Integrasi dan rekonsiliasi

<<<<<<< HEAD
Integrasi nasional pada lapisan Gold menyandingkan seri provinsi BPS (`var1172` dan `var2153`) dengan pembanding nasional ILOSTAT (`SDG_0851_SEX_OCU_NB` dan `SDG_0831_SEX_ECO_RT`) pada **11 periode tahunan (`2015–2025`)** dalam berkas `data/gold/tabel_nasional_periode_seri.csv` (kolom `periode`, `bps_var1172_upah`, `ilo_0851_upah_total`, `selisih_upah`, `kategori_upah`, `bps_var2153_informal`, `ilo_0831_informal_total`, `selisih_informal`, dan `kategori_informal`), sejalan dengan keputusan `K-003` (baris 4), `K-004` (baris 5), dan `K-009` (baris 10) serta aturan Gold (`rincian_sebanding_panel`, `prioritas_jenis_periode`, dan `satu_nilai_per_sel_snapshot`) di `log-keputusan.csv`. Selisih dihitung tanpa menghapus atau memaksa nilai agar sama, dan baris/tahun tanpa pasangan dibiarkan kosong sesuai ketersediaan data.
=======
Integrasi nasional pada lapisan Gold menyandingkan seri provinsi BPS (`var1172` dan `var2153`) dengan pembanding nasional ILOSTAT (`SDG_0851_SEX_OCU_NB` dan `SDG_0831_SEX_ECO_RT`) pada **11 periode tahunan (2015–2025)** dalam `data/gold/tabel_nasional_periode_seri.csv` serta tabel nasional Gold (**28 baris × 18 kolom**), sejalan dengan keputusan `K-003`, `K-004`, `K-009`, `K-018`, `K-019`, serta aturan Gold (`rincian_sebanding_panel`, `prioritas_jenis_periode`, dan `satu_nilai_per_sel_snapshot`) di `log-keputusan.csv`. Selisih dihitung tanpa menghapus atau memaksa nilai agar sama, dan baris/tahun tanpa pasangan dibiarkan kosong sesuai ketersediaan data.
>>>>>>> 9a22b9d5e4b8971fdfdb6d2f82beaee31d9f12e5

| Pasangan | Seri dibandingkan (kolom sumber) | Tahun berpasangan (`selisih_*` terisi) | Rentang besar selisih (`nilai_utama − pembanding`) | Median selisih | Kategori tercatat (`kategori_*`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Upah per jam** | `bps_var1172_upah` vs `ilo_0851_upah_total` (`SEX_T + OCU_SKILL_TOTAL`) | 8 tahun (`2015, 2016, 2017, 2019, 2020, 2021, 2022, 2023` pada `selisih_upah`; kosong di `2018, 2024, 2025`) | **806,42** (2017) s.d. **2.710,04** (2023) | **1.331,91** (median relatif **9,34%**) | `metode / vintage` (`kategori_upah`) |
| **Informalitas** | `bps_var2153_informal` vs `ilo_0831_informal_total` (`SEX_T + ECO_SECTOR_TOTAL`) | 4 tahun (`2018, 2019, 2022, 2023` pada `selisih_informal`; kosong di `2015–2017, 2020–2021, 2024–2025`) | **-25,282** (2018) s.d. **-20,848** (2022) | **-23,146** (median relatif **-28,71%**) | `cakupan / definisi` (`kategori_informal`) |

<<<<<<< HEAD
- **`metode / vintage` (Upah per jam — `selisih_upah` & `kategori_upah`):** Nilai `bps_var1172_upah` lebih tinggi daripada `ilo_0851_upah_total` pada seluruh 8 tahun berpasangan (**806,42** hingga **2.710,04**, atau **5,74%** hingga **16,61%** relatif terhadap `ilo_0851_upah_total`), mencerminkan perbedaan metode pengolahan/sumber serta *vintage*/transisi seri (`K-003` baris 4 dan `K-009` baris 10 pada `log-keputusan.csv`).
- **`cakupan / definisi` (Informalitas — `selisih_informal` & `kategori_informal`):** Nilai `bps_var2153_informal` (`55,88`–`59,31`) lebih rendah daripada `ilo_0831_informal_total` (`80,158`–`82,262`) pada 4 tahun berpasangan dengan selisih **-25,282** s.d. **-20,848** poin persentase (**-30,73%** s.d. **-26,01%** relatif terhadap `ilo_0831_informal_total`), mencerminkan perbedaan definisi/kriteria informalitas dan cakupan rincian (`K-004` baris 5 pada `log-keputusan.csv`).
- **Periode tanpa pasangan:** Tahun di luar irisan kedua seri dibiarkan kosong pada kolom selisih di `data/gold/tabel_nasional_periode_seri.csv` (`selisih_upah` kosong pada `2018`, `2024`, `2025`; `selisih_informal` kosong pada `2015–2017`, `2020–2021`, `2024–2025`) sesuai aturan `rincian_sebanding_panel` dan `prioritas_jenis_periode` karena salah satu seri tidak tersedia pada tahun tersebut.
=======
- **`metode / vintage` (Upah per jam):** Nilai `bps_var1172_upah` lebih tinggi daripada `ilo_0851_upah_total` pada seluruh 8 tahun berpasangan (**806,42** hingga **2.710,04**, atau **5,74%** hingga **16,61%** terhadap ILOSTAT), mencerminkan perbedaan metode pengolahan/sumber serta vintage/transisi seri (`K-003`, `K-009`, `K-018`).
- **`cakupan / definisi` (Informalitas):** Nilai `bps_var2153_informal` (`55,88`–`59,31`) lebih rendah daripada `ilo_0831_informal_total` (`80,158`–`82,262`) pada 4 tahun berpasangan dengan selisih **-25,282** s.d. **-20,848** poin persentase (**-30,73%** s.d. **-26,01%**), mencerminkan perbedaan definisi/kriteria informalitas dan cakupan rincian (`K-004`, `K-019`).
- **Periode tanpa pasangan:** Tahun di luar irisan kedua seri tidak memiliki nilai selisih (`selisih_upah` kosong pada `2018`, `2024`, `2025`; `selisih_informal` kosong pada `2015–2017`, `2020–2021`, `2024–2025`) karena salah satu seri tidak tersedia pada tahun tersebut.
>>>>>>> 9a22b9d5e4b8971fdfdb6d2f82beaee31d9f12e5

## Validasi dan reproduksibilitas
Lapisan Silver (`data/silver/silver.parquet`, **1.362 baris**) telah diuji menggunakan pemeriksa skema `python -m src.common.skema data/silver/silver.parquet` dan aturan validasi di `src/validasi/`, serta dicocokkan jumlah barisnya ke tabel DuckDB (`silver_indikator` 2.265, `gold_panel` 681, `gold_tabel_nasional` 28, `gold_rekonsiliasi` 28 berstatus `MATCH`). Seluruh alur dari data mentah yang terverifikasi `MANIFEST.csv` dapat dijalankan ulang secara deterministik melalui satu perintah `python pipeline.py`.

<<<<<<< HEAD
## Pembagian kerja
| Anggota | NIM | Komponen | Tugas sampingan | Bagian laporan yang ditulis |
|---|---|---|---|---|
| Zoland Ryo Febriano | 124450065 | Ekstraksi dan lineage | Koordinator | Data dan lineage (`src/ekstraksi/`, jejak `_berkas_raw` & `_sha256_raw`) |
| Bunga Clarisa Sefa | 124450097 | Profil dan pembersihan | Analis Utama | Ringkasan serta Masalah data dan penanganannya (grid 38 provinsi, missing, outlier, patahan seri, deduplikasi) |
| Fitra | 124450102 | Transformasi dan panel | Integrator | Koreksi katalog & struktur panel Silver (`docs/katalog_seri.csv`, integrasi PR ke `main`) |
| Cerine Sihotang | 124450049 | Integrasi, penyimpanan, dan skala | Reproduksi & Demo | Integrasi dan rekonsiliasi serta uji reproduksibilitas (`DEMO.md`) |
| Yulia Kristine Malau | 124450119 | Validasi dan dokumentasi | Penjaga Data & Evaluasi | Validasi dan reproduksibilitas (`src/validasi/`, pemeriksaan skema & `MANIFEST.csv`) |
=======
Perintah reproduksi:

```bash
git clone <url-repo-tim> && cd <nama-repo>
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python unduh_data.py --kasus 12
python pipeline.py
python -m src.common.skema data/silver/silver.parquet
>>>>>>> 9a22b9d5e4b8971fdfdb6d2f82beaee31d9f12e5
