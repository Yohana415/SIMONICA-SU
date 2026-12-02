
import streamlit as st
import pandas as pd
import psycopg2
import plotly.express as px
import base64
from pathlib import Path


# ==================================================
# 1. KONFIGURASI
# ==================================================

st.set_page_config(
    page_title="SIMONICA-SU | Sistem Monitoring Cabai",
    page_icon="🌶️",
    layout="wide",
    initial_sidebar_state="expanded"
)

MERAH = "#B83232"
HIJAU = "#28734D"
HIJAU_TUA = "#164B35"
TEKS = "#26352E"
ABU = "#64748B"


# ==================================================
# 2. BACKGROUND
# ==================================================

gambar_path = Path(__file__).parent / "cabai_latar.png"

background_css = "background-color: #F3F6F3;"

if gambar_path.exists():
    with open(gambar_path, "rb") as gambar:
        encoded = base64.b64encode(gambar.read()).decode()

    background_css = f"""
        background-image:
        linear-gradient(
            rgba(255,255,255,0.60),
            rgba(255,255,255,0.60)
        ),
        url("data:image/png;base64,{encoded}");
        background-size: cover;
        background-position: center;
        background-attachment: fixed;
    """


# ==================================================
# 3. DESAIN WEBSITE
# ==================================================

css = """
<style>

html, body, [class*="css"] {
    font-family: Calibri, Arial, sans-serif !important;
}

.stApp {
    BACKGROUND_HERE
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1450px;
}

/* SIDEBAR */

[data-testid="stSidebar"] {
    background: #164B35;
    border-right: 1px solid #103B2A;
}

[data-testid="stSidebar"] * {
    color: white;
    font-family: Calibri, Arial, sans-serif !important;
}

[data-testid="stSidebar"] hr {
    border-color: #47745D;
}

[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p {
    color: white;
}

[data-testid="stSidebar"] [data-testid="stRadio"] label {
    color: white;
}

[data-testid="stSidebar"] input {
    color: #26352E;
}

.brand {
    padding: 22px 17px;
    background: linear-gradient(135deg, #245E43, #367B55);
    border-radius: 13px;
    margin-bottom: 20px;
}

.brand h2 {
    color: white;
    font-size: 23px;
    font-weight: bold;
    margin: 0;
}

.brand p {
    color: #DCEDE2;
    font-size: 13px;
    margin: 5px 0 0;
}

.sidebar-heading {
    color: #B8D8C5;
    font-size: 12px;
    font-weight: bold;
    letter-spacing: 1px;
    margin-top: 15px;
    margin-bottom: 10px;
}

/* HEADER */

.page-header {
    background: linear-gradient(110deg, #164B35, #28734D);
    border-radius: 14px;
    padding: 27px 30px;
    margin-bottom: 25px;
    box-shadow: 0 4px 15px rgba(0,0,0,0.08);
}

.page-header h1 {
    color: white;
    font-size: 30px;
    font-weight: bold;
    margin: 0 0 8px;
}

.page-header p {
    color: #E6F2E9;
    font-size: 15px;
    margin: 0;
    line-height: 1.6;
}

/* BERANDA */

.welcome {
    background: linear-gradient(110deg, #A92525, #CE4848);
    padding: 35px;
    border-radius: 15px;
    margin-bottom: 25px;
}

.welcome h1 {
    color: white;
    font-size: 34px;
    font-weight: bold;
    margin: 0 0 10px;
}

.welcome p {
    color: #FFF0F0;
    font-size: 16px;
    line-height: 1.7;
    margin: 0;
}

/* SECTION */

.section-title {
    font-size: 22px;
    font-weight: bold;
    color: #26352E;
    margin: 22px 0 8px;
}

.section-description {
    color: #64748B;
    font-size: 14px;
    margin-bottom: 18px;
}

/* CARD */

.info-card {
    background: rgba(255,255,255,0.96);
    border: 1px solid #E1E9E3;
    border-radius: 13px;
    padding: 22px;
    min-height: 150px;
    box-shadow: 0 3px 12px rgba(0,0,0,0.04);
}

.info-card h3 {
    color: #164B35;
    font-size: 18px;
    margin-bottom: 10px;
}

.info-card p {
    color: #52635A;
    font-size: 14px;
    line-height: 1.7;
}

/* METRIC */

[data-testid="stMetric"] {
    background: rgba(255,255,255,0.97);
    border: 1px solid #E1E9E3;
    border-radius: 12px;
    padding: 18px;
    box-shadow: 0 3px 10px rgba(0,0,0,0.03);
}

[data-testid="stMetricLabel"] {
    color: #64748B;
    font-weight: 600;
}

[data-testid="stMetricValue"] {
    color: #164B35;
    font-weight: bold;
}

/* BUTTON */

.stButton button, .stDownloadButton button {
    border-radius: 8px;
    font-weight: 600;
    min-height: 40px;
}

/* DATAFRAME */

[data-testid="stDataFrame"] {
    background: white;
    border-radius: 10px;
}

/* FOOTER */

.footer {
    text-align: center;
    padding: 25px 10px;
    color: #64748B;
    font-size: 13px;
    line-height: 1.7;
}

.footer strong {
    color: #164B35;
}

hr {
    border-color: #DDE5DE;
}

</style>
"""

css = css.replace("BACKGROUND_HERE", background_css)
st.markdown(css, unsafe_allow_html=True)


# ==================================================
# 4. KONEKSI DATABASE
# ==================================================

@st.cache_data(ttl=300)
def load_data():

    database_url = st.secrets["datacabaisumut"]["url"]

    conn = psycopg2.connect(
        database_url,
        sslmode="require",
        connect_timeout=20,
        application_name="SIMONICA_SU"
    )

    try:
        query = """
            SELECT
                kode_cabai,
                tahun,
                kabupaten,
                komoditas,
                produksi_kw,
                harga_produsen_per_kg,
                harga_konsumen_per_kg
            FROM public.cabai_pusat
            ORDER BY tahun, kabupaten, komoditas
        """

        df = pd.read_sql_query(query, conn)

    finally:
        conn.close()

    return df


# ==================================================
# 5. MEMUAT DATA
# ==================================================

try:
    df = load_data()

except Exception:
    st.error(
        "Koneksi database belum berhasil. "
        "Periksa pengaturan Secrets dan database Neon."
    )
    st.stop()

if df.empty:
    st.warning("Database belum memiliki data.")
    st.stop()

kolom_angka = [
    "tahun",
    "produksi_kw",
    "harga_produsen_per_kg",
    "harga_konsumen_per_kg"
]

for kolom in kolom_angka:
    df[kolom] = pd.to_numeric(df[kolom], errors="coerce")

df["kabupaten"] = df["kabupaten"].fillna("-").astype(str)
df["komoditas"] = df["komoditas"].fillna("-").astype(str)


# ==================================================
# 6. FUNGSI BANTUAN
# ==================================================

def rupiah(nilai):
    if pd.isna(nilai):
        return "-"

    return "Rp " + f"{nilai:,.0f}"


def angka(nilai):
    if pd.isna(nilai):
        return "-"

    return f"{nilai:,.0f}"


def header(judul, deskripsi):
    st.markdown(
        f"""
        <div class="page-header">
            <h1>{judul}</h1>
            <p>{deskripsi}</p>
        </div>
        """,
        unsafe_allow_html=True
    )


def section(judul, deskripsi=None):
    st.markdown(
        f'<div class="section-title">{judul}</div>',
        unsafe_allow_html=True
    )

    if deskripsi:
        st.markdown(
            f'<div class="section-description">{deskripsi}</div>',
            unsafe_allow_html=True
        )


def atur_grafik(fig, tinggi=400):
    fig.update_layout(
        height=tinggi,
        paper_bgcolor="white",
        plot_bgcolor="white",
        font=dict(
            family="Calibri, Arial",
            color=TEKS,
            size=13
        ),
        margin=dict(t=35, b=35, l=20, r=20)
    )

    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(gridcolor="#E9EFEB")

    return fig


def footer():
    st.markdown("""
    <hr>
    <div class="footer">
        <strong>SIMONICA-SU</strong><br>
        Sistem Monitoring Cabai Sumatera Utara<br>
        Platform Informasi Produksi dan Harga Cabai
    </div>
    """, unsafe_allow_html=True)


# ==================================================
# 7. SIDEBAR
# ==================================================

with st.sidebar:

    st.markdown("""
    <div class="brand">
        <h2>🌶️ SIMONICA-SU</h2>
        <p>Sistem Monitoring Cabai Sumatera Utara</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(
        '<div class="sidebar-heading">MENU NAVIGASI</div>',
        unsafe_allow_html=True
    )

    halaman = st.radio(
        "Pilih halaman",
        [
            "Beranda",
            "Dashboard Utama",
            "Produksi Cabai",
            "Harga Cabai",
            "Data Lengkap"
        ],
        label_visibility="collapsed"
    )

    st.divider()

    st.markdown(
        '<div class="sidebar-heading">FILTER DATA</div>',
        unsafe_allow_html=True
    )

    tahun_options = sorted(
        df["tahun"].dropna().unique().tolist()
    )

    kabupaten_options = sorted(
        df["kabupaten"].unique().tolist()
    )

    komoditas_options = sorted(
        df["komoditas"].unique().tolist()
    )

    pilih_tahun = st.multiselect(
        "Tahun",
        tahun_options,
        default=tahun_options
    )

    pilih_kabupaten = st.multiselect(
        "Kabupaten",
        kabupaten_options,
        default=kabupaten_options
    )

    pilih_komoditas = st.multiselect(
        "Komoditas",
        komoditas_options,
        default=komoditas_options
    )

    st.divider()

    st.caption("Data terintegrasi dari database SIMONICA-SU.")
    st.caption("© 2026 SIMONICA-SU")


# ==================================================
# 8. FILTER DATA
# ==================================================

data = df[
    df["tahun"].isin(pilih_tahun)
    & df["kabupaten"].isin(pilih_kabupaten)
    & df["komoditas"].isin(pilih_komoditas)
].copy()


# ==================================================
# 9. BERANDA
# ==================================================

if halaman == "Beranda":

    st.markdown("""
    <div class="welcome">
        <h1>Selamat Datang di SIMONICA-SU</h1>
        <p>
            Sistem Monitoring Cabai Sumatera Utara merupakan
            platform informasi yang mengintegrasikan data
            produksi, harga produsen, dan harga konsumen cabai
            berdasarkan kabupaten dan tahun di Sumatera Utara.
        </p>
    </div>
    """, unsafe_allow_html=True)

    section(
        "Tentang SIMONICA-SU",
        "Mengenal platform informasi komoditas cabai Sumatera Utara."
    )

    st.markdown("""
    SIMONICA-SU dikembangkan sebagai sarana penyediaan informasi
    komoditas cabai yang terintegrasi dan mudah diakses.

    Informasi produksi dan harga merupakan aspek penting dalam
    memahami kondisi komoditas pertanian. Ketersediaan informasi
    tersebut dapat membantu pengguna memperoleh gambaran mengenai
    perkembangan produksi serta dinamika harga cabai antarwilayah.

    Melalui platform ini, pengguna dapat melihat dan membandingkan
    data Cabai Merah Keriting dan Cabai Rawit berdasarkan tahun
    serta kabupaten di Sumatera Utara.
    """)

    section(
        "Informasi yang Disajikan",
        "SIMONICA-SU mencakup tiga aspek utama informasi cabai."
    )

    c1, c2, c3 = st.columns(3)

    with c1:
        st.markdown("""
        <div class="info-card">
            <h3>🌱 Produksi Cabai</h3>
            <p>
                Informasi jumlah produksi Cabai Merah Keriting
                dan Cabai Rawit berdasarkan kabupaten dan tahun,
                dalam satuan kuintal.
            </p>
        </div>
        """, unsafe_allow_html=True)

    with c2:
        st.markdown("""
        <div class="info-card">
            <h3>🏷️ Harga Produsen</h3>
            <p>
                Informasi perkembangan harga cabai pada tingkat
                produsen dalam satuan rupiah per kilogram.
            </p>
        </div>
        """, unsafe_allow_html=True)

    with c3:
        st.markdown("""
        <div class="info-card">
            <h3>🛒 Harga Konsumen</h3>
            <p>
                Informasi perkembangan harga cabai pada tingkat
                konsumen dalam satuan rupiah per kilogram.
            </p>
        </div>
        """, unsafe_allow_html=True)

    section(
        "Cakupan Informasi",
        "Ruang lingkup data yang tersedia pada platform."
    )

    c1, c2 = st.columns(2)

    with c1:
        st.markdown("""
        <div class="info-card">
            <h3>Komoditas</h3>
            <p>Cabai Merah Keriting dan Cabai Rawit.</p>
            <h3>Wilayah</h3>
            <p>Kabupaten di Provinsi Sumatera Utara.</p>
        </div>
        """, unsafe_allow_html=True)

    with c2:
        st.markdown("""
        <div class="info-card">
            <h3>Jenis Informasi</h3>
            <p>Produksi, harga produsen, dan harga konsumen.</p>
            <h3>Penyajian</h3>
            <p>Grafik, ringkasan statistik, tabel, dan unduhan data.</p>
        </div>
        """, unsafe_allow_html=True)

    section(
        "Manfaat Platform",
        "Mendukung kemudahan akses informasi pertanian."
    )

    st.markdown("""
    - Membantu pengguna memantau perkembangan produksi cabai.
    - Menyediakan gambaran perkembangan harga produsen dan konsumen.
    - Memudahkan perbandingan informasi antar kabupaten dan tahun.
    - Menjadi referensi informasi bagi mahasiswa, akademisi,
      petani, pelaku usaha, dan masyarakat.
    """)

    footer()


# ==================================================
# 10. DASHBOARD UTAMA
# ==================================================

elif halaman == "Dashboard Utama":

    header(
        "Dashboard Utama",
        "Ringkasan statistik produksi dan harga cabai Sumatera Utara."
    )

    if data.empty:
        st.warning("Tidak ada data untuk filter yang dipilih.")
        st.stop()

    total_produksi = data["produksi_kw"].sum()
    rata_produsen = data["harga_produsen_per_kg"].mean()
    rata_konsumen = data["harga_konsumen_per_kg"].mean()
    jumlah_kabupaten = data["kabupaten"].nunique()

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Produksi", f"{angka(total_produksi)} kw")
    c2.metric("Rata-rata Harga Produsen", rupiah(rata_produsen))
    c3.metric("Rata-rata Harga Konsumen", rupiah(rata_konsumen))
    c4.metric("Kabupaten Terdata", jumlah_kabupaten)

    st.divider()

    kiri, kanan = st.columns(2)

    with kiri:
        section("Produksi Berdasarkan Komoditas")

        produksi = (
            data.groupby("komoditas", as_index=False)
            ["produksi_kw"].sum()
        )

        fig = px.pie(
            produksi,
            names="komoditas",
            values="produksi_kw",
            hole=0.55,
            color_discrete_sequence=[MERAH, HIJAU]
        )

        fig = atur_grafik(fig, 350)
        st.plotly_chart(fig, use_container_width=True)

    with kanan:
        section("Perkembangan Produksi")

        produksi_tahun = (
            data.groupby("tahun", as_index=False)
            ["produksi_kw"].sum()
        )

        fig = px.bar(
            produksi_tahun,
            x="tahun",
            y="produksi_kw",
            color_discrete_sequence=[HIJAU],
            labels={
                "tahun": "Tahun",
                "produksi_kw": "Produksi (kw)"
            }
        )

        fig = atur_grafik(fig, 350)
        st.plotly_chart(fig, use_container_width=True)

    st.divider()

    section("Perbandingan Harga Cabai")

    harga = data.groupby("komoditas", as_index=False)[
        ["harga_produsen_per_kg", "harga_konsumen_per_kg"]
    ].mean()

    harga_long = harga.melt(
        id_vars="komoditas",
        var_name="jenis_harga",
        value_name="harga"
    )

    harga_long["jenis_harga"] = harga_long["jenis_harga"].map({
        "harga_produsen_per_kg": "Harga Produsen",
        "harga_konsumen_per_kg": "Harga Konsumen"
    })

    fig = px.bar(
        harga_long,
        x="komoditas",
        y="harga",
        color="jenis_harga",
        barmode="group",
        color_discrete_map={
            "Harga Produsen": HIJAU,
            "Harga Konsumen": MERAH
        },
        labels={
            "komoditas": "Komoditas",
            "harga": "Harga (Rp/kg)",
            "jenis_harga": "Jenis Harga"
        }
    )

    fig = atur_grafik(fig, 400)
    st.plotly_chart(fig, use_container_width=True)

    footer()


# ==================================================
# 11. PRODUKSI CABAI
# ==================================================

elif halaman == "Produksi Cabai":

    header(
        "Produksi Cabai",
        "Analisis perkembangan produksi berdasarkan komoditas dan wilayah."
    )

    if data.empty:
        st.warning("Tidak ada data untuk filter yang dipilih.")
        st.stop()

    total = data["produksi_kw"].sum()

    c1, c2 = st.columns(2)
    c1.metric("Total Produksi", f"{angka(total)} kw")
    c2.metric("Kabupaten Terdata", data["kabupaten"].nunique())

    st.divider()

    section("Tren Produksi Berdasarkan Tahun")

    produksi_tahun = (
        data.groupby(["tahun", "komoditas"], as_index=False)
        ["produksi_kw"].sum()
    )

    fig = px.line(
        produksi_tahun,
        x="tahun",
        y="produksi_kw",
        color="komoditas",
        markers=True,
        color_discrete_map={
            "Cabai Merah Keriting": MERAH,
            "Cabai Rawit": HIJAU
        },
        labels={
            "tahun": "Tahun",
            "produksi_kw": "Produksi (kw)",
            "komoditas": "Komoditas"
        }
    )

    fig = atur_grafik(fig, 430)
    st.plotly_chart(fig, use_container_width=True)

    st.divider()

    section("Produksi Berdasarkan Kabupaten")

    produksi_kabupaten = (
        data.groupby(["kabupaten", "komoditas"], as_index=False)
        ["produksi_kw"].sum()
    )

    fig = px.bar(
        produksi_kabupaten,
        x="kabupaten",
        y="produksi_kw",
        color="komoditas",
        barmode="group",
        color_discrete_map={
            "Cabai Merah Keriting": MERAH,
            "Cabai Rawit": HIJAU
        },
        labels={
            "kabupaten": "Kabupaten",
            "produksi_kw": "Produksi (kw)",
            "komoditas": "Komoditas"
        }
    )

    fig.update_xaxes(tickangle=-45)
    fig = atur_grafik(fig, 500)
    st.plotly_chart(fig, use_container_width=True)

    footer()


# ==================================================
# 12. HARGA CABAI
# ==================================================

elif halaman == "Harga Cabai":

    header(
        "Harga Cabai",
        "Analisis harga cabai pada tingkat produsen dan konsumen."
    )

    if data.empty:
        st.warning("Tidak ada data untuk filter yang dipilih.")
        st.stop()

    jenis_harga = st.selectbox(
        "Pilih Jenis Harga",
        ["Harga Produsen", "Harga Konsumen"]
    )

    kolom_harga = (
        "harga_produsen_per_kg"
        if jenis_harga == "Harga Produsen"
        else "harga_konsumen_per_kg"
    )

    harga_tahun = (
        data.groupby(["tahun", "komoditas"], as_index=False)
        [kolom_harga].mean()
    )

    section("Perkembangan Harga Berdasarkan Tahun")

    fig = px.line(
        harga_tahun,
        x="tahun",
        y=kolom_harga,
        color="komoditas",
        markers=True,
        color_discrete_map={
            "Cabai Merah Keriting": MERAH,
            "Cabai Rawit": HIJAU
        },
        labels={
            "tahun": "Tahun",
            kolom_harga: "Harga (Rp/kg)",
            "komoditas": "Komoditas"
        }
    )

    fig = atur_grafik(fig, 430)
    st.plotly_chart(fig, use_container_width=True)

    st.divider()

    section("Perbandingan Harga Antar Kabupaten")

    harga_kabupaten = (
        data.groupby(["kabupaten", "komoditas"], as_index=False)
        [kolom_harga].mean()
    )

    fig = px.bar(
        harga_kabupaten,
        x="kabupaten",
        y=kolom_harga,
        color="komoditas",
        barmode="group",
        color_discrete_map={
            "Cabai Merah Keriting": MERAH,
            "Cabai Rawit": HIJAU
        },
        labels={
            "kabupaten": "Kabupaten",
            kolom_harga: "Harga (Rp/kg)",
            "komoditas": "Komoditas"
        }
    )

    fig.update_xaxes(tickangle=-45)
    fig = atur_grafik(fig, 500)
    st.plotly_chart(fig, use_container_width=True)

    footer()


# ==================================================
# 13. DATA LENGKAP
# ==================================================

elif halaman == "Data Lengkap":

    header(
        "Data Lengkap",
        "Tabel informasi produksi dan harga cabai Sumatera Utara."
    )

    if data.empty:
        st.warning("Tidak ada data untuk filter yang dipilih.")
        st.stop()

    pencarian = st.text_input(
        "Cari Data",
        placeholder="Cari kode cabai, kabupaten, atau komoditas..."
    )

    tabel = data[
        [
            "kode_cabai",
            "tahun",
            "kabupaten",
            "komoditas",
            "produksi_kw",
            "harga_produsen_per_kg",
            "harga_konsumen_per_kg"
        ]
    ].copy()

    if pencarian:
        mask = tabel.astype(str).apply(
            lambda kolom: kolom.str.contains(
                pencarian,
                case=False,
                na=False
            )
        ).any(axis=1)

        tabel = tabel[mask]

    tabel.columns = [
        "Kode Cabai",
        "Tahun",
        "Kabupaten",
        "Komoditas",
        "Produksi (kw)",
        "Harga Produsen (Rp/kg)",
        "Harga Konsumen (Rp/kg)"
    ]

    st.caption(f"Jumlah data ditampilkan: {len(tabel)} baris")

    st.dataframe(
        tabel,
        use_container_width=True,
        hide_index=True
    )

    csv = tabel.to_csv(index=False).encode("utf-8-sig")

    st.download_button(
        "⬇️ Unduh Data CSV",
        data=csv,
        file_name="SIMONICA_SU_Data_Cabai.csv",
        mime="text/csv"
    )

    footer()
