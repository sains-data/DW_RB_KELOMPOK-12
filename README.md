# Capstone Data Wrangling — Kelompok 12 (Semoga bisa)
## Kasus 12: Upah dan Pekerjaan Informal

| Nama | NIM | Komponen | Tugas Sampingan |
| :--- | :--- | :--- | :--- |
| Cerine Sihotang | 124450049 | Validasi & Dokumentasi | Reproduksi & Demo |
| Zoland Ryo Febriano | 124450065 | Ekstraksi & Lineage | Koordinator |
| Bunga Clarisa Sefa | 124450097 | Profil & Pembersihan | Penjaga Data & Evaluasi |
| Fitra | 124450102 | Transformasi & Panel|Integrator|
| Yulia Kristine Malau | 124450119 | Validasi dan dokumentasi | Penjaga Data & Evaluasi |

Proyek ini mengolah, membersihkan, dan mengintegrasikan data upah per jam dan informalitas ketenagakerjaan di Indonesia. Analisis menggunakan indikator Badan Pusat Statistik (BPS) pada tingkat provinsi (38 provinsi susunan 2025) dan agregat nasional (`9999`), serta indikator pembanding dari ILOSTAT pada tingkat nasional.

Pengolahan dilakukan melalui tahapan Bronze, Silver, Gold, penyimpanan SQL (DuckDB), hingga rekonsiliasi untuk menghasilkan data yang terstruktur, terdokumentasi, dan dapat direproduksi.

## Pertanyaan Analisis

1. Bagaimana perkembangan upah per jam (`var1172`) dan indikator pekerjaan informal (`var2153`) di Indonesia, serta bagaimana perbandingannya dengan indikator pembanding nasional ILOSTAT?
2. Bagaimana variasi upah antarprovinsi (38 provinsi susunan 2025) terbentuk dan mengapa transformasi distribusi diperlukan karena distribusi upah tidak simetris?
3. Bagaimana penyamaan satuan, mata uang, dan rincian kategori dilakukan saat merekonsiliasikan seri BPS dengan indikator ILOSTAT (`SDG_0851_SEX_OCU_NB` dan `SDG_0831_SEX_ECO_RT`)?
4. Bagaimana keterkaitan lintas indikator pada panel provinsi (`wilayah_kode × periode × indikator`) terbaca dari waktu ke waktu?

Pertanyaan keempat menjadi arah analisis melalui pembentukan panel provinsi. Hasilnya digunakan untuk melihat pola keterkaitan, bukan untuk menyimpulkan hubungan sebab-akibat.

## Sumber Data

### Badan Pusat Statistik (BPS)

Seri utama yang digunakan (snapshot 17–20 Oktober 2026):

| Kode seri | Indikator | Periode |
|---|---|---|
| `var1172` | Upah per jam (rupiah nominal) | 2015–2025 |
| `var2153` | Pekerjaan informal / indikator terkait ketenagakerjaan | 2018–2025 |

Data BPS mencakup 38 provinsi (susunan 2025) dan agregat nasional (`9999`), dengan periode tahunan sesuai ketersediaan masing-masing indikator.

### ILOSTAT

Indikator pembanding tingkat nasional:

| Kode indikator | Indikator | Periode |
|---|---|---|
| `SDG_0851_SEX_OCU_NB` | Indikator pembanding upah/okupasi ILOSTAT | 2007–2023 |
| `SDG_0831_SEX_ECO_RT` | Indikator pembanding ketenagakerjaan/informalitas ILOSTAT | 2016–2023 |

Data ILOSTAT digunakan sebagai pembanding pada tingkat nasional. Perbedaan definisi indikator, satuan/mata uang, rincian kategori, dan ketersediaan periode diperhatikan dalam proses rekonsiliasi.

## Alur Pengolahan Data

```text
Data Mentah (Bronze)
        |
        v
Pembersihan dan Standardisasi
        |
        v
Silver Layer
        |
        v
Seleksi dan Transformasi
        |
        v
Gold Layer
        |
        v
Panel Provinsi dan Data Nasional
        |
        v
Penyimpanan SQL (DuckDB)
        |
        v
Rekonsiliasi BPS dan ILOSTAT
        |
        v
Validasi dan Laporan Analisis
```

### 1. Bronze — Ekstraksi Data

Data mentah diunduh dari sumber BPS dan ILOSTAT melalui `python unduh_data.py --kasus 12` (paket snapshot 17–20 Oktober 2026). Berkas sumber dipertahankan untuk menjaga bentuk asli data, dan manifest digunakan untuk mencatat checksum SHA-256 melalui `src.common.manifest` sebagai bagian dari pemeriksaan lineage. Folder `data/raw/` tidak di-commit ke repositori.

### 2. Silver — Pembersihan dan Standardisasi

Data diseragamkan ke dalam skema Silver (`sumber`, `seri_kode`, `wilayah_kode`, `nama_wilayah`, `periode`, `jenis_periode`, `rincian`, `nilai`, `satuan`, `_berkas_raw`, `_sha256_raw`) dengan kunci unik `sumber + seri + wilayah + periode + rincian + berkas`.

Tahap ini mencakup pemetaan 38 provinsi susunan 2025 (`kode_bps * 100`) dan agregat nasional (`9999`), penanganan nilai kosong tanpa imputasi buatan, pemeriksaan duplikasi, konsistensi satuan, dan validasi nilai.

### 3. Gold — Transformasi dan Pembentukan Panel

Data Silver diseleksi dan ditransformasi untuk membentuk panel provinsi (`wilayah_kode × periode × indikator`), data nasional, dan tabel rekonsiliasi nasional.

Nilai upah dipertahankan dalam rupiah nominal tanpa mengarang penyesuaian inflasi, sementara distribusi upah yang tidak simetris ditangani menggunakan transformasi yang tepat.

### 4. Penyimpanan SQL

DuckDB digunakan untuk menyimpan data terstruktur pada lapisan SQL dan mendukung pemeriksaan hasil pengolahan. Berkas basis data lokal dibangun ulang oleh pipeline sehingga tidak perlu di-commit ke repositori.

### 5. Rekonsiliasi

Rekonsiliasi membandingkan indikator BPS dan ILOSTAT pada tingkat nasional. Perbedaan nilai ditinjau berdasarkan definisi indikator, satuan/mata uang, rincian kategori jabatan/ekonomi, cakupan, dan ketersediaan periode.

## Ringkasan Hasil

Hasil pipeline terakhir menunjukkan (sesuaikan angka detail lainnya dengan hasil pipeline akhir yang ter-commit di `data/silver/`, `data/gold/`, dan `log-keputusan.csv`):

| Komponen | Hasil |
|---|---:|
| Berkas mentah yang diekstrak | 6 berkas |
| Baris mentah diekstrak | 2.265 baris |
| Wilayah pada Silver | 39 (38 provinsi dan Indonesia `9999`) |
| Seri utama BPS | 2 seri (`var1172`, `var2153`) |
| Seri pembanding ILOSTAT | 2 seri (`SDG_0851_SEX_OCU_NB`, `SDG_0831_SEX_ECO_RT`) |
| Keputusan tercatat di `log-keputusan.csv` | Tercatat hingga `K-019` |

Validasi Silver dan Gold diperiksa menggunakan skema Silver (`src.common.skema`) dan aturan validasi Pandera (`src/validasi/`).

### Temuan dan Catatan Kualitas Data

- Penanganan anomali, missing, duplikasi, dan batas periode dicatat beserta dampak baris dan alternatif yang ditolak pada `log-keputusan.csv` (termasuk rekonsiliasi `K-019`).
- Nilai kosong/tidak tersedia dipertahankan sesuai faktanya tanpa diisi nol atau imputasi buatan.
- Upah dipertahankan dalam rupiah nominal (`var1172`) dan distribusi upah antarprovinsi yang tidak simetris ditangani dengan transformasi yang sesuai, sedangkan perbedaan satuan/mata uang dan rincian kategori pada seri pembanding ILOSTAT disamakan/dijelaskan pada tahap rekonsiliasi.
- Hasil rekonsiliasi tidak dimaknai sebagai bukti bahwa salah satu sumber keliru. Interpretasi tetap mempertimbangkan perbedaan definisi, cakupan, dan ketersediaan periode.
- Analisis arsip WDI 142 rilis (`--arsip-wdi`) dan perbandingan performa `pandas` vs DuckDB belum sempat diselesaikan penuh pada iterasi ini dan dicatat jujur sebagai keterbatasan.

## Struktur Repository

```text
DW_RB_KELOMPOK-12/
├── data/
│   ├── silver/              # Hasil pengolahan Silver (silver.parquet)
│   └── gold/                # Hasil transformasi Gold (panel & rekonsiliasi)
├── docs/
│   └── data-dictionary.md   # Kamus data Silver dan Gold
├── reports/
│   ├── tim.md               # Laporan utama tim
│   └── individu/            # Laporan individu anggota
├── results/                 # Hasil dan metrik eksekusi
├── sql/                     # Skema dan skrip SQL / DuckDB
├── src/
│   ├── common/              # Utilitas manifest, skema, dan hasil
│   ├── ekstraksi/           # Pembaca format mentah BPS & ILOSTAT
│   ├── silver/              # Profil, pembersihan, penyeragaman
│   ├── gold/                # Transformasi panel, rekonsiliasi, SQL
│   ├── skala/               # Modul tahap skala (arsip WDI)
│   └── validasi/            # Aturan validasi data (Pandera)
├── AI_LOG.md                # Catatan penggunaan AI
├── log-keputusan.csv        # Log keputusan pengolahan
├── pipeline.py              # Pipeline pengolahan
├── unduh_data.py            # Pengunduh data mentah
├── requirements.txt         # Dependensi proyek
└── README.md
```

## Anggota Kelompok

| Nama | NIM | Komponen | Tugas Sampingan |
|---|---:|---|---|
| Cerine Sihotang | `124450049` | Validasi & Dokumentasi | Reproduksi & Demo |
| Zoland Ryo Febriano | `124450065` | Ekstraksi & Lineage | Koordinator |
| Bunga Clarisa Sefa | `124450097` | Profil & Pembersihan | Penjaga Data & Evaluasi |
| Fitra | `124450102` | Transformasi & Panel | Integrator |
| Yulia Kristine Malau | `124450119` | Validasi dan dokumentasi | Penjaga Data & Evaluasi |

## Dokumentasi

- [Laporan utama tim](reports/tim.md)
- [Laporan individu anggota](reports/individu/)
- [Kamus data](docs/data-dictionary.md)
- [Log keputusan](log-keputusan.csv)
- [Catatan penggunaan AI](AI_LOG.md)

## Panduan Reproduksi

Pastikan Git dan Python telah terpasang. Jalankan perintah berikut dari terminal.

### 1. Clone repository

```bash
git clone https://github.com/sains-data/DW_RB_KELOMPOK-12.git
cd DW_RB_KELOMPOK-12
```

### 2. Buat dan aktifkan virtual environment

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

macOS/Linux:

```bash
source .venv/bin/activate
```

### 3. Instal dependensi

```bash
pip install -r requirements.txt
```

### 4. Unduh data mentah

```bash
python unduh_data.py --kasus 12
```

### 5. Jalankan pipeline

```bash
python pipeline.py
```

### 6. Periksa skema Silver

```bash
python -m src.common.skema data/silver/silver.parquet
```

Pipeline akan membangun ulang hasil pengolahan Silver dan Gold, menjalankan validasi, serta menghasilkan keluaran analisis dan rekonsiliasi.

## Lisensi

Kode starter berlisensi MIT. Data mengikuti ketentuan pada `data/LISENSI.md` setelah pengunduhan, dan basis data turunan yang diterbitkan menggunakan ODbL 1.0 dengan atribusi sumber data terkait (BPS dan ILOSTAT).1.0 dengan atribusi BPS, BNPB, World Bank, WHO, dan ILO.
