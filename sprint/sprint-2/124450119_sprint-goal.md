# SPRINT GOAL & DEFINITION OF DONE (DoD) — 124450119

**Nama:** Yulia Kristine Malau (`124450119`)  
**Komponen Utama:** Validasi dan dokumentasi  
**Tugas Sampingan:** Penjaga Data & Evaluasi  
**Cabang & Repositori:** `124450119/kerja` pada [DW_RB_KELOMPOK-12](https://github.com/sains-data/DW_RB_KELOMPOK-12)

---

## 1. Sprint Goal per Siklus Pengerjaan

### Sprint 2: Validasi Aturan Gold & Rekonsiliasi, Pelaporan Metrik, & Sinkronisasi Repositori
- **Tujuan Utama (*Sprint Goal*):**
  > *"Menjalankan dan mendokumentasikan pemeriksaan validasi aturan Gold dan rekonsiliasi pada data Silver (`2265` baris × `16` kolom), merekam metrik kelulusan secara terukur ke `results/124450119/metrics.json`, menyelaraskan peran pada `README.md`, serta mengintegrasikan hasil ke cabang kerja dan `main`."*
- **Target Luaran (*Deliverables*):**
  - **Validasi Aturan (`src/validasi/__init__.py`):** Eksekusi pemeriksaan aturan pada `data/silver/silver.parquet` menggunakan `py -3.12` dengan hasil aktual `3/4` aturan lolos (`kunci_panel_unik`, `satuan_satu_per_indikator`, dan `sel_gold_punya_pasangan_silver` lolos; `rekonsiliasi_punya_kategori` gagal karena tabel rekonsiliasi belum tersedia).
  - **Metrik & Dokumentasi (`results/124450119/metrics.json`, `README.md`, `sprint/sprint-2/124450119.md`):** Pembaruan `aturan_validasi: 4` dan `aturan_lolos: 3`, pencatatan peran (`Validasi dan dokumentasi` dan `Penjaga Data & Evaluasi`), serta ringkasan capaian, pembelajaran, dan hambatan Sprint 2.
  - **Kolaborasi Git & Workbench:** Sinkronisasi cabang `124450119/kerja` via *rebase* dan *push*, *merge* ke `main` melalui PR #42, pengiriman Log Sprint 2 beserta bukti, serta pembaruan balasan dan alur kartu **#24** di Data Science Workbench sebelum batas waktu **1 Des 2026, 23.59**.

### Sprint 3: Evaluasi Ulang Aturan Gold & Rekonsiliasi, Audit Kualitas Data, & Dokumentasi Final
- **Tujuan Utama (*Sprint Goal*):**
  > *"Mengevaluasi ulang seluruh aturan validasi setelah keluaran lapisan Gold dan tabel rekonsiliasi tersedia, menjaga konsistensi kualitas serta keterlacakan data antar-lapisan, dan menuntaskan dokumentasi akhir bersama tim."*
- **Target Luaran (*Deliverables*):**
  - **Evaluasi Ulang Validasi (`src/validasi/`, `results/124450119/metrics.json`):** Menjalankan ulang pemeriksaan setelah modul Gold (`src/gold/`) dan rekonsiliasi siap, memverifikasi kelulusan aturan `rekonsiliasi_punya_kategori` serta integritas kunci, satuan, dan pasangan Silver–Gold, lalu memperbarui `metrics.json`.
  - **Penjagaan Kualitas & Evaluasi (`reports/`, `log-keputusan.csv`):** Memastikan laporan ringkasan dan catatan keputusan selaras dengan data terbaru tanpa penghapusan selisih atau pencilan yang tidak terdokumentasi.
  - **Dokumentasi Penutup:** Kelengkapan catatan sprint/laporan individu dan tim serta pembaruan status tugas di Data Science Workbench.

---

## 2. Definition of Done (DoD)

Suatu tugas, komponen, atau *pull request* dinyatakan **Selesai (*Done*)** apabila memenuhi seluruh kriteria berikut:

### 2.1 Standar Validasi & Reproduksibilitas (*Validation & Reproducibility DoD*)
- [ ] **Eksekusi Terukur:** Modul validasi dapat dijalankan ulang di lingkungan kerja (`py -3.12`) tanpa *error* sintaks maupun *import* dan menghasilkan ringkasan aturan yang konsisten.
- [ ] **Sinkronisasi Metrik:** Nilai `aturan_validasi` dan `aturan_lolos` pada `results/124450119/metrics.json` sesuai 100% dengan keluaran validasi aktual terakhir.
- [ ] **Keterlacakan Sumber (*Data Lineage*):** Setiap temuan validasi dan evaluasi merujuk jelas ke berkas/lapisan data terkait (`data/silver/silver.parquet`, berkas Gold/rekonsiliasi, serta laporan terkait).

### 2.2 Standar Kualitas & Evaluasi Data (*Data Quality & Evaluation DoD*)
- [ ] **Kejelasan Status Aturan:** Setiap aturan validasi (keunikan kunci panel, konsistensi satuan per indikator, keberadaan pasangan Silver untuk sel Gold, dan ketersediaan kategori rekonsiliasi) tercatat jelas status `LOLOS`/`GAGAL` beserta alasannya.
- [ ] **Transparansi Kendala Lapisan Berikutnya:** Jika ada aturan yang belum lulus akibat ketergantungan modul lain (seperti `src/gold/__init__.py` yang belum diimplementasikan saat Sprint 2), penyebabnya dicatat secara jujur tanpa memalsukan metrik.
- [ ] **Pelestarian Selisih & Evaluasi Objektif:** Selisih antar-sumber atau catatan anomali dievaluasi secara objektif tanpa menyembunyikan informasi penting bagi tim.

### 2.3 Standar Dokumentasi, Git & Workbench DoD (*Documentation, Git & Workbench DoD*)
- [ ] **Kelengkapan Profil & Laporan:** Peran (`Validasi dan dokumentasi` & `Penjaga Data & Evaluasi`), laporan Sprint 2, serta pembaruan dokumen terkait tersimpan rapi dalam format Markdown yang valid.
- [ ] **Alur Git Bersih:** Perubahan di-*commit* dengan pesan yang jelas ke cabang kerja (`124450119/kerja`), tersinkronisasi dengan *remote* tanpa konflik yang menggantung, dan diintegrasikan melalui PR sesuai kesepakatan tim.
- [ ] **Bukti & Kartu Workbench Terkirim:** Log Sprint 2 beserta tautan bukti (`Commit (di luar aplikasi)` / `Artefak hasil`) sudah dikirim dan status/komentar kartu terkait (seperti kartu **#24**) telah diperbarui di Data Science Workbench sebelum batas waktu **1 Des 2026, 23.59**.