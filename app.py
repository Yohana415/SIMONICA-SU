import urllib.parse
import streamlit as st
import pandas as pd
import psycopg2
import plotly.express as px

# =====================================================
# 1. KONFIGURASI HALAMAN & ASET GITHUB
# =====================================================

st.set_page_config(
    page_title="SIMONICA-SU | Sistem Monitoring Cabai Sumatera Utara",
    page_icon="🌶️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Ganti sesuai repositori GitHub kamu jika perlu
GITHUB_USER = "USERNAME_GITHUB_KAMU"
GITHUB_REPO = "SIMONICA-SU"
GITHUB_BRANCH = "main"
NAMA_FILE_GAMBAR = "cabai latar.png"

# URL raw gambar di GitHub (otomatis di-encode untuk spasi pada nama file)
URL_LATAR_CABAI = (
    f"https://raw.githubusercontent.com/{GITHUB_USER}/{GITHUB_REPO}/"
    f"{GITHUB_BRANCH}/{urllib.parse.quote(NAMA_FILE_GAMBAR)}"
)

# Palet tema Cabai Merah Keriting & Cabai Rawit
CABAI_MERAH = "#DC2626"
CABAI_MERAH_GELAP = "#7F1D1D"
CABAI_ORANYE = "#EA580C"
RAWIT_HIJAU = "#16A34A"
TEKS_GELAP = "#111827"
TEKS_REDUP = "#4B5563"

MENU_LIST = [
    "Beranda",
    "Dashboard",
    "Produksi Cabai",
    "Harga Cabai",
    "Data Kabupaten",
    "Tentang"
]

# Baca parameter query (?halaman=Dashboard) jika dibuka dari tautan share
query_params = st.query_params
halaman_awal = query_params.get("halaman", "Beranda")
if halaman_awal not in MENU_LIST:
    halaman_awal = "Beranda"

if "halaman_aktif" not in st.session_state:
    st.session_state["halaman_aktif"] = halaman_awal


def pindah_halaman(nama_halaman):
    st.session_state["halaman_aktif"] = nama_halaman
    st.session_state["nav_radio"] = nama_halaman
    st.query_params["halaman"] = nama_halaman


# =====================================================
# 2. DESAIN TEMA CABAI & LATAR FOTO GITHUB
# =====================================================

st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=Syne:wght@700;800&display=swap');

/* Hindari menimpa font ikon Streamlit agar teks keyboard_double_arrow_right tidak muncul */
html, body, p, h1, h2, h3, h4, h5, h6, label, input, textarea, select, button, .stMarkdown {{
    font-family: 'Plus Jakarta Sans', sans-serif;
}}

/* Sembunyikan teks mentah ligature ikon bila gagal dirender sebagai ikon */
[data-testid="stIconMaterial"],
[data-testid="stSidebarCollapseButton"] span,
[data-testid="collapsedControl"] span {{
    font-size: 0 !important;
}}

[data-testid="stSidebarCollapseButton"]::after,
[data-testid="collapsedControl"]::after {{
    content: "☰";
    font-size: 18px;
    line-height: 1;
}}

/* Latar belakang foto cabai latar.png dari GitHub + lapisan pencahayaan */
.stApp {{
    background-image:
        linear-gradient(180deg, rgba(255, 248, 246, 0.78) 0%, rgba(255, 251, 250, 0.84) 55%, rgba(254, 242, 242, 0.90) 100%),
        url("{URL_LATAR_CABAI}");
    background-size: cover;
    background-position: center center;
    background-attachment: fixed;
    background-repeat: no-repeat;
}}

.block-container {{
    padding-top: 1.5rem;
    padding-bottom: 3rem;
    max-width: 1480px;
}}

/* Sidebar bertema cabai */
[data-testid="stSidebar"] {{
    background: linear-gradient(180deg, rgba(255, 255, 255, 0.94) 0%, rgba(255, 245, 245, 0.96) 100%);
    backdrop-filter: blur(14px);
    border-right: 1px solid rgba(220, 38, 38, 0.16);
}}

[data-testid="stSidebar"] .block-container {{
    padding-top: 1.25rem;
    padding-bottom: 2rem;
}}

.brand-cabai {{
    background:
        radial-gradient(circle at top right, rgba(250, 204, 21, 0.28), transparent 45%),
        linear-gradient(135deg, #7F1D1D 0%, #DC2626 58%, #EA580C 100%);
    padding: 20px 18px;
    border-radius: 20px;
    color: #FFFFFF;
    margin-bottom: 16px;
    box-shadow: 0 14px 28px -12px rgba(153, 27, 27, 0.55);
    border: 1px solid rgba(255, 255, 255, 0.22);
}}

.brand-cabai h2 {{
    font-family: 'Syne', 'Plus Jakarta Sans', sans-serif;
    color: #FFFFFF;
    font-size: 22px;
    font-weight: 800;
    margin: 0;
    letter-spacing: 0.02em;
}}

.brand-cabai p {{
    color: #FEF2F2;
    font-size: 12px;
    margin: 5px 0 0 0;
    line-height: 1.45;
}}

.sidebar-label {{
    color: #991B1B;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 0.09em;
    text-transform: uppercase;
    margin-top: 12px;
    margin-bottom: 8px;
}}

/* Menu navigasi radio */
[data-testid="stSidebar"] div[role="radiogroup"] {{
    gap: 6px;
}}

[data-testid="stSidebar"] div[role="radiogroup"] > label {{
    background: rgba(255, 255, 255, 0.72);
    border: 1px solid rgba(226, 232, 240, 0.9);
    border-radius: 12px;
    padding: 9px 12px;
    margin: 0;
    transition: all 0.16s ease;
    cursor: pointer;
}}

[data-testid="stSidebar"] div[role="radiogroup"] > label:hover {{
    background: #FEF2F2;
    border-color: #FCA5A5;
    transform: translateX(2px);
}}

[data-testid="stSidebar"] div[role="radiogroup"] > label[data-checked="true"] {{
    background: linear-gradient(90deg, #DC2626 0%, #EA580C 100%);
    border-color: transparent;
    color: #FFFFFF !important;
    font-weight: 700;
    box-shadow: 0 8px 18px -8px rgba(220, 38, 38, 0.6);
}}

[data-testid="stSidebar"] div[role="radiogroup"] > label[data-checked="true"] p {{
    color: #FFFFFF !important;
    font-weight: 700;
}}

/* Hero banner tema cabai */
.hero-cabai {{
    background:
        radial-gradient(circle at 88% 20%, rgba(253, 224, 71, 0.25), transparent 36%),
        linear-gradient(125deg, #691414 0%, #B91C1C 48%, #EA580C 100%);
    border-radius: 26px;
    padding: 38px 38px;
    color: #FFFFFF;
    margin-bottom: 24px;
    box-shadow: 0 22px 44px -18px rgba(127, 29, 29, 0.6);
    border: 1px solid rgba(255, 255, 255, 0.22);
}}

.hero-tag {{
    display: inline-block;
    background: rgba(255, 255, 255, 0.16);
    backdrop-filter: blur(8px);
    border: 1px solid rgba(255, 255, 255, 0.3);
    border-radius: 999px;
    padding: 6px 15px;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 0.03em;
    margin-bottom: 14px;
}}

.hero-cabai h1 {{
    font-family: 'Syne', 'Plus Jakarta Sans', sans-serif;
    color: #FFFFFF;
    font-size: 36px;
    font-weight: 800;
    letter-spacing: -0.02em;
    margin: 0 0 12px 0;
    line-height: 1.15;
}}

.hero-cabai p {{
    color: #FFF7ED;
    font-size: 15px;
    line-height: 1.78;
    max-width: 800px;
    margin: 0;
}}

.section-heading {{
    font-family: 'Syne', 'Plus Jakarta Sans', sans-serif;
    font-size: 21px;
    font-weight: 800;
    color: #111827;
    margin-top: 6px;
    margin-bottom: 4px;
}}

.section-subtitle {{
    color: #4B5563;
    font-size: 13.5px;
    margin-bottom: 16px;
    font-weight: 500;
}}

/* Kartu fitur & permukaan kaca */
.info-card {{
    background: rgba(255, 255, 255, 0.88);
    backdrop-filter: blur(12px);
    border: 1px solid rgba(220, 38, 38, 0.16);
    border-top: 4px solid #DC2626;
    border-radius: 20px;
    padding: 22px;
    min-height: 152px;
    box-shadow: 0 10px 26px -14px rgba(17, 24, 39, 0.18);
    transition: transform 0.18s ease, box-shadow 0.18s ease;
}}

.info-card:hover {{
    transform: translateY(-3px);
    box-shadow: 0 16px 32px -14px rgba(220, 38, 38, 0.28);
}}

.info-card h3 {{
    color: #111827;
    font-size: 16.5px;
    font-weight: 800;
    margin: 0 0 8px 0;
}}

.info-card p {{
    color: #374151;
    font-size: 13.5px;
    line-height: 1.65;
    margin: 0;
}}

.surface-box {{
    background: rgba(255, 255, 255, 0.88);
    backdrop-filter: blur(12px);
    border: 1px solid rgba(220, 38, 38, 0.14);
    border-radius: 20px;
    padding: 22px 26px;
    box-shadow: 0 10px 26px -14px rgba(17, 24, 39, 0.14);
}}

.filter-pill {{
    display: inline-block;
    background: rgba(255, 255, 255, 0.9);
    border: 1px solid #FCA5A5;
    color: #991B1B;
    border-radius: 999px;
    padding: 5px 13px;
    font-size: 12px;
    font-weight: 700;
    margin-right: 6px;
    margin-bottom: 14px;
}}

/* Kartu metrik */
[data-testid="stMetric"] {{
    background: rgba(255, 255, 255, 0.9);
    backdrop-filter: blur(12px);
    border: 1px solid rgba(220, 38, 38, 0.16);
    border-top: 4px solid #DC2626;
    padding: 18px 20px;
    border-radius: 18px;
    box-shadow: 0 10px 24px -14px rgba(17, 24, 39, 0.16);
}}

[data-testid="stMetricLabel"] {{
    color: #4B5563;
    font-size: 12.5px;
    font-weight: 700;
}}

[data-testid="stMetricValue"] {{
    color: #111827;
    font-size: 24px;
    font-weight: 800;
}}

div.stButton > button {{
    border-radius: 12px;
    font-weight: 700;
    min-height: 44px;
    background: rgba(255, 255, 255, 0.92);
    color: #111827;
    border: 1px solid #E5E7EB;
    transition: all 0.16s ease;
}}

div.stButton > button:hover {{
    border-color: #DC2626;
    color: #DC2626;
}}

div.stButton > button[kind="primary"] {{
    background: linear-gradient(135deg, #B91C1C 0%, #EA580C 100%);
    color: #FFFFFF;
    border: none;
    box-shadow: 0 10px 20px -10px rgba(220, 38, 38, 0.65);
}}

div.stButton > button[kind="primary"]:hover {{
    color: #FFFFFF;
    filter: brightness(1.05);
}}

.share-bar {{
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    margin-top: 8px;
}}

.share-btn {{
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 7px 12px;
    border-radius: 10px;
    font-size: 12px;
    font-weight: 700;
    text-decoration: none !important;
    border: 1px solid transparent;
    transition: transform 0.15s ease;
}}

.share-btn:hover {{
    transform: translateY(-1px);
}}

.share-wa {{
    background: #DCFCE7;
    color: #166534 !important;
    border-color: #86EFAC;
}}

.share-x {{
    background: #F3F4F6;
    color: #111827 !important;
    border-color: #D1D5DB;
}}

.share-fb {{
    background: #DBEAFE;
    color: #1E40AF !important;
    border-color: #93C5FD;
}}

hr {{
    border-color: rgba(220, 38, 38, 0.15);
    margin: 22px 0;
}}

.footer-cabai {{
    text-align: center;
    background: rgba(255, 255, 255, 0.84);
    backdrop-filter: blur(10px);
    border: 1px solid rgba(220, 38, 38, 0.14);
    border-radius: 18px;
    color: #4B5563;
    font-size: 12px;
    padding: 20px 16px;
    margin-top: 28px;
    line-height: 1.8;
}}

.footer-cabai strong {{
    color: #DC2626;
}}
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
# 5. FUNGSI BANTUAN & SHARE LINK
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
            <span class="filter-pill">📅 Tahun: {len(pilih_tahun)}</span>
            <span class="filter-pill">📍 Kabupaten: {len(pilih_kabupaten)}</span>
            <span class="filter-pill">🌶️ Komoditas: {len(pilih_komoditas)}</span>
        </div>
        """,
        unsafe_allow_html=True
    )


def atur_grafik(fig, tinggi=400):
    fig.update_layout(
        height=tinggi,
        paper_bgcolor="rgba(255,255,255,0.92)",
        plot_bgcolor="rgba(255,255,255,0.92)",
        font=dict(
            family="Plus Jakarta Sans",
            color=TEKS_GELAP,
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
    fig.update_yaxes(gridcolor="#F3F4F6")
    return fig


def panel_bagikan(halaman_saat_ini, base_url=""):
    encoded_page = urllib.parse.quote(halaman_saat_ini)
    share_url = f"{base_url}?halaman={encoded_page}" if base_url else f"?halaman={encoded_page}"
    teks_bagikan = urllib.parse.quote(
        f"Pantau data produksi dan harga cabai Sumatera Utara ({halaman_saat_ini}) di SIMONICA-SU!"
    )
    wa_link = f"https://wa.me/?text={teks_bagikan}%20{urllib.parse.quote(share_url)}"
    x_link = f"https://twitter.com/intent/tweet?text={teks_bagikan}&url={urllib.parse.quote(share_url)}"
    fb_link = f"https://www.facebook.com/sharer/sharer.php?u={urllib.parse.quote(share_url)}"

    st.markdown(f"""
    <div class="share-bar">
        <a class="share-btn share-wa" href="{wa_link}" target="_blank">💬 WhatsApp</a>
        <a class="share-btn share-x" href="{x_link}" target="_blank">𝕏 Bagikan</a>
        <a class="share-btn share-fb" href="{fb_link}" target="_blank">📘 Facebook</a>
    </div>
    """, unsafe_allow_html=True)

    st.code(share_url, language=None)


def footer():
    st.markdown("""
    <div class="footer-cabai">
        <strong>🌶️ SIMONICA-SU</strong> — Sistem Monitoring Cabai Sumatera Utara<br>
        Integrasi Data Produksi, Harga Produsen, & Harga Konsumen per Kabupaten
    </div>
    """, unsafe_allow_html=True)


# =====================================================
# 6. SIDEBAR, FILTER, DAN FITUR SHARE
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
    <div class="brand-cabai">
        <h2>🌶️ SIMONICA-SU</h2>
        <p>Sistem Monitoring Cabai Sumatera Utara</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="sidebar-label">Navigasi Halaman</div>', unsafe_allow_html=True)

    halaman = st.radio(
        "Navigasi",
        MENU_LIST,
        key="nav_radio",
        label_visibility="collapsed"
    )
    st.session_state["halaman_aktif"] = halaman
    st.query_params["halaman"] = halaman

    st.divider()

    st.markdown('<div class="sidebar-label">Filter Data Cabai</div>', unsafe_allow_html=True)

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

    if st.button("🔄 Reset Semua Filter", use_container_width=True):
        st.session_state["filter_tahun"] = tahun_options
        st.session_state["filter_kabupaten"] = kabupaten_options
        st.session_state["filter_komoditas"] = komoditas_options
        st.rerun()

    st.divider()

    st.markdown('<div class="sidebar-label">Bagikan Halaman</div>', unsafe_allow_html=True)
    url_publik = st.text_input(
        "URL Aplikasi (opsional untuk link penuh)",
        placeholder="https://simonica-su.streamlit.app",
        label_visibility="collapsed"
    )
    panel_bagikan(halaman, url_publik.strip())

    st.divider()
    st.caption("🌶️ Data komoditas cabai Sumatera Utara • SIMONICA-SU 2026")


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
    <div class="hero-cabai">
        <div class="hero-tag">🌶️ PORTAL DATA CABAI SUMATERA UTARA</div>
        <h1>Pantau Produksi & Harga Cabai Lebih Cepat</h1>
        <p>
            SIMONICA-SU mengintegrasikan data produksi tahunan, harga tingkat
            produsen, dan harga tingkat konsumen komoditas cabai di berbagai
            kabupaten Sumatera Utara dalam satu tampilan interaktif.
        </p>
    </div>
    """, unsafe_allow_html=True)

    judul_halaman(
        "Fokus Informasi SIMONICA-SU",
        "Dirancang untuk memantau dinamika komoditas cabai secara jelas dan terukur."
    )

    c1, c2, c3 = st.columns(3)

    with c1:
        st.markdown("""
        <div class="info-card">
            <h3>🌱 Produksi per Kabupaten</h3>
            <p>
                Menampilkan volume produksi cabai (kw) lintas tahun dan
                wilayah kabupaten untuk melihat sentra utama.
            </p>
        </div>
        """, unsafe_allow_html=True)

    with c2:
        st.markdown("""
        <div class="info-card">
            <h3>🏷️ Harga Tingkat Produsen</h3>
            <p>
                Memantau pergerakan harga cabai di tingkat petani/produsen
                sebagai acuan dinamika pasokan.
            </p>
        </div>
        """, unsafe_allow_html=True)

    with c3:
        st.markdown("""
        <div class="info-card">
            <h3>🛒 Harga Tingkat Konsumen</h3>
            <p>
                Menyajikan rata-rata harga konsumen (Rp/kg) antar kabupaten
                untuk membaca selisih dan tren pasar.
            </p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    judul_halaman(
        "Akses Cepat Halaman",
        "Klik tombol di bawah untuk langsung masuk ke bagian analitik atau tabel data."
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        if st.button("📊 Buka Dashboard", type="primary", use_container_width=True):
            pindah_halaman("Dashboard")
            st.rerun()

    with col2:
        if st.button("📈 Analisis Produksi Cabai", use_container_width=True):
            pindah_halaman("Produksi Cabai")
            st.rerun()

    with col3:
        if st.button("📋 Jelajahi Data Kabupaten", use_container_width=True):
            pindah_halaman("Data Kabupaten")
            st.rerun()

    footer()


# =====================================================
# 9. DASHBOARD UTAMA
# =====================================================

elif halaman == "Dashboard":
    judul_halaman(
        "Dashboard Utama",
        "Ringkasan produksi, harga produsen, dan harga konsumen cabai Sumatera Utara."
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
                color_discrete_sequence=[CABAI_MERAH, RAWIT_HIJAU, CABAI_ORANYE]
            )
            fig = atur_grafik(fig, 350)
            st.plotly_chart(fig, use_container_width=True)

    with kanan:
        st.markdown("#### Perkembangan Produksi Tahunan")
        produksi_tahun = (
            data.groupby("tahun", as_index=False)["produksi_kw"].sum()
        )
        fig = px.bar(
            produksi_tahun,
            x="tahun",
            y="produksi_kw",
            color_discrete_sequence=[CABAI_MERAH],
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
            "Harga Produsen": RAWIT_HIJAU,
            "Harga Konsumen": CABAI_MERAH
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
            "Cabai Merah Keriting": CABAI_MERAH,
            "Cabai Rawit": RAWIT_HIJAU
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
            "Cabai Merah Keriting": CABAI_MERAH,
            "Cabai Rawit": RAWIT_HIJAU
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
            "Cabai Merah Keriting": CABAI_MERAH,
            "Cabai Rawit": RAWIT_HIJAU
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
            "Cabai Merah Keriting": CABAI_MERAH,
            "Cabai Rawit": RAWIT_HIJAU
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
    <div class="hero-cabai">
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
