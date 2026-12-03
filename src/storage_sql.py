from pathlib import Path
import duckdb


def muat_ke_sql(
    ddl_path: str = "sql/schema.sql",
    db_path: str = "data/warehouse.duckdb",
    silver_parquet: str = "data/silver/silver.parquet",
    gold_panel_parquet: str = "data/gold/panel_provinsi.parquet",
    gold_nasional_parquet: str = "data/gold/pembanding_nasional.parquet",
    gold_rekon_parquet: str = "data/gold/rekonsiliasi.parquet",
) -> None:
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(database=db_path)
    try:
        with open(ddl_path, "r", encoding="utf-8") as f:
            con.execute(f.read())

        pemetaan = {
            "silver_observasi": silver_parquet,
            "gold_panel_provinsi": gold_panel_parquet,
            "gold_pembanding_nasional": gold_nasional_parquet,
            "gold_rekonsiliasi": gold_rekon_parquet,
        }

        for tabel, path_pq in pemetaan.items():
            if not Path(path_pq).exists():
                raise FileNotFoundError(f"Berkas Parquet tidak ditemukan: {path_pq}")

            con.execute(f"DELETE FROM {tabel};")
            con.execute(f"INSERT INTO {tabel} SELECT * FROM read_parquet('{path_pq}');")

            jml_sql = con.execute(f"SELECT COUNT(*) FROM {tabel};").fetchone()[0]
            jml_pq = con.execute(f"SELECT COUNT(*) FROM read_parquet('{path_pq}');").fetchone()[0]

            assert jml_sql == jml_pq, f"Mismatch {tabel}: SQL={jml_sql}, Parquet={jml_pq}"
            print(f"[TAHAP 5 OK] {tabel}: {jml_sql} baris dimuat dan cocok dengan Parquet.")
    finally:
        con.close()


if __name__ == "__main__":
    muat_ke_sql()
