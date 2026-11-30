# Sprint Goal — Zoland R. F. (124450065)

- **Periode:** 23 Nov – 29 Nov 2026
- **Komponen:** Tabel nasional Gold & sinkronisasi SQL
- **Tugas sampingan:** Integrasi & *lineage* data
- **Cabang & Commit:** `124450065/gold-nasional-21-followup` (`0f4861e`)

## Sprint Goal

Tabel nasional Gold (`data/gold/tabel_nasional_gold.parquet` dan `data/gold/tabel_nasional_gold.csv`, 28 baris × 18 kolom) tersusun lengkap dengan kolom asal setiap angka serta jejak berkas mentah (`sumber_nilai_utama`, `kolom_asal_utama`, `sumber_nilai_pembanding`, `kolom_asal_pembanding`, `_berkas_raw_utama`, `_berkas_raw_pembanding`, dan `_berkas_raw`), selaras dengan skema DDL `sql/schema.sql`, serta dapat dijalankan penuh melalui `python pipeline.py` hingga validasi jumlah baris `MATCH` di DuckDB (`data/warehouse.duckdb`).

## Definition of Done

- [x] Tabel nasional Gold (28 baris × 18 kolom) terbentuk lengkap dengan kolom asal setiap angka dan *lineage* berkas mentah (`data/gold/tabel_nasional_gold.parquet` dan `data/gold/tabel_nasional_gold.csv`).
- [x] Skema SQL DuckDB (`sql/schema.sql`) disesuaikan menjadi 18 kolom sehingga pemuatan `gold_tabel_nasional` berjalan tanpa `BinderException`.
- [x] Alur `python pipeline.py` (`ekstraksi` → `silver` → `gold` → `validasi` → `sql`) berjalan tuntas dengan seluruh tabel berstatus `MATCH`.
- [x] Perubahan di-push ke [DW_RB_KELOMPOK-12](https://github.com/sains-data/DW_RB_KELOMPOK-12) pada cabang `124450065/gold-nasional-21-followup` (commit `0f4861e`) untuk proses PR dan pelaporan **Tiket #21** di [Data Science Workbench](https://sd.itera.ac.id/workbench/home).