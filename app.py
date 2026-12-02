import streamlit as st
import pandas as pd
import psycopg2
import plotly.express as px

# =====================================================
# 1. KONFIGURASI HALAMAN
# =====================================================

st.set_page_config(
    page_title="SIMONICA-SU | Sistem Monitoring Cabai",
    page_icon="🌶️",
    layout="wide",
    initial_sidebar_state="expanded"
)

MERAH = "#C62828"
MERAH_MUDA = "#FEF2F2"
HIJAU = "#15803D"
HIJAU_MUDA = "#F0FDF4"
TEKS_UTAMA = "#0F172A"
TEKS_MUTED = "#64748B"

MENU_LIST = [
    "Beranda",
    "Dashboard",
    "Produksi Cabai",
    "Harga Cabai",
    "Data Kabupaten",
    "Tentang"
]

if "halaman_aktif" not in st.session_state:
    st.session_state["halaman_aktif"] = "Beranda"


def pindah_halaman(nama_halaman):
    st.session_state["halaman_aktif"] = nama_halaman
    st.session_state["nav_radio"] = nama_halaman


# =====================================================
# 2. DESAIN WEBSITE MODERN
# =====================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Plus Jakarta Sans', sans-serif;
    color: #0F172A;
}

.stApp {
    background: radial-gradient(circle at top right, #FFF5F5 0%, #F8FAFC 42%, #F1F5F9 100%);
}

.block-container {
    padding-top: 1.75rem;
    padding-bottom: 3rem;
    max-width: 1480px;
}

/* Sidebar modern */
[data-testid="stSidebar"] {
    background: #FFFFFF;
    border-right: 1px solid #E2E8F0;
}

[data-testid="stSidebar"] .block-container {
    padding-top: 1.25rem;
    padding-bottom: 2rem;
}

.brand {
    background: linear-gradient(135deg, #991B1B 0%, #DC2626 100%);
    padding: 20px 18px;
    border-radius: 18px;
    color: #FFFFFF;
    margin-bottom: 18px;
    box-shadow: 0 10px 24px -10px rgba(185, 28, 28, 0.45);
}

.brand h2 {
    color: #FFFFFF;
    font-size: 21px;
    font-weight: 800;
    margin: 0;
    letter-spacing: -0.02em;
}

.brand p {
    color: #FEE2E2;
    font-size: 12px;
    margin: 4px 0 0 0;
    line-height: 1.4;
}

.sidebar-label {
    color: #64748B;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    margin-top: 14px;
    margin-bottom: 8px;
}

/* Radio menu bergaya navigasi modern */
[data-testid="stSidebar"] div[role="radiogroup"] {
    gap: 6px;
}

[data-testid="stSidebar"] div[role="radiogroup"] > label {
    background: transparent;
    border: 1px solid transparent;
    border-radius: 12px;
    padding: 9px 12px;
    margin: 0;
    transition: all 0.15s ease;
    cursor: pointer;
}

[data-testid="stSidebar"] div[role="radiogroup"] > label:hover {
    background: #F8FAFC;
    border-color: #E2E8F0;
}

[data-testid="stSidebar"] div[role="radiogroup"] > label[data-checked="true"] {
    background: #FEF2F2;
    border-color: #FECACA;
    color: #991B1B;
    font-weight: 700;
}

/* Hero banner */
.hero {
    background: linear-gradient(120deg, #991B1B 0%, #C62828 55%, #EA580C 100%);
    border-radius: 24px;
    padding: 36px 36px;
    color: #FFFFFF;
    margin-bottom: 24px;
    box-shadow: 0 18px 36px -18px rgba(153, 27, 27, 0.5);
}

.hero-tag {
    display: inline-block;
    background: rgba(255, 255, 255, 0.16);
    border: 1px solid rgba(255, 255, 255, 0.28);
    border-radius: 999px;
    padding: 6px 14px;
    font-size: 12px;
    font-weight: 600;
    margin-bottom: 14px;
}

.hero h1 {
    color: #FFFFFF;
    font-size: 34px;
    font-weight: 800;
    letter-spacing: -0.02em;
    margin: 0 0 10px 0;
}

.hero p {
    color: #FEF2F2;
    font-size: 15px;
    line-height: 1.75;
    max-width: 780px;
    margin: 0;
}

.section-heading {
    font-size: 20px;
    font-weight: 800;
    color: #0F172A;
    letter-spacing: -0.015em;
    margin-top: 8px;
    margin-bottom: 4px;
}

.section-subtitle {
    color: #64748B;
    font-size: 13.5px;
    margin-bottom: 16px;
}

/* Info card */
.info-card {
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 18px;
    padding: 22px;
    min-height: 148px;
    box-shadow: 0 4px 14px rgba(15, 23, 42, 0.03);
    transition: transform 0.15s ease, border-color 0.15s ease;
}

.info-card:hover {
    transform: translateY(-2px);
    border-color: #FCA5A5;
}

.info-card h3 {
    color: #0F172A;
    font-size: 16px;
    font-weight: 700;
    margin: 0 0 8px 0;
}

.info-card p {
    color: #475569;
    font-size: 13.5px;
    line-height: 1.65;
    margin: 0;
}

.surface-box {
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 18px;
    padding: 22px 24px;
    box-shadow: 0 4px 14px rgba(15, 23, 42, 0.03);
}

.filter-pill {
    display: inline-block;
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    color: #334155;
    border-radius: 999px;
    padding: 5px 12px;
    font-size: 12px;
    font-weight: 600;
    margin-right: 6px;
    margin-bottom: 14px;
}

/* Metric cards */
[data-testid="stMetric"] {
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-top: 3px solid #C62828;
    padding: 18px 20px;
    border-radius: 16px;
    box-shadow: 0 4px 14px rgba(15, 23, 42, 0.03);
}

[data-testid="stMetricLabel"] {
    color: #64748B;
    font-size: 12.5px;
    font-weight: 600;
}

[data-testid="stMetricValue"] {
    color: #0F172A;
    font-size: 24px;
    font-weight: 800;
}

div.stButton > button {
    border-radius: 12px;
    font-weight: 700;
    min-height: 44px;
    border: 1px solid #E2E8F0;
    transition: all 0.15s ease;
}

div.stButton > button[kind="primary"] {
    background: #C62828;
    color: #FFFFFF;
    border-color: #C62828;
}

div.stButton > button[kind="primary"]:hover {
    background: #991B1B;
    border-color: #991B1B;
}

div[data-testid="stDownloadButton"] button {
    border-radius: 12px;
    font-weight: 700;
    min-height: 42px;
}

hr {
    border-color: #E2E8F0;
    margin: 24px 0;
}

.footer {
    text-align: center;
    color: #64748B;
    font-size: 12px;
    padding: 28px 0 8px 0;
    line-height: 1.8;
}

.footer strong {
    color: #C62828;
}
</style>
""", unsafe_allow_html=True)


# =====================================================
# 3. KONEKSI DATABASE NEON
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
# 4. MEMUAT DAN MEMBERSIHKAN DATA
# =====================================================

try:
    df = load_data()
except Exception:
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

df["kabupaten"] = df["kabupaten"].fillna("-").astype(str)
df["komoditas"] = df["komoditas"].fillna("-").astype(str)
df["tahun"] = df["tahun"].astype("Int64")


# =====================================================
# 5. FUNGSI BANTUAN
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


def ringkasan_filter(pilih_tahun, pilih_kabupaten, pilih_komoditas):
    st.markdown(
        f"""
        <div>
            <span class="filter-pill">Tahun: {len(pilih_tahun)} dipilih</span>
            <span class="filter-pill">Kabupaten: {len(pilih_kabupaten)} dipilih</span>
            <span class="filter-pill">Komoditas: {len(pilih_komoditas)} dipilih</span>
        </div>
        """,
        unsafe_allow_html=True
    )


def atur_grafik(fig, tinggi=400):
    fig.update_layout(
        height=tinggi,
        paper_bgcolor="white",
        plot_bgcolor="white",
        font=dict(
            family="Plus Jakarta Sans",
            color=TEKS_UTAMA,
            size=12
        ),
        margin=dict(t=36, b=36, l=20, r=20),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0
        ),
        hovermode="closest"
    )
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(gridcolor="#F1F5F9")
    return fig


def footer():
    st.markdown("""
    <div class="footer">
        <strong>SIMONICA-SU</strong><br>
        Sistem Monitoring Cabai Sumatera Utara<br>
        Platform Informasi Produksi dan Harga Cabai
    </div>
    """, unsafe_allow_html=True)


# =====================================================
# 6. SIDEBAR DAN NAVIGASI
# =====================================================

tahun_options = sorted(df["tahun"].dropna().unique().tolist())
kabupaten_options = sorted(df["kabupaten"].unique().tolist())
komoditas_options = sorted(df["komoditas"].unique().tolist())

for key, default_val in [
    ("filter_tahun", tahun_options),
    ("filter_kabupaten", kabupaten_options),
    ("filter_komoditas", komoditas_options),
    ("nav_radio", st.session_state["halaman_aktif"]),
]:
    if key not in st.session_state:
        st.session_state[key] = default_val

with st.sidebar:
    st.markdown("""
    <div class="brand">
        <h2>🌶️ SIMONICA-SU</h2>
        <p>Sistem Monitoring Cabai Sumatera Utara</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="sidebar-label">Menu Utama</div>', unsafe_allow_html=True)

    halaman = st.radio(
        "Navigasi",
        MENU_LIST,
        key="nav_radio",
        label_visibility="collapsed"
    )
    st.session_state["halaman_aktif"] = halaman

    st.divider()

    st.markdown('<div class="sidebar-label">Filter Data</div>', unsafe_allow_html=True)

    pilih_tahun = st.multiselect(
        "Tahun",
        options=tahun_options,
        key="filter_tahun"
    )

    pilih_kabupaten = st.multiselect(
        "Kabupaten",
        options=kabupaten_options,
        key="filter_kabupaten"
    )

    pilih_komoditas = st.multiselect(
        "Komoditas",
        options=komoditas_options,
        key="filter_komoditas"
    )

    if st.button("🔄 Reset Filter", use_container_width=True):
        st.session_state["filter_tahun"] = tahun_options
        st.session_state["filter_kabupaten"] = kabupaten_options
        st.session_state["filter_komoditas"] = komoditas_options
        st.rerun()

    st.divider()
    st.caption("🌱 Data produksi dan harga komoditas cabai Sumatera Utara.")
    st.caption("SIMONICA-SU | 2026")


# =====================================================
# 7. FILTER DATA
# =====================================================

data = df[
    df["tahun"].isin(pilih_tahun)
    & df["kabupaten"].isin(pilih_kabupaten)
    & df["komoditas"].isin(pilih_komoditas)
].copy()


# =====================================================
# 8. BERANDA
# =====================================================

if halaman == "Beranda":
    st.markdown("""
    <div class="hero">
        <div class="hero-tag">🌶️ PORTAL INFORMASI KOMODITAS CABAI</div>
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
        "Mengapa SIMONICA-SU?",
        "Mendukung akses informasi pertanian yang lebih terintegrasi."
    )

    st.markdown("""
    <div class="surface-box">
        <p style="margin-bottom:10px; color:#334155; line-height:1.7;">
            SIMONICA-SU dikembangkan untuk membantu pengguna memperoleh
            gambaran mengenai kondisi produksi dan perkembangan harga
            komoditas cabai di Sumatera Utara.
        </p>
        <p style="margin:0; color:#334155; line-height:1.7;">
            Informasi tersebut dapat dimanfaatkan sebagai bahan
            pembelajaran, pemantauan kondisi pasar, serta referensi
            dalam memahami perkembangan komoditas cabai.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    st.markdown("### Jelajahi Informasi Cabai")

    col1, col2, col3 = st.columns(3)

    with col1:
        if st.button("📊 Buka Dashboard", type="primary", use_container_width=True):
            pindah_halaman("Dashboard")
            st.rerun()

    with col2:
        if st.button("🌶️ Analisis Produksi & Harga", use_container_width=True):
            pindah_halaman("Produksi Cabai")
            st.rerun()

    with col3:
        if st.button("📋 Lihat Data Kabupaten", use_container_width=True):
            pindah_halaman("Data Kabupaten")
            st.rerun()

    footer()


# =====================================================
# 9. DASHBOARD UTAMA
# =====================================================

elif halaman == "Dashboard":
    judul_halaman(
        "Dashboard Utama",
        "Ringkasan informasi produksi dan harga komoditas cabai."
    )
    ringkasan_filter(pilih_tahun, pilih_kabupaten, pilih_komoditas)

    if data.empty:
        st.warning("Tidak ada data untuk kombinasi filter tersebut.")
        st.stop()

    total_produksi = data["produksi_kw"].sum()
    rata_produsen = data["harga_produsen_per_kg"].mean()
    rata_konsumen = data["harga_konsumen_per_kg"].mean()
    jumlah_kabupaten = data["kabupaten"].nunique()

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Produksi", f"{format_angka(total_produksi)} kw")
    c2.metric("Rata-rata Harga Produsen", format_rupiah(rata_produsen))
    c3.metric("Rata-rata Harga Konsumen", format_rupiah(rata_konsumen))
    c4.metric("Kabupaten Terdata", jumlah_kabupaten)

    st.markdown("---")

    kiri, kanan = st.columns(2)

    with kiri:
        st.markdown("#### Komposisi Produksi Cabai")
        produksi = (
            data.groupby("komoditas", as_index=False)["produksi_kw"]
            .sum()
            .dropna(subset=["produksi_kw"])
        )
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
            data.groupby("tahun", as_index=False)["produksi_kw"].sum()
        )
        fig = px.bar(
            produksi_tahun,
            x="tahun",
            y="produksi_kw",
            color_discrete_sequence=[MERAH],
            labels={"tahun": "Tahun", "produksi_kw": "Produksi (kw)"}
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
# 10. PRODUKSI CABAI
# =====================================================

elif halaman == "Produksi Cabai":
    judul_halaman(
        "Analisis Produksi Cabai",
        "Pantau perkembangan produksi cabai menurut tahun, komoditas, dan kabupaten."
    )
    ringkasan_filter(pilih_tahun, pilih_kabupaten, pilih_komoditas)

    if data.empty:
        st.warning("Tidak ada data untuk kombinasi filter tersebut.")
        st.stop()

    total = data["produksi_kw"].sum()
    produksi_tahun = data.groupby(["tahun", "komoditas"], as_index=False)["produksi_kw"].sum()
    produksi_kabupaten = data.groupby(["kabupaten", "komoditas"], as_index=False)["produksi_kw"].sum()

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
# 11. HARGA CABAI
# =====================================================

elif halaman == "Harga Cabai":
    judul_halaman(
        "Analisis Harga Cabai",
        "Pantau perkembangan harga produsen dan konsumen cabai."
    )
    ringkasan_filter(pilih_tahun, pilih_kabupaten, pilih_komoditas)

    if data.empty:
        st.warning("Tidak ada data untuk kombinasi filter tersebut.")
        st.stop()

    jenis_harga = st.selectbox(
        "Pilih jenis harga",
        ["Harga Produsen", "Harga Konsumen"]
    )

    kolom_harga = (
        "harga_produsen_per_kg"
        if jenis_harga == "Harga Produsen"
        else "harga_konsumen_per_kg"
    )

    harga_tahun = data.groupby(["tahun", "komoditas"], as_index=False)[kolom_harga].mean()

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
    harga_kabupaten = data.groupby(["kabupaten", "komoditas"], as_index=False)[kolom_harga].mean()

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
# 12. DATA KABUPATEN
# =====================================================

elif halaman == "Data Kabupaten":
    judul_halaman(
        "Data Produksi dan Harga Cabai",
        "Jelajahi, cari, dan unduh data komoditas cabai Sumatera Utara."
    )
    ringkasan_filter(pilih_tahun, pilih_kabupaten, pilih_komoditas)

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
            .apply(lambda kolom: kolom.str.contains(pencarian, case=False, na=False))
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
# 13. TENTANG SIMONICA-SU
# =====================================================

elif halaman == "Tentang":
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
    <div class="surface-box">
        <p style="margin-bottom:10px; color:#334155; line-height:1.7;">
            Komoditas cabai merupakan salah satu komoditas hortikultura
            yang memiliki peran penting dalam perekonomian dan konsumsi
            masyarakat.
        </p>
        <p style="margin-bottom:10px; color:#334155; line-height:1.7;">
            Perkembangan produksi serta perubahan harga cabai perlu
            dipantau untuk memberikan gambaran kondisi komoditas
            di berbagai wilayah.
        </p>
        <p style="margin:0; color:#334155; line-height:1.7;">
            SIMONICA-SU hadir sebagai platform yang mengintegrasikan
            informasi produksi, harga produsen, dan harga konsumen
            cabai berdasarkan kabupaten dan tahun di Sumatera Utara.
        </p>
    </div>
    """, unsafe_allow_html=True)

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
    <div class="surface-box">
        <ul style="margin:0; padding-left:18px; color:#334155; line-height:1.85;">
            <li>Petani dan pelaku usaha komoditas cabai.</li>
            <li>Mahasiswa dan akademisi.</li>
            <li>Peneliti bidang pertanian dan agribisnis.</li>
            <li>Masyarakat yang membutuhkan informasi produksi dan harga cabai.</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)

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
