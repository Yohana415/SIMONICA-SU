
import streamlit as st
import pandas as pd
import psycopg2
import plotly.express as px
import base64
from pathlib import Path


# =====================================================
# 1. KONFIGURASI HALAMAN
# =====================================================

st.set_page_config(
    page_title="SIMONICA-SU | Monitoring Cabai",
    page_icon="🌶️",
    layout="wide",
    initial_sidebar_state="expanded"
)

MERAH = "#C62828"
HIJAU = "#2E7D32"
HIJAU_TUA = "#164B35"
ABU = "#64748B"

HALAMAN = [
    "Beranda",
    "Dashboard",
    "Produksi Cabai",
    "Harga Cabai",
    "Data Kabupaten",
    "Tentang SIMONICA-SU"
]


# =====================================================
# 2. MEMUAT FOTO LATAR BELAKANG
# =====================================================

lokasi_gambar = Path(__file__).parent / "cabai_latar.png"

gambar_base64 = ""

if lokasi_gambar.exists():
    with open(lokasi_gambar, "rb") as file:
        gambar_base64 = base64.b64encode(file.read()).decode()


# =====================================================
# 3. DESAIN WEBSITE
# =====================================================

css = """
<style>

@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

.stApp {
    BACKGROUND_STYLE
    background-size: cover;
    background-position: center;
    background-attachment: fixed;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1500px;
}

/* SIDEBAR */

[data-testid="stSidebar"] {
    background: #164B35;
    border-right: 1px solid #103B2A;
}

[data-testid="stSidebar"] * {
    color: #FFFFFF;
}

[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
    color: #E2F1E8;
}

[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p {
    color: #FFFFFF;
}

[data-testid="stSidebar"] [data-testid="stRadio"] label {
    color: #FFFFFF;
}

[data-testid="stSidebar"] hr {
    border-color: #47745D;
}

[data-testid="stSidebar"] input {
    color: #263238;
}

.brand {
    background: linear-gradient(135deg, #245E43, #367B55);
    padding: 22px 17px;
    border-radius: 16px;
    margin-bottom: 22px;
}

.brand h2 {
    color: white;
    font-size: 23px;
    font-weight: 800;
    margin: 0;
}

.brand p {
    color: #E2F1E8;
    font-size: 11px;
    margin: 5px 0 0 0;
}

.sidebar-label {
    color: #B7D8C3;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 1px;
    margin-top: 18px;
    margin-bottom: 8px;
}

/* HERO */

.hero {
    background: linear-gradient(115deg, #A71919, #D84343);
    border-radius: 20px;
    padding: 38px 35px;
    color: white;
    margin-bottom: 25px;
    box-shadow: 0 8px 25px rgba(120, 20, 20, 0.12);
}

.hero h1 {
    color: white;
    font-size: 36px;
    font-weight: 800;
    margin-bottom: 10px;
}

.hero p {
    color: #FFECEC;
    font-size: 15px;
    line-height: 1.8;
    max-width: 750px;
}

.hero-tag {
    display: inline-block;
    background: rgba(255,255,255,0.16);
    border: 1px solid rgba(255,255,255,0.25);
    border-radius: 30px;
    padding: 6px 13px;
    font-size: 12px;
    margin-bottom: 15px;
}

/* JUDUL DAN KARTU */

.section-heading {
    font-size: 22px;
    font-weight: 800;
    color: #263238;
    margin-top: 15px;
    margin-bottom: 5px;
}

.section-subtitle {
    color: #64748B;
    font-size: 13px;
    margin-bottom: 20px;
}

.info-card {
    background: rgba(255,255,255,0.96);
    border: 1px solid #E8ECEF;
    border-radius: 15px;
    padding: 22px;
    min-height: 145px;
    box-shadow: 0 3px 12px rgba(0,0,0,0.03);
}

.info-card h3 {
    color: #263238;
    font-size: 16px;
    margin-bottom: 10px;
}

.info-card p {
    color: #64748B;
    font-size: 13px;
    line-height: 1.7;
}

/* METRIC */

[data-testid="stMetric"] {
    background: rgba(255,255,255,0.96);
    border: 1px solid #E8ECEF;
    padding: 19px;
    border-radius: 15px;
    box-shadow: 0 3px 12px rgba(0,0,0,0.03);
}

[data-testid="stMetricLabel"] {
    color: #64748B;
    font-weight: 600;
}

[data-testid="stMetricValue"] {
    color: #263238;
    font-weight: 800;
}

/* TOMBOL */

div.stButton > button {
    border-radius: 10px;
    font-weight: 600;
    min-height: 44px;
}

div[data-testid="stDownloadButton"] button {
    border-radius: 10px;
    font-weight: 600;
}

/* KONTEN DAN FOOTER */

[data-testid="stDataFrame"] {
    background: white;
    border-radius: 12px;
}

hr {
    border-color: #E8ECEF;
}

.footer {
    text-align: center;
    color: #64748B;
    font-size: 12px;
    padding: 30px 0 10px 0;
    line-height: 1.8;
}

.footer strong {
    color: #C62828;
}

</style>
"""

if gambar_base64:
    background_style = f"""
    background-image:
        linear-gradient(
            rgba(255,255,255,0.83),
            rgba(255,255,255,0.83)
        ),
        url("data:image/png;base64,{gambar_base64}");
    """
else:
    background_style = "background-color: #F5F7FA;"

css = css.replace("BACKGROUND_STYLE", background_style)

st.markdown(css, unsafe_allow_html=True)


# =====================================================
# 4. KONEKSI DATABASE NEON
# =====================================================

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


# =====================================================
# 5. MEMUAT DAN MEMERIKSA DATA
# =====================================================

try:
    df = load_data()

except Exception as e:
    st.error(
        "Koneksi database belum berhasil. "
        "Periksa pengaturan Secrets dan database Neon."
    )
    st.stop()

if df.empty:
    st.warning("Database belum memiliki data cabai.")
    st.stop()

kolom_angka = [
    "tahun",
    "produksi_kw",
    "harga_produsen_per_kg",
    "harga_konsumen_per_kg"
]

for kolom in kolom_angka:
    df[kolom] = pd.to_numeric(df[kolom], errors="coerce")

df["tahun"] = df["tahun"].astype("Int64")
df["kabupaten"] = df["kabupaten"].fillna("-").astype(str)
df["komoditas"] = df["komoditas"].fillna("-").astype(str)


# =====================================================
# 6. FUNGSI BANTUAN
# =====================================================

def format_angka(nilai):
    if pd.isna(nilai):
        return "-"

    return f"{nilai:,.0f}".replace(",", ".")


def format_rupiah(nilai):
    if pd.isna(nilai):
        return "-"

    return "Rp " + format_angka(nilai)


def judul_halaman(judul, deskripsi):
    st.markdown(
        f"""
        <div class="section-heading">{judul}</div>
        <div class="section-subtitle">{deskripsi}</div>
        """,
        unsafe_allow_html=True
    )


def atur_grafik(fig, tinggi=400):
    fig.update_layout(
        height=tinggi,
        paper_bgcolor="white",
        plot_bgcolor="white",
        font=dict(
            family="DM Sans",
            color="#263238",
            size=12
        ),
        margin=dict(t=35, b=35, l=20, r=20),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0
        )
    )

    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(gridcolor="#EDF0F2")

    return fig


def footer():
    st.markdown("""
    <div class="footer">
        <strong>SIMONICA-SU</strong><br>
        Sistem Monitoring Cabai Sumatera Utara<br>
        Platform Informasi Produksi dan Harga Cabai
    </div>
    """, unsafe_allow_html=True)


def pindah_halaman(tujuan):
    st.session_state["nav"] = tujuan


# =====================================================
# 7. SIDEBAR DAN NAVIGASI
# =====================================================

if "nav" not in st.session_state:
    st.session_state["nav"] = "Beranda"

with st.sidebar:

    st.markdown("""
    <div class="brand">
        <h2>🌶️ SIMONICA-SU</h2>
        <p>Sistem Monitoring Cabai Sumatera Utara</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(
        '<div class="sidebar-label">MENU UTAMA</div>',
        unsafe_allow_html=True
    )

    halaman = st.radio(
        "Navigasi",
        HALAMAN,
        key="nav",
        label_visibility="collapsed"
    )

    st.divider()

    st.markdown(
        '<div class="sidebar-label">FILTER DATA</div>',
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
        options=tahun_options,
        default=tahun_options,
        key="filter_tahun"
    )

    pilih_kabupaten = st.multiselect(
        "Kabupaten",
        options=kabupaten_options,
        default=kabupaten_options,
        key="filter_kabupaten"
    )

    pilih_komoditas = st.multiselect(
        "Komoditas",
        options=komoditas_options,
        default=komoditas_options,
        key="filter_komoditas"
    )

    st.divider()

    st.caption("🌱 Informasi produksi dan harga cabai Sumatera Utara.")
    st.caption("SIMONICA-SU | 2026")


# =====================================================
# 8. FILTER DATA
# =====================================================

data = df[
    df["tahun"].isin(pilih_tahun)
    & df["kabupaten"].isin(pilih_kabupaten)
    & df["komoditas"].isin(pilih_komoditas)
].copy()


# =====================================================
# 9. BERANDA
# =====================================================

if halaman == "Beranda":

    st.markdown("""
    <div class="hero">
        <div class="hero-tag">
            🌶️ PORTAL INFORMASI KOMODITAS CABAI
        </div>

        <h1>Selamat Datang di SIMONICA-SU</h1>

        <p>
            Sistem Monitoring Cabai Sumatera Utara merupakan
            platform informasi yang mengintegrasikan data
            produksi, harga produsen, dan harga konsumen cabai
            berdasarkan kabupaten dan tahun.
        </p>
    </div>
    """, unsafe_allow_html=True)

    judul_halaman(
        "Mengenal SIMONICA-SU",
        "Satu platform untuk memperoleh informasi komoditas cabai Sumatera Utara."
    )

    c1, c2, c3 = st.columns(3)

    with c1:
        st.markdown("""
        <div class="info-card">
            <h3>🌱 Data Produksi</h3>
            <p>
                Menyajikan informasi jumlah produksi cabai
                menurut kabupaten, tahun, dan jenis komoditas.
            </p>
        </div>
        """, unsafe_allow_html=True)

    with c2:
        st.markdown("""
        <div class="info-card">
            <h3>🏷️ Harga Produsen</h3>
            <p>
                Menyediakan informasi harga cabai pada tingkat
                produsen untuk melihat perkembangan harga.
            </p>
        </div>
        """, unsafe_allow_html=True)

    with c3:
        st.markdown("""
        <div class="info-card">
            <h3>🛒 Harga Konsumen</h3>
            <p>
                Menampilkan informasi harga cabai pada tingkat
                konsumen di berbagai kabupaten.
            </p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    judul_halaman(
        "Jelajahi Informasi Cabai",
        "Pilih halaman yang ingin kamu kunjungi."
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        if st.button("📊 Dashboard Utama", use_container_width=True):
            pindah_halaman("Dashboard")
            st.rerun()

    with col2:
        if st.button("🌶️ Produksi Cabai", use_container_width=True):
            pindah_halaman("Produksi Cabai")
            st.rerun()

    with col3:
        if st.button("💰 Harga Cabai", use_container_width=True):
            pindah_halaman("Harga Cabai")
            st.rerun()

    col4, col5 = st.columns(2)

    with col4:
        if st.button("📋 Data Kabupaten", use_container_width=True):
            pindah_halaman("Data Kabupaten")
            st.rerun()

    with col5:
        if st.button("ℹ️ Tentang SIMONICA-SU", use_container_width=True):
            pindah_halaman("Tentang SIMONICA-SU")
            st.rerun()

    st.markdown("---")

    judul_halaman(
        "Mengapa SIMONICA-SU?",
        "Mendukung akses informasi pertanian yang lebih terintegrasi."
    )

    st.markdown("""
    SIMONICA-SU dikembangkan untuk membantu pengguna memperoleh
    gambaran mengenai kondisi produksi dan perkembangan harga
    komoditas cabai di Sumatera Utara.

    Informasi tersebut dapat dimanfaatkan sebagai bahan
    pembelajaran, pemantauan kondisi pasar, serta referensi
    dalam memahami perkembangan komoditas cabai.
    """)

    footer()


# =====================================================
# 10. DASHBOARD UTAMA
# =====================================================

elif halaman == "Dashboard":

    judul_halaman(
        "Dashboard Utama",
        "Ringkasan informasi produksi dan harga komoditas cabai."
    )

    if data.empty:
        st.warning("Tidak ada data untuk kombinasi filter tersebut.")
        st.stop()

    total_produksi = data["produksi_kw"].sum()
    rata_produsen = data["harga_produsen_per_kg"].mean()
    rata_konsumen = data["harga_konsumen_per_kg"].mean()
    jumlah_kabupaten = data["kabupaten"].nunique()

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Total Produksi",
        f"{format_angka(total_produksi)} kw"
    )

    c2.metric(
        "Rata-rata Harga Produsen",
        format_rupiah(rata_produsen)
    )

    c3.metric(
        "Rata-rata Harga Konsumen",
        format_rupiah(rata_konsumen)
    )

    c4.metric(
        "Kabupaten Terdata",
        jumlah_kabupaten
    )

    st.markdown("---")

    kiri, kanan = st.columns(2)

    with kiri:
        st.markdown("#### Komposisi Produksi Cabai")

        produksi = (
            data.groupby("komoditas", as_index=False)
            ["produksi_kw"].sum()
        )

        produksi = produksi.dropna(subset=["produksi_kw"])

        if not produksi.empty:
            fig = px.pie(
                produksi,
                names="komoditas",
                values="produksi_kw",
                hole=0.58,
                color_discrete_sequence=[MERAH, HIJAU]
            )

            fig = atur_grafik(fig, 350)
            st.plotly_chart(fig, use_container_width=True)

    with kanan:
        st.markdown("#### Perkembangan Produksi")

        produksi_tahun = (
            data.groupby("tahun", as_index=False)
            ["produksi_kw"].sum()
        )

        fig = px.bar(
            produksi_tahun,
            x="tahun",
            y="produksi_kw",
            color_discrete_sequence=[MERAH],
            labels={
                "tahun": "Tahun",
                "produksi_kw": "Produksi (kw)"
            }
        )

        fig = atur_grafik(fig, 350)
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")

    st.markdown("#### Perbandingan Harga Produsen dan Konsumen")

    harga = (
        data.groupby("komoditas", as_index=False)[
            ["harga_produsen_per_kg", "harga_konsumen_per_kg"]
        ].mean()
    )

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


# =====================================================
# 11. PRODUKSI CABAI
# =====================================================

elif halaman == "Produksi Cabai":

    judul_halaman(
        "Analisis Produksi Cabai",
        "Pantau perkembangan produksi menurut tahun, komoditas, dan kabupaten."
    )

    if data.empty:
        st.warning("Tidak ada data untuk kombinasi filter tersebut.")
        st.stop()

    total = data["produksi_kw"].sum()

    produksi_tahun = (
        data.groupby(["tahun", "komoditas"], as_index=False)
        ["produksi_kw"].sum()
    )

    produksi_kabupaten = (
        data.groupby(["kabupaten", "komoditas"], as_index=False)
        ["produksi_kw"].sum()
    )

    c1, c2 = st.columns(2)

    c1.metric("Total Produksi", f"{format_angka(total)} kw")
    c2.metric("Jumlah Kabupaten", data["kabupaten"].nunique())

    st.markdown("---")

    st.markdown("#### Tren Produksi Berdasarkan Tahun")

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

    st.markdown("---")

    st.markdown("#### Produksi Berdasarkan Kabupaten")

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


# =====================================================
# 12. HARGA CABAI
# =====================================================

elif halaman == "Harga Cabai":

    judul_halaman(
        "Analisis Harga Cabai",
        "Pantau perkembangan harga produsen dan konsumen cabai."
    )

    if data.empty:
        st.warning("Tidak ada data untuk kombinasi filter tersebut.")
        st.stop()

    jenis_harga = st.selectbox(
        "Pilih jenis harga",
        [
            "Harga Produsen",
            "Harga Konsumen"
        ]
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

    st.markdown("#### Tren Harga Berdasarkan Tahun")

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

    st.markdown("---")

    st.markdown("#### Perbandingan Harga Antar Kabupaten")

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


# =====================================================
# 13. DATA KABUPATEN
# =====================================================

elif halaman == "Data Kabupaten":

    judul_halaman(
        "Data Produksi dan Harga Cabai",
        "Jelajahi, cari, dan unduh data komoditas cabai Sumatera Utara."
    )

    if data.empty:
        st.warning("Tidak ada data untuk kombinasi filter tersebut.")
        st.stop()

    pencarian = st.text_input(
        "🔎 Cari kabupaten, komoditas, atau kode cabai",
        placeholder="Masukkan kata kunci..."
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
        mask = (
            tabel.astype(str)
            .apply(
                lambda kolom: kolom.str.contains(
                    pencarian,
                    case=False,
                    na=False
                )
            )
            .any(axis=1)
        )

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

    st.caption(f"Menampilkan {len(tabel)} baris data.")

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


# =====================================================
# 14. TENTANG SIMONICA-SU
# =====================================================

elif halaman == "Tentang SIMONICA-SU":

    st.markdown("""
    <div class="hero">
        <div class="hero-tag">TENTANG PLATFORM</div>
        <h1>SIMONICA-SU</h1>
        <p>
            Sistem Monitoring Cabai Sumatera Utara.
            Platform informasi untuk mendukung akses data
            produksi dan harga komoditas cabai.
        </p>
    </div>
    """, unsafe_allow_html=True)

    judul_halaman(
        "Latar Belakang",
        "Mengapa platform ini dikembangkan?"
    )

    st.markdown("""
    Komoditas cabai merupakan salah satu komoditas hortikultura
    yang memiliki peran penting dalam perekonomian dan konsumsi
    masyarakat.

    Perkembangan produksi serta perubahan harga cabai perlu
    dipantau untuk memberikan gambaran kondisi komoditas
    di berbagai wilayah.

    SIMONICA-SU hadir sebagai platform yang mengintegrasikan
    informasi produksi, harga produsen, dan harga konsumen
    cabai berdasarkan kabupaten dan tahun di Sumatera Utara.
    """)

    st.markdown("---")

    judul_halaman(
        "Tujuan Pengembangan",
        "Fokus utama SIMONICA-SU."
    )

    c1, c2 = st.columns(2)

    with c1:
        st.markdown("""
        <div class="info-card">
            <h3>📊 Integrasi Informasi</h3>
            <p>
                Menggabungkan data produksi, harga produsen,
                dan harga konsumen dalam satu platform.
            </p>
        </div>
        """, unsafe_allow_html=True)

    with c2:
        st.markdown("""
        <div class="info-card">
            <h3>🌱 Kemudahan Akses</h3>
            <p>
                Memudahkan pengguna dalam melihat,
                membandingkan, dan mengunduh informasi cabai.
            </p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    judul_halaman(
        "Sasaran Pengguna",
        "Pihak yang dapat memanfaatkan informasi dari platform ini."
    )

    st.markdown("""
    - Petani dan pelaku usaha komoditas cabai.
    - Mahasiswa dan akademisi.
    - Peneliti bidang pertanian dan agribisnis.
    - Masyarakat yang membutuhkan informasi produksi dan harga cabai.
    """)

    st.markdown("---")

    judul_halaman(
        "Cakupan Informasi",
        "Data yang disajikan dalam SIMONICA-SU."
    )

    st.markdown("""
    | Aspek | Informasi |
    |---|---|
    | Komoditas | Cabai Merah Keriting dan Cabai Rawit |
    | Produksi | Produksi dalam kuintal (kw) |
    | Harga Produsen | Harga pada tingkat produsen (Rp/kg) |
    | Harga Konsumen | Harga pada tingkat konsumen (Rp/kg) |
    | Wilayah | Kabupaten di Sumatera Utara |
    """)

    footer()
