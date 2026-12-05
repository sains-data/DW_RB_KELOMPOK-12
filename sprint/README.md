# Catatan sprint (opsional)

Log Sprint resmi ditulis di Workbench (Papan Tim). Folder ini untuk catatan kerja per sprint per anggota: `sprint/<nama-sprint>/<nim>.md`.

### Hasil Uji Pemuat pada Silver Pertama

Skrip pemuat (`src/silver_loader.py`) telah dijalankan untuk mengeksekusi DDL (`sql/schema_silver.sql`) dan memuat data Silver pertama ke dalam basis data DuckDB (`data/silver.duckdb`).

**Perintah eksekusi:**
```bash
python src/silver_loader.py
duckdb data/silver.duckdb -c "SELECT sumber, seri_kode, COUNT(*) AS jml_baris FROM silver_indikator GROUP BY 1, 2 ORDER BY 1, 2; SELECT COUNT(*) AS total_baris FROM silver_indikator;"
