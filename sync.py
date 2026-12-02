
import os
import psycopg2
from psycopg2.extras import execute_values


# ==========================================
# 1. KONFIGURASI DATABASE
# ==========================================

DBS_CMK = os.getenv("DBS_CMK")
DBS_CR = os.getenv("DBS_CR")
DBS_CABAI_SUMUT = os.getenv("DBS_CABAI_SUMUT")


# ==========================================
# 2. MENGAMBIL DATA DARI DATABASE SUMBER
# ==========================================

def ambil_data(database_url, nama_komoditas):

    if not database_url:
        raise ValueError(
            "Connection string database sumber belum tersedia."
        )

    conn = psycopg2.connect(
        database_url,
        sslmode="require",
        connect_timeout=20
    )

    try:
        with conn.cursor() as cur:

            cur.execute("""
                SELECT
                    kode_cabai,
                    tahun,
                    kabupaten,
                    produksi_kw,
                    harga_produsen_per_kg,
                    harga_konsumen_per_kg
                FROM cabai
            """)

            rows = cur.fetchall()

            # Menambahkan kolom komoditas
            data = [
                (
                    row[0],
                    row[1],
                    row[2],
                    nama_komoditas,
                    row[3],
                    row[4],
                    row[5]
                )
                for row in rows
            ]

            print(
                f"{nama_komoditas}: {len(data)} data ditemukan."
            )

            return data

    finally:
        conn.close()


# ==========================================
# 3. MENYIMPAN DATA KE DATABASE UTAMA
# ==========================================

def simpan_data(data):

    if not DBS_CABAI_SUMUT:
        raise ValueError(
            "Connection string DBS_CABAI_SUMUT belum tersedia."
        )

    conn = psycopg2.connect(
        DBS_CABAI_SUMUT,
        sslmode="require",
        connect_timeout=20
    )

    try:
        with conn:
            with conn.cursor() as cur:

                # Memastikan tabel tujuan tersedia
                cur.execute("""
                    CREATE TABLE IF NOT EXISTS cabai (
                        kode_cabai TEXT PRIMARY KEY,
                        tahun INTEGER,
                        kabupaten TEXT,
                        komoditas TEXT,
                        produksi_kw NUMERIC,
                        harga_produsen_per_kg NUMERIC,
                        harga_konsumen_per_kg NUMERIC
                    )
                """)

                # Memasukkan atau memperbarui data
                if data:

                    query = """
                        INSERT INTO cabai (
                            kode_cabai,
                            tahun,
                            kabupaten,
                            komoditas,
                            produksi_kw,
                            harga_produsen_per_kg,
                            harga_konsumen_per_kg
                        )
                        VALUES %s

                        ON CONFLICT (kode_cabai)
                        DO UPDATE SET
                            tahun = EXCLUDED.tahun,
                            kabupaten = EXCLUDED.kabupaten,
                            komoditas = EXCLUDED.komoditas,
                            produksi_kw = EXCLUDED.produksi_kw,
                            harga_produsen_per_kg =
                                EXCLUDED.harga_produsen_per_kg,
                            harga_konsumen_per_kg =
                                EXCLUDED.harga_konsumen_per_kg
                    """

                    execute_values(
                        cur,
                        query,
                        data
                    )

        print(
            f"{len(data)} data berhasil disimpan ke database utama."
        )

    finally:
        conn.close()


# ==========================================
# 4. PROSES SINKRONISASI
# ==========================================

def main():

    print("======================================")
    print("SIMONICA-SU DATABASE SYNCHRONIZATION")
    print("======================================")

    # Mengambil data cabai merah keriting
    data_cmk = ambil_data(
        DBS_CMK,
        "Cabai Merah Keriting"
    )

    # Mengambil data cabai rawit
    data_cr = ambil_data(
        DBS_CR,
        "Cabai Rawit"
    )

    # Menggabungkan kedua sumber
    seluruh_data = data_cmk + data_cr

    print("--------------------------------------")
    print(f"Total data CMK: {len(data_cmk)}")
    print(f"Total data CR: {len(data_cr)}")
    print(f"Total seluruh data: {len(seluruh_data)}")
    print("--------------------------------------")

    if not seluruh_data:
        raise ValueError(
            "Kedua database sumber tidak memiliki data."
        )

    # Menyimpan ke database utama
    simpan_data(seluruh_data)

    print("SINKRONISASI BERHASIL!")


# ==========================================
# 5. MENJALANKAN PROGRAM
# ==========================================

if __name__ == "__main__":
    main()
