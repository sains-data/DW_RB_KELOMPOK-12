# Sprint 2 (23-29 November 2026)

## Sprint Goal

Panel Gold provinsi x periode x indikator untuk seri utama `var1172` (upah per jam) dan `var2153` (proporsi
informal) terbentuk dari Silver dengan aturan sel K-018 s.d. K-020, satuan terpisah per kolom, nilai asli
tetap tersimpan, dan setiap sel Gold dapat ditelusuri ke baris Silver asalnya, sehingga Sprint 3 bisa langsung
memuat panel ke SQL, menyusun tabel nasional, dan menjalankan validasi.

## Definition of Done yang dipakai


- [x] `python pipeline.py` menulis `data/gold/panel_provinsi_sdg8.parquet` (panel panjang) dan
      `panel_provinsi_sdg8_lebar.parquet` tanpa langkah tangan; sisa `data/gold/panel.parquet` lama dihapus.
- [x] Kunci panel `(wilayah_kode, periode, seri_kode)` dan `(wilayah_kode, periode, indikator)` tidak kembar,
      dan `python -m src.gold.cek` tanpa `GAGAL`.
- [x] Satuan tidak dicampur: `upah_nominal_rp_jam` (rupiah per jam) dan `informal_persen` (persen) berada di
      kolom terpisah; nilai asli tidak diubah, `upah_riil_rp_jam`, `log_upah_nominal`, dan `log_upah_riil`
      menjadi kolom tambahan.
- [x] Setiap sel terisi menunjuk satu baris Silver (`silver_row_id`, `silver_berkas_raw`, `silver_sha256_raw`)
      dengan kunci, satuan, nilai, dan `sha256` yang cocok; sel kosong Papua tidak diimputasi
      (`status_sel = belum_disurvei`).
- [x] Indeks harga untuk upah riil dicatat sumbernya di `data/ref/ihk_tahunan.csv` dan di log keputusan.
- [x] Keputusan baru tercatat di `log-keputusan.csv` (K-021 s.d. K-024) tanpa merusak K-018 s.d. K-020.
- [x] `results/124450102/metrics.json` di-commit dengan `seri_panel` dan `baris_gold` beserta metrik Sprint 1,
      dan bukti dikirim dari Papan Tim.
