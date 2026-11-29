"""Tahap 4-6 - Reshape, integrasi, dan penyimpanan ke Gold. Milik tim."""
from pathlib import Path
import numpy as np
import pandas as pd

from src.gold.panel import bangun_panel, bentuk_lebar
from src.gold.tabel_nasional import bangun_tabel_nasional_gold

DIR_GOLD = Path("data/gold")


def _bangun_panel_sql(silver: pd.DataFrame) -> pd.DataFrame:
    """Bentuk panel Gold 18 kolom sesuai DDL gold_panel di sql/schema.sql."""
    df = silver[
        (silver["sumber"] == "bps")
        & (silver["_berkas_raw"].str.endswith(".csv"))
        & (silver["rincian"] == "total")
        & (silver["jenis_periode"] == "tahun")
        & (silver["seri_kode"].isin(["var1172", "var2153"]))
    ].copy()
    df = df.drop_duplicates(subset=["sumber", "seri_kode", "wilayah_kode", "periode", "rincian", "_berkas_raw"])

    # Ambil nilai upah riil dari panel_provinsi_sdg8 jika tersedia
    p_sdg8_path = DIR_GOLD / "panel_provinsi_sdg8.parquet"
    if p_sdg8_path.exists():
        p8 = pd.read_parquet(p_sdg8_path)[["wilayah_kode", "periode", "seri_kode", "upah_riil_rp_jam"]]
        df = df.merge(p8, on=["wilayah_kode", "periode", "seri_kode"], how="left")
        df["upah_riil"] = df["upah_riil_rp_jam"]
        df = df.drop(columns=["upah_riil_rp_jam"])
    else:
        df["upah_riil"] = np.where(df["seri_kode"] == "var1172", df["nilai"], np.nan)

    df["log_upah"] = np.where(
        (df["seri_kode"] == "var1172") & (df["nilai"] > 0),
        np.log(df["nilai"].where(df["nilai"] > 0)),
        np.nan,
    )
    kolom = [
        "sumber", "seri_kode", "wilayah_kode", "nama_wilayah", "periode", "jenis_periode",
        "rincian", "nilai", "satuan", "_berkas_raw", "_sha256_raw", "outlier_ekstrem",
        "status_obs", "dim_sex", "dim_ocu", "dim_eco", "upah_riil", "log_upah",
    ]
    return df[kolom].sort_values(["seri_kode", "wilayah_kode", "periode"]).reset_index(drop=True)


def _bangun_rekonsiliasi(tabel_nasional: pd.DataFrame) -> pd.DataFrame:
    """Turunkan tabel rekonsiliasi 11 kolom dari tabel_nasional_gold sesuai DDL gold_rekonsiliasi."""
    df = pd.DataFrame({
        "periode": tabel_nasional["periode"].astype("int64"),
        "seri_utama": tabel_nasional["seri_utama"],
        "nilai_seri_utama": tabel_nasional["nilai_utama"],
        "satuan_utama": tabel_nasional["satuan_utama"],
        "seri_pembanding": tabel_nasional["seri_pembanding"],
        "nilai_pembanding": tabel_nasional["nilai_pembanding"],
        "satuan_pembanding": tabel_nasional["satuan_pembanding"],
        "selisih": tabel_nasional["selisih_nilai"],
        "kategori_penjelasan": np.where(
            tabel_nasional["seri_utama"] == "var1172",
            "metode & vintage",
            "cakupan & definisi",
        ),
        "bukti_penjelasan": tabel_nasional["catatan_padanan"],
        "_berkas_raw": tabel_nasional["_berkas_raw_utama"],
    })
    return df.sort_values(["seri_utama", "periode"]).reset_index(drop=True)


def jalankan(silver=None):
    """Bangun seluruh artefak Gold dan simpan ke data/gold/."""
    DIR_GOLD.mkdir(parents=True, exist_ok=True)
    if silver is None:
        silver = pd.read_parquet("data/silver/silver.parquet")

    # 1. Panel provinsi SDG 8 (panjang & lebar)
    panel_sdg8, _, _ = bangun_panel(silver)
    panel_sdg8_lebar = bentuk_lebar(panel_sdg8)
    panel_sdg8.to_parquet(DIR_GOLD / "panel_provinsi_sdg8.parquet", index=False)
    panel_sdg8_lebar.to_parquet(DIR_GOLD / "panel_provinsi_sdg8_lebar.parquet", index=False)

    # 2. Tabel nasional & rekonsiliasi nasional
    tabel_nasional = bangun_tabel_nasional_gold()
    rekon = _bangun_rekonsiliasi(tabel_nasional)
    rekon.to_parquet(DIR_GOLD / "rekonsiliasi_nasional.parquet", index=False)
    rekon.to_csv(DIR_GOLD / "rekonsiliasi_nasional.csv", index=False)
    rekon.to_parquet(DIR_GOLD / "rekonsiliasi.parquet", index=False)

    # 3. Panel Gold untuk tabel SQL gold_panel
    panel_sql = _bangun_panel_sql(silver)
    panel_sql.to_parquet(DIR_GOLD / "panel.parquet", index=False)
    panel_sdg8_lebar.to_parquet(DIR_GOLD / "panel_lebar.parquet", index=False)

    return {
        "panel_provinsi_sdg8": panel_sdg8,
        "panel": panel_sql,
        "tabel_nasional_gold": tabel_nasional,
        "rekonsiliasi_nasional": rekon,
    }
