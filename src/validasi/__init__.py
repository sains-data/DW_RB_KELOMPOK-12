from __future__ import annotations

"""Tahap 8 — Validasi dan dokumentasi (pertemuan XIV–XV). Milik tim."""

from typing import Any
import pandas as pd


def _ambil_tabel_gold(gold: Any) -> tuple[pd.DataFrame, pd.DataFrame | None]:
    """Ambil tabel utama panel Gold dan tabel rekonsiliasi jika tersedia."""
    if isinstance(gold, dict):
        rekonsiliasi = None
        for nama, df in gold.items():
            if "rekonsiliasi" in str(nama).lower() and isinstance(df, pd.DataFrame):
                rekonsiliasi = df
                break

        panel = None
        for nama, df in gold.items():
            if "rekonsiliasi" not in str(nama).lower() and isinstance(df, pd.DataFrame):
                panel = df
                break

        if panel is None and gold:
            panel = next(iter(gold.values()))
        return panel, rekonsiliasi

    return gold, None


def jalankan(silver: pd.DataFrame, gold: Any) -> dict[str, Any]:
    panel_gold, rekonsiliasi = _ambil_tabel_gold(gold)

    hasil_aturan: list[dict[str, Any]] = []

    # 1. Kunci panel unik pada Gold
    kunci_panel = [
        k for k in ["seri_kode", "wilayah_kode", "periode", "rincian"]
        if isinstance(panel_gold, pd.DataFrame) and k in panel_gold.columns
    ]
    if isinstance(panel_gold, pd.DataFrame) and kunci_panel:
        jumlah_duplikat = int(panel_gold.duplicated(subset=kunci_panel).sum())
        lolos_1 = jumlah_duplikat == 0
        detail_1 = f"duplikat={jumlah_duplikat} pada kunci {kunci_panel}"
    else:
        lolos_1 = False
        detail_1 = "tabel Gold atau kolom kunci panel tidak ditemukan"
    hasil_aturan.append({"aturan": "kunci_panel_unik", "lolos": lolos_1, "detail": detail_1})

    # 2. Satuan satu per indikator (cek di Gold jika ada kolom 'satuan', fallback ke Silver)
    sumber_satuan = (
        panel_gold
        if isinstance(panel_gold, pd.DataFrame)
        and {"seri_kode", "satuan"}.issubset(panel_gold.columns)
        else silver
    )
    if isinstance(sumber_satuan, pd.DataFrame) and {"seri_kode", "satuan"}.issubset(sumber_satuan.columns):
        counts_satuan = sumber_satuan.groupby("seri_kode")["satuan"].nunique(dropna=False)
        seri_bermasalah = counts_satuan[counts_satuan != 1].index.tolist()
        lolos_2 = len(seri_bermasalah) == 0
        detail_2 = f"seri_tidak_konsisten={seri_bermasalah}"
    else:
        lolos_2 = False
        detail_2 = "kolom 'seri_kode' atau 'satuan' tidak tersedia"
    hasil_aturan.append({"aturan": "satuan_satu_per_indikator", "lolos": lolos_2, "detail": detail_2})

    # 3. Setiap sel Gold punya pasangan di Silver
    kunci_pasangan = [
        k for k in ["seri_kode", "wilayah_kode", "periode", "rincian"]
        if isinstance(panel_gold, pd.DataFrame)
        and isinstance(silver, pd.DataFrame)
        and k in panel_gold.columns
        and k in silver.columns
    ]
    if isinstance(panel_gold, pd.DataFrame) and isinstance(silver, pd.DataFrame) and kunci_pasangan:
        kunci_silver = silver[kunci_pasangan].drop_duplicates().copy()
        kunci_silver["_ada_di_silver"] = True
        cek_gabung = panel_gold[kunci_pasangan].merge(kunci_silver, on=kunci_pasangan, how="left")
        jumlah_tanpa_pasangan = int(cek_gabung["_ada_di_silver"].isna().sum())
        lolos_3 = jumlah_tanpa_pasangan == 0
        detail_3 = f"baris_gold_tanpa_pasangan_silver={jumlah_tanpa_pasangan}"
    else:
        lolos_3 = False
        detail_3 = "kolom kunci untuk mencocokkan Gold dan Silver tidak lengkap"
    hasil_aturan.append({"aturan": "sel_gold_punya_pasangan_silver", "lolos": lolos_3, "detail": detail_3})

    # 4. Setiap baris rekonsiliasi berpasangan punya kategori
    if isinstance(rekonsiliasi, pd.DataFrame) and not rekonsiliasi.empty:
        if "kategori" in rekonsiliasi.columns:
            kategori_kosong = rekonsiliasi["kategori"].isna() | (
                rekonsiliasi["kategori"].astype(str).str.strip().isin(["", "nan", "None"])
            )
            jumlah_tanpa_kategori = int(kategori_kosong.sum())
            lolos_4 = jumlah_tanpa_kategori == 0
            detail_4 = f"baris_rekonsiliasi_tanpa_kategori={jumlah_tanpa_kategori}"
        else:
            lolos_4 = False
            detail_4 = "kolom 'kategori' tidak ada pada tabel rekonsiliasi"
    else:
        lolos_4 = False
        detail_4 = "tabel rekonsiliasi kosong atau belum tersedia"
    hasil_aturan.append({"aturan": "rekonsiliasi_punya_kategori", "lolos": lolos_4, "detail": detail_4})

    aturan_validasi = len(hasil_aturan)
    aturan_lolos = sum(1 for item in hasil_aturan if item["lolos"])

    print("\n=== Hasil Validasi Gold & Rekonsiliasi ===")
    for item in hasil_aturan:
        status_teks = "LOLOS" if item["lolos"] else "GAGAL"
        print(f"- {item['aturan']}: {status_teks} ({item['detail']})")
    print(f"Ringkasan -> aturan_validasi: {aturan_validasi}, aturan_lolos: {aturan_lolos}")

    return {
        "aturan_validasi": aturan_validasi,
        "aturan_lolos": aturan_lolos,
        "rincian": hasil_aturan,
    }
