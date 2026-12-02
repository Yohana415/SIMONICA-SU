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


# ==================================================
# 2. PALET WARNA & TEMA (LIGHT / DARK)
# ==================================================

THEMES = {
    "Light": {
        "overlay_rgba": "rgba(244, 247, 245, 0.60)",
        "fallback_bg": "#F4F7F5",
        "surface": "rgba(255, 253, 250, 0.88)",
        "surface_strong": "#FAFBF9",
        "surface_alt": "rgba(235, 242, 238, 0.86)",
        "text": "#1E2923",
        "text_muted": "#52635A",
        "border": "rgba(22, 75, 53, 0.14)",
        "sidebar_bg": "linear-gradient(180deg, #133E2C 0%, #1C573E 100%)",
        "sidebar_border": "rgba(255, 255, 255, 0.12)",
        "brand_bg": "linear-gradient(135deg, #E11D48 0%, #B83232 55%, #164B35 100%)",
        "header_bg": "linear-gradient(115deg, #133E2C 0%, #1F6346 60%, #9F1239 100%)",
        "welcome_bg": "linear-gradient(115deg, #9F1239 0%, #C8283E 52%, #164B35 100%)",
        "primary": "#164B35",
        "accent": "#E11D48",
        "merah": "#E11D48",
        "hijau": "#15803D",
        "plot_bg": "#FAFBF9",
        "grid": "#E2E8E4",
        "shadow": "0 8px 24px rgba(19, 62, 44, 0.08)",
        "badge_bg": "rgba(22, 75, 53, 0.10)",
        "badge_text": "#133E2C",
    },
    "Dark": {
        "overlay_rgba": "rgba(19, 26, 23, 0.60)",
        "fallback_bg": "#131A17",
        "surface": "rgba(27, 36, 32, 0.88)",
        "surface_strong": "#1B2420",
        "surface_alt": "rgba(35, 47, 42, 0.88)",
        "text": "#E6ECE8",
        "text_muted": "#9FB0A6",
        "border": "rgba(167, 243, 208, 0.14)",
        "sidebar_bg": "linear-gradient(180deg, #111815 0%, #18241F 100%)",
        "sidebar_border": "rgba(255, 255, 255, 0.09)",
        "brand_bg": "linear-gradient(135deg, #BE123C 0%, #881337 55%, #14532D 100%)",
        "header_bg": "linear-gradient(115deg, #162921 0%, #1B4332 58%, #881337 100%)",
        "welcome_bg": "linear-gradient(115deg, #881337 0%, #BE123C 52%, #1B4332 100%)",
        "primary": "#34D399",
        "accent": "#FB7185",
        "merah": "#FB7185",
        "hijau": "#34D399",
        "plot_bg": "#1B2420",
        "grid": "#2A3832",
        "shadow": "0 10px 28px rgba(0, 0, 0, 0.35)",
        "badge_bg": "rgba(52, 211, 153, 0.14)",
        "badge_text": "#6EE7B7",
    },
}

if "mode_tema" not in st.session_state:
    st.session_state["mode_tema"] = "Light"

mode_tema = st.sidebar.segmented_control(
    "Mode Tampilan",
    options=["Light", "Dark"],
    default=st.session_state["mode_tema"],
    key="tema_selector"
)
if mode_tema:
    st.session_state["mode_tema"] = mode_tema

T = THEMES[st.session_state["mode_tema"]]
MERAH = T["merah"]
HIJAU = T["hijau"]
TEKS = T["text"]


# ==================================================
# 3. BACKGROUND (TRANSPARANSI 60%)
# ==================================================

kandidat_gambar = [
    (Path(__file__).parent / "cabai_latar.png", "image/png"),
    (Path(__file__).parent / "cabai latar.jpg", "image/jpeg"),
    (Path(__file__).parent / "cabai_latar.jpg", "image/jpeg"),
]

background_css = f"background-color: {T['fallback_bg']};"

for path_gbr, mime_type in kandidat_gambar:
    if path_gbr.exists():
        with open(path_gbr, "rb") as gambar:
            encoded = base64.b64encode(gambar.read()).decode()

        background_css = f"""
            background-image:
                linear-gradient(
                    {T["overlay_rgba"]},
                    {T["overlay_rgba"]}
                ),
                url("{mime_type};base64,{encoded}");
            background-image:
                linear-gradient(
                    {T["overlay_rgba"]},
                    {T["overlay_rgba"]}
                ),
                url("data:{mime_type};base64,{encoded}");
            background-size: cover;
            background-position: center;
            background-attachment: fixed;
        """
        break


# ==================================================
# 4. DESAIN WEBSITE (MODERN + GOV-TECH + GEN Z)
# ==================================================

css = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"], .stMarkdown, p, span, div, label {{
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
}}

.stApp {{
    {background_css}
    color: {T["text"]};
}}

.block-container {{
    padding-top: 1.8rem;
    padding-bottom: 3rem;
    max-width: 1440px;
}}

/* SIDEBAR */
[data-testid="stSidebar"] {{
    background: {T["sidebar_bg"]};
    border-right: 1px solid {T["sidebar_border"]};
}}

[data-testid="stSidebar"] * {{
    color: #F1F5F2 !important;
}}

[data-testid="stSidebar"] hr {{
    border-color: rgba(255, 255, 255, 0.14);
}}

[data-testid="stSidebar"] [data-baseweb="tag"] {{
    background-color: rgba(255, 255, 255, 0.16) !important;
    border: 1px solid rgba(255, 255, 255, 0.22);
    border-radius: 999px;
}}

.brand {{
    padding: 20px 18px;
    background: {T["brand_bg"]};
    border-radius: 16px;
    margin-bottom: 16px;
    border: 1px solid rgba(255, 255, 255, 0.18);
    box-shadow: 0 10px 24px rgba(0, 0, 0, 0.22);
}}

.brand-pill {{
    display: inline-block;
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    padding: 3px 9px;
    border-radius: 999px;
    background: rgba(255, 255, 255, 0.20);
    color: #FFFDF9 !important;
    margin-bottom: 8px;
}}

.brand h2 {{
    color: #FFFDF9 !important;
    font-size: 22px;
    font-weight: 800;
    letter-spacing: -0.02em;
    margin: 0;
}}

.brand p {{
    color: rgba(255, 253, 249, 0.88) !important;
    font-size: 12.5px;
    margin: 5px 0 0;
    line-height: 1.45;
}}

.sidebar-heading {{
    color: #A7F3D0 !important;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    margin-top: 14px;
    margin-bottom: 8px;
}}

/* HEADER & HERO */
.page-header {{
    background: {T["header_bg"]};
    border-radius: 18px;
    padding: 26px 30px;
    margin-bottom: 22px;
    border: 1px solid rgba(255, 255, 255, 0.14);
    box-shadow: {T["shadow"]};
}}

.page-header h1 {{
    color: #FFFDF9 !important;
    font-size: 29px;
    font-weight: 800;
    letter-spacing: -0.025em;
    margin: 0 0 6px;
}}

.page-header p {{
    color: rgba(255, 253, 249, 0.88) !important;
    font-size: 14.5px;
    margin: 0;
    line-height: 1.6;
}}

.welcome {{
    background: {T["welcome_bg"]};
    padding: 34px 32px;
    border-radius: 20px;
    margin-bottom: 24px;
    border: 1px solid rgba(255, 255, 255, 0.16);
    box-shadow: {T["shadow"]};
}}

.welcome-tag {{
    display: inline-block;
    background: rgba(255, 253, 249, 0.18);
    color: #FFFDF9 !important;
    font-size: 11.5px;
    font-weight: 700;
    letter-spacing: 0.05em;
    text-transform: uppercase;
    padding: 5px 12px;
    border-radius: 999px;
    margin-bottom: 12px;
}}

.welcome h1 {{
    color: #FFFDF9 !important;
    font-size: 33px;
    font-weight: 800;
    letter-spacing: -0.03em;
    margin: 0 0 10px;
    line-height: 1.2;
}}

.welcome p {{
    color: rgba(255, 253, 249, 0.92) !important;
    font-size: 15.5px;
    line-height: 1.7;
    margin: 0;
    max-width: 920px;
}}

/* SECTION */
.section-title {{
    font-size: 20px;
    font-weight: 700;
    letter-spacing: -0.015em;
    color: {T["text"]};
    margin: 22px 0 4px;
}}

.section-description {{
    color: {T["text_muted"]};
    font-size: 13.5px;
    margin-bottom: 14px;
}}

/* GLASS CARDS */
.info-card, .narrative-box {{
    background: {T["surface"]};
    backdrop-filter: blur(12px);
    -webkit-backdrop-filter: blur(12px);
    border: 1px solid {T["border"]};
    border-radius: 16px;
    padding: 22px;
    box-shadow: {T["shadow"]};
    transition: transform 0.18s ease, border-color 0.18s ease;
}}

.info-card {{
    min-height: 155px;
}}

.info-card:hover {{
    transform: translateY(-2px);
    border-color: {T["primary"]};
}}

.info-card h3 {{
    color: {T["primary"]};
    font-size: 17px;
    font-weight: 700;
    letter-spacing: -0.01em;
    margin: 0 0 8px;
}}

.info-card p, .narrative-box p, .narrative-box li {{
    color: {T["text_muted"]};
    font-size: 14px;
    line-height: 1.68;
    margin: 0;
}}

.narrative-box ul {{
    margin: 0;
    padding-left: 18px;
}}

.narrative-box li {{
    margin-bottom: 6px;
}}

/* METRIC */
[data-testid="stMetric"] {{
    background: {T["surface"]};
    backdrop-filter: blur(12px);
    -webkit-backdrop-filter: blur(12px);
    border: 1px solid {T["border"]};
    border-radius: 16px;
    padding: 18px 20px;
    box-shadow: {T["shadow"]};
}}

[data-testid="stMetricLabel"] {{
    color: {T["text_muted"]} !important;
    font-weight: 600 !important;
    font-size: 12.5px !important;
    text-transform: uppercase;
    letter-spacing: 0.04em;
}}

[data-testid="stMetricValue"] {{
    color: {T["primary"]} !important;
    font-weight: 800 !important;
    letter-spacing: -0.02em;
}}

/* BUTTON & INPUT */
.stButton button, .stDownloadButton button {{
    border-radius: 12px !important;
    font-weight: 600 !important;
    min-height: 42px;
    border: 1px solid {T["border"]} !important;
    transition: all 0.15s ease;
}}

.stDownloadButton button {{
    background: {T["surface_alt"]} !important;
    color: {T["text"]} !important;
}}

/* DATAFRAME */
[data-testid="stDataFrame"] {{
    background: {T["surface_strong"]};
    border: 1px solid {T["border"]};
    border-radius: 14px;
    padding: 4px;
    box-shadow: {T["shadow"]};
}}

/* FOOTER */
.footer {{
    text-align: center;
    padding: 24px 12px;
    color: {T["text_muted"]};
    font-size: 13px;
    line-height: 1.7;
    background: {T["surface"]};
    backdrop-filter: blur(10px);
    border: 1px solid {T["border"]};
    border-radius: 16px;
    margin-top: 24px;
}}

.footer strong {{
    color: {T["primary"]};
}}

hr {{
    border-color: {T["border"]};
}}
</style>
"""

st.markdown(css, unsafe_allow_html=True)


# ==================================================
# 5. KONEKSI DATABASE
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
# 6. MEMUAT DATA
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
# 7. FUNGSI BANTUAN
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
        paper_bgcolor=T["plot_bg"],
        plot_bgcolor=T["plot_bg"],
        font=dict(
            family="Plus Jakarta Sans, sans-serif",
            color=TEKS,
            size=13
        ),
        margin=dict(t=36, b=36, l=20, r=20),
        legend=dict(
            bgcolor="rgba(0,0,0,0)",
            borderwidth=0
        )
    )
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(gridcolor=T["grid"], zeroline=False)
    return fig


def footer():
    st.markdown(
        """
        <div class="footer">
            <strong>SIMONICA-SU</strong><br>
            Sistem Monitoring Cabai Sumatera Utara<br>
            Platform Informasi Produksi dan Harga Cabai Terintegrasi
        </div>
        """,
        unsafe_allow_html=True
    )


# ==================================================
# 8. SIDEBAR
# ==================================================

with st.sidebar:
    st.markdown(
        """
        <div class="brand">
            <div class="brand-pill">Portal Data Pangan • Sumut</div>
            <h2>🌶️ SIMONICA-SU</h2>
            <p>Sistem Monitoring Cabai Sumatera Utara</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="sidebar-heading">Menu Navigasi</div>',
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
        '<div class="sidebar-heading">Filter Data</div>',
        unsafe_allow_html=True
    )

    tahun_options = sorted(df["tahun"].dropna().unique().tolist())
    kabupaten_options = sorted(df["kabupaten"].unique().tolist())
    komoditas_options = sorted(df["komoditas"].unique().tolist())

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
# 9. FILTER DATA
# ==================================================

data = df[
    df["tahun"].isin(pilih_tahun)
    & df["kabupaten"].isin(pilih_kabupaten)
    & df["komoditas"].isin(pilih_komoditas)
].copy()


# ==================================================
# 10. BERANDA
# ==================================================

if halaman == "Beranda":
    st.markdown(
        """
        <div class="welcome">
            <div class="welcome-tag">🌶️ intelijen komoditas strategis sumatera utara</div>
            <h1>Selamat Datang di SIMONICA-SU</h1>
            <p>
                Sistem Monitoring Cabai Sumatera Utara merupakan platform informasi
                yang mengintegrasikan data produksi, harga produsen, dan harga konsumen
                cabai berdasarkan kabupaten dan tahun di Sumatera Utara.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    section(
        "Tentang SIMONICA-SU",
        "Mengenal platform informasi komoditas cabai Sumatera Utara."
    )

    st.markdown(
        """
        <div class="narrative-box">
            <p>
                SIMONICA-SU dikembangkan sebagai sarana penyediaan informasi komoditas
                cabai yang terintegrasi, rapi, dan mudah diakses.
            </p>
            <br>
            <p>
                Informasi produksi dan harga merupakan aspek penting dalam memahami
                kondisi komoditas pertanian. Ketersediaan data yang konsisten membantu
                pengguna melihat perkembangan produksi sekaligus dinamika harga antarwilayah.
            </p>
            <br>
            <p>
                Melalui platform ini, pengguna dapat menelusuri dan membandingkan data
                Cabai Merah Keriting dan Cabai Rawit berdasarkan tahun serta kabupaten
                di Sumatera Utara.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    section(
        "Informasi yang Disajikan",
        "SIMONICA-SU mencakup tiga aspek utama informasi cabai."
    )

    c1, c2, c3 = st.columns(3)

    with c1:
        st.markdown(
            """
            <div class="info-card">
                <h3>🌱 Produksi Cabai</h3>
                <p>
                    Informasi jumlah produksi Cabai Merah Keriting dan Cabai Rawit
                    berdasarkan kabupaten dan tahun dalam satuan kuintal.
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )

    with c2:
        st.markdown(
            """
            <div class="info-card">
                <h3>🏷️ Harga Produsen</h3>
                <p>
                    Informasi perkembangan harga cabai pada tingkat produsen dalam
                    satuan rupiah per kilogram.
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )

    with c3:
        st.markdown(
            """
            <div class="info-card">
                <h3>🛒 Harga Konsumen</h3>
                <p>
                    Informasi perkembangan harga cabai pada tingkat konsumen dalam
                    satuan rupiah per kilogram.
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )

    section(
        "Cakupan Informasi",
        "Ruang lingkup data yang tersedia pada platform."
    )

    c1, c2 = st.columns(2)

    with c1:
        st.markdown(
            """
            <div class="info-card">
                <h3>🌾 Komoditas & Wilayah</h3>
                <p><strong>Komoditas:</strong> Cabai Merah Keriting dan Cabai Rawit.</p>
                <p style="margin-top:8px;"><strong>Wilayah:</strong> Kabupaten di Provinsi Sumatera Utara.</p>
            </div>
            """,
            unsafe_allow_html=True
        )

    with c2:
        st.markdown(
            """
            <div class="info-card">
                <h3>📊 Jenis & Penyajian Data</h3>
                <p><strong>Jenis Informasi:</strong> Produksi, harga produsen, dan harga konsumen.</p>
                <p style="margin-top:8px;"><strong>Penyajian:</strong> Grafik interaktif, metrik ringkas, tabel, dan unduhan CSV.</p>
            </div>
            """,
            unsafe_allow_html=True
        )

    section(
        "Manfaat Platform",
        "Mendukung kemudahan akses informasi pertanian."
    )

    st.markdown(
        """
        <div class="narrative-box">
            <ul>
                <li>Membantu pengguna memantau perkembangan produksi cabai secara cepat.</li>
                <li>Menyediakan gambaran perkembangan harga produsen dan konsumen.</li>
                <li>Memudahkan perbandingan informasi antar kabupaten dan tahun.</li>
                <li>Menjadi referensi data bagi mahasiswa, akademisi, petani, pelaku usaha, dan masyarakat.</li>
            </ul>
        </div>
        """,
        unsafe_allow_html=True
    )

    footer()


# ==================================================
# 11. DASHBOARD UTAMA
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
            data.groupby("komoditas", as_index=False)["produksi_kw"].sum()
        )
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
        section("Perkembangan Produksi")
        produksi_tahun = (
            data.groupby("tahun", as_index=False)["produksi_kw"].sum()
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
# 12. PRODUKSI CABAI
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
        data.groupby(["tahun", "komoditas"], as_index=False)["produksi_kw"].sum()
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
        data.groupby(["kabupaten", "komoditas"], as_index=False)["produksi_kw"].sum()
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
# 13. HARGA CABAI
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
        data.groupby(["tahun", "komoditas"], as_index=False)[kolom_harga].mean()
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
        data.groupby(["kabupaten", "komoditas"], as_index=False)[kolom_harga].mean()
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
# 14. DATA LENGKAP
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
