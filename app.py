import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from pathlib import Path
import re
import base64
from html import escape as esc

# =====================================================
# 1. KONFIGURASI HALAMAN
# =====================================================

st.set_page_config(
    page_title="Dashboard TASPEN",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

BASE_DIR = Path(__file__).resolve().parent
FILE_CANDIDATES = [
    BASE_DIR / "data_finansial_revisi.csv",
    BASE_DIR / "data_finansial_revisi(1).csv",
]
FILE_PATH = next((p for p in FILE_CANDIDATES if p.exists()), FILE_CANDIDATES[0])
FOTO_PATH = None
for pola in ["orang_pensiun*", "orang pensiun*", "orang-pensiun*", "foto orang pensiun*", "foto_orang_pensiun*"]:
    ditemukan = sorted(
        p for p in BASE_DIR.glob(pola)
        if p.suffix.lower() in (".jpg", ".jpeg", ".png") and "cutout" not in p.name.lower()
    )
    if ditemukan:
        FOTO_PATH = ditemukan[0]
        break

GEDUNG_PATH = None
for filename in ["gedung taspen.jpg", "gedung taspen.jpeg", "gedung taspen.png", "gedung-taspen.jpg", "gedung-taspen.png"]:
    if (BASE_DIR / filename).exists():
        GEDUNG_PATH = BASE_DIR / filename
        break

NAVY = "#003366"
BLUE = "#00509E"
YELLOW = "#FFCC00"
LIGHT_BG = "#F4F6F9"

LABEL_GENDER = {"PEREMPUAN": "Perempuan", "LAKI_LAKI": "Laki-laki"}
LABEL_KATEGORI = {"JD/DD": "Janda/Duda (JD/DD)", "SENDIRI": "Pensiun Sendiri", "YATIM": "Yatim"}
PERBAIKAN_WILAYAH = {"BANDAR LAMPUN": "BANDAR LAMPUNG", "PEMATANG SIANT": "PEMATANG SIANTAR"}
SEPARATOR_ID = ",."

ROMAWI = {"1": "I", "2": "II", "3": "III", "4": "IV"}
URUTAN_PENGHASILAN = ["< Rp 3 juta", "Rp 3–4 juta", "≥ Rp 4 juta"]
URUTAN_GENDER = ["Perempuan", "Laki-laki"]
URUTAN_KATEGORI = [LABEL_KATEGORI[k] for k in ["JD/DD", "SENDIRI", "YATIM"]]
GENDER_WARNA = {"Perempuan": NAVY, "Laki-laki": YELLOW}
KATEGORI_WARNA = {LABEL_KATEGORI["JD/DD"]: NAVY, LABEL_KATEGORI["SENDIRI"]: "#4A90E2", LABEL_KATEGORI["YATIM"]: YELLOW}
GOLONGAN_WARNA = {"Golongan I": "#BBD7F0", "Golongan II": "#4A90E2", "Golongan III": "#00509E", "Golongan IV": NAVY}
TEKS_GELAP = {"Laki-laki", "Golongan I", LABEL_KATEGORI["YATIM"]}
DIMENSI_BANDING = {
    "Kategori Pensiun": ("Kategori_Label", KATEGORI_WARNA, URUTAN_KATEGORI),
    "Jenis Kelamin": ("Gender_Label", GENDER_WARNA, URUTAN_GENDER),
    "Golongan": ("Golongan_Utama", GOLONGAN_WARNA, list(GOLONGAN_WARNA)),
}

# =====================================================
# 2. CSS / DESAIN DASHBOARD
# =====================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

:root {
    --navy: #003B65;
    --navy-dark: #123B5D;
    --navy-blue: #07518A;
    --yellow: #FFCC00;
    --blue: #4A90E2;
    --light-blue: #DCE8F2;
    --background: #F1F5F9;
    --white: #FFFFFF;
    --text: #263746;
    --muted: #64748B;
}
html, body, [class*="css"] { font-family: 'Inter', sans-serif !important; }
.stApp { background-color: var(--background); }

.block-container { 
    padding-top: 1rem !important;
    padding-bottom: 1rem !important; 
    max-width: 1500px !important; 
}

header[data-testid="stHeader"] {
    display: none !important;
}

section[data-testid="stSidebar"] {
    background-color: var(--navy-dark) !important;
    border-right: 3px solid var(--yellow);
    padding-top: 0rem !important; 
}

section[data-testid="stSidebar"] > div:first-child {
    padding-top: 0rem !important; 
    margin-top: -2rem !important;
}

section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] .stMarkdown,
section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3 { color: var(--light-blue); }

section[data-testid="stSidebar"] label {
    color: var(--yellow) !important;
    font-weight: 700;
    font-size: 14px;
}

section[data-testid="stSidebar"] div[data-baseweb="select"] > div {
    background-color: var(--white);
    border: 1px solid #D5DEE8;
    border-radius: 8px;
}
section[data-testid="stSidebar"] div[data-baseweb="select"] span,
section[data-testid="stSidebar"] div[data-baseweb="select"] input {
    color: var(--text) !important;
}

.sidebar-avatar-wrap {
    display: flex;
    flex-direction: column;
    align-items: center;
    margin: 6px auto 20px auto;
}
.sidebar-avatar {
    width: 156px;
    height: 156px;
    border-radius: 50%;
    background-color: #EAF1F8;
    background-repeat: no-repeat;
    background-size: auto 100%;
    background-position: 47% center;
    border: 3px solid #7FB2E5;
    box-shadow:
        0 0 0 5px rgba(127, 178, 229, 0.18),
        0 8px 18px rgba(0, 0, 0, 0.30);
}
.sidebar-avatar-title {
    margin-top: 14px;
    color: var(--white) !important;
    font-size: 14px;
    font-weight: 800;
    letter-spacing: 1.5px;
    text-transform: uppercase;
    text-align: center;
}

.sidebar-heading {
    color: var(--white) !important;
    font-size: 14px;
    font-weight: 800;
    margin-top: 10px;
    margin-bottom: 8px;
    text-transform: uppercase;
    letter-spacing: 1px;
}
.sidebar-note {
    color: var(--light-blue) !important;
    font-size: 11px;
    line-height: 1.6;
    margin-top: 20px;
    border-top: 1px solid #6D8BA7;
    padding-top: 12px;
}

.custom-menu-container {
    display: flex;
    flex-direction: column;
    gap: 6px;
    margin-bottom: 15px;
}

.custom-menu-link {
    display: block;
    background-color: var(--white) !important;
    color: var(--navy) !important;
    padding: 10px 15px;
    border-radius: 8px;
    text-decoration: none !important;
    font-weight: 600;
    font-size: 14px;
    border: 1px solid #D5DEE8;
    transition: all 0.2s ease;
}

.custom-menu-link:hover {
    border-color: var(--yellow) !important;
    background-color: #F8FAFC !important;
    color: var(--navy) !important;
}

.custom-menu-link.active {
    border: 2px solid var(--navy) !important;
    background-color: #F8FAFC !important;
    font-weight: 800 !important;
}

.custom-header-wrapper {
    background: var(--white);
    border-radius: 0 12px 12px 0;
    border-left: 8px solid var(--navy);
    margin-bottom: 25px;
    box-shadow: 0 4px 15px rgba(0, 35, 70, 0.08);
    display: flex;
    justify-content: space-between;
    align-items: stretch; 
    overflow: hidden;
    min-height: 110px;
    position: relative;
}
.header-text-area {
    flex: 1;
    padding: 24px 30px;
    display: flex;
    flex-direction: column;
    justify-content: center;
    z-index: 2; 
}
.custom-header-wrapper h1 { 
    font-size: 28px !important; 
    font-weight: 800 !important; 
    color: var(--navy) !important; 
    margin: 0 0 8px 0 !important; 
    padding: 0 !important;
    line-height: 1.2 !important;
}
.custom-header-wrapper p { 
    font-size: 14px !important; 
    color: var(--muted) !important; 
    margin: 0 !important; 
    padding: 0 !important;
    font-weight: 500 !important;
}
.header-image {
    height: 100%;
    width: 350px;
    object-fit: cover;
    object-position: center;
    mask-image: linear-gradient(to right, transparent 0%, black 40%);
    -webkit-mask-image: linear-gradient(to right, transparent 0%, black 40%);
    margin-left: -50px; 
    z-index: 1;
}

.kpi-card {
    background: linear-gradient(135deg, var(--navy), var(--navy-blue));
    padding: 15px 12px;
    border-radius: 12px;
    border-bottom: 5px solid var(--yellow);
    text-align: center;
    min-height: 100px;
    box-shadow: 0 4px 12px rgba(0, 35, 70, 0.1);
}
.kpi-label { color: var(--yellow) !important; font-size: 10px; font-weight: 800; margin-bottom: 8px; }
.kpi-value { color: var(--white) !important; font-size: 18px; font-weight: 800; overflow-wrap: anywhere; }
.kpi-delta { color: var(--light-blue) !important; font-size: 10px; margin-top: 6px; }

.section-title { color: var(--navy) !important; font-size: 20px; font-weight: 800; margin-top: 25px; margin-bottom: 15px; }
.chart-title { font-size: 15px; font-weight: 800; color: var(--navy) !important; margin-bottom: 12px; }

.finance-header {
    background-color: var(--white); padding: 15px 20px; border-radius: 10px;
    border-left: 5px solid var(--yellow); margin-bottom: 20px;
    box-shadow: 0 2px 8px rgba(0, 35, 70, 0.05);
}
.finance-header h3 { color: var(--navy) !important; font-size: 18px; margin: 0; font-weight: 800;}

.sim-card {
    background-color: var(--white); padding: 15px 10px; border-radius: 10px;
    border: 1px solid #DCE3EA; border-top: 4px solid var(--navy);
    text-align: center; min-height: 85px; box-shadow: 0 2px 8px rgba(0, 35, 70, 0.04);
}
.sim-label { font-size: 11px; color: var(--muted) !important; font-weight: 800; margin-bottom: 5px;}
.sim-value { font-size: 16px; color: var(--navy) !important; font-weight: 800; }

.highlight-box {
    background: linear-gradient(135deg, var(--navy), var(--navy-blue));
    padding: 15px 10px; border-radius: 10px; border-bottom: 5px solid var(--yellow);
    text-align: center; min-height: 85px; box-shadow: 0 4px 12px rgba(0, 35, 70, 0.15);
}
.highlight-label { color: var(--yellow) !important; font-size: 11px; font-weight: 800; margin-bottom: 5px;}
.highlight-value { color: var(--white) !important; font-size: 16px; font-weight: 800; }

.ratio-box {
    background-color: var(--white); border-radius: 10px; border: 1px solid #DCE3EA;
    border-left: 5px solid var(--yellow); padding: 20px 25px; margin-top: 15px;
    box-shadow: 0 2px 8px rgba(0, 35, 70, 0.05);
}
.ratio-label { color: var(--muted) !important; font-size: 12px; font-weight: 800; letter-spacing: 0.5px;}
.ratio-value { color: var(--navy) !important; font-size: 28px; font-weight: 800; margin-top: 5px; margin-bottom: 5px;}

.footer-text { color: var(--muted) !important; font-size: 11px; text-align: center; padding: 20px; }
div[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: var(--white); border-radius: 12px; border-color: #DCE3EA; padding: 10px;
}

section[data-testid="stSidebar"] hr {
    margin-top: 15px !important;
    margin-bottom: 15px !important;
}

.insight-box {
    background: var(--white); border-left: 5px solid var(--yellow); border-radius: 10px;
    padding: 14px 22px; margin-top: 18px; box-shadow: 0 2px 8px rgba(0, 35, 70, 0.05);
}
.insight-title { color: var(--navy) !important; font-size: 14px; font-weight: 800; margin-bottom: 6px; }
.insight-box ul { margin: 0; padding-left: 18px; }
.insight-box li { color: var(--text) !important; font-size: 13px; line-height: 1.8; }
</style>
""", unsafe_allow_html=True)


# =====================================================
# 3. FUNGSI BANTU
# =====================================================

def format_angka(value, desimal=0):
    if pd.isna(value): return "-"
    teks = f"{value:,.{desimal}f}"
    return teks.replace(",", "_").replace(".", ",").replace("_", ".")

def format_rupiah(value):
    if pd.isna(value): return "-"
    return f"Rp {format_angka(value)}"

def hitung_komposisi(data, kolom_grup, kolom_warna):
    hasil = data.groupby([kolom_grup, kolom_warna]).size().reset_index(name="Jumlah")
    total = hasil.groupby(kolom_grup)["Jumlah"].transform("sum")
    hasil["Persen"] = hasil["Jumlah"] / total * 100
    hasil["Label"] = [f"{format_angka(n)} ({format_angka(p, 1)}%)" for n, p in zip(hasil["Jumlah"], hasil["Persen"])]
    hasil["Teks"] = [l if p >= 7 else "" for l, p in zip(hasil["Label"], hasil["Persen"])]
    return hasil

def warna_teks(nama):
    return NAVY if nama in TEKS_GELAP else "white"

def buat_temuan(d, wilayah_tersaring):
    n = len(d)
    poin = []
    k = d["Kategori_Label"].value_counts()
    poin.append(f"Kategori pensiun terbanyak adalah <b>{esc(k.index[0])}</b> "
                f"({format_angka(k.iloc[0])} peserta, {format_angka(k.iloc[0] / n * 100, 1)}%).")
    g = d["Gender_Label"].value_counts()
    if len(g) > 1 and g.iloc[0] == g.iloc[1]:
        poin.append("Jumlah peserta perempuan dan laki-laki seimbang.")
    else:
        poin.append(f"Peserta paling banyak berjenis kelamin <b>{esc(g.index[0].lower())}</b> "
                    f"({format_angka(g.iloc[0] / n * 100, 1)}%).")
    p = d["Pangkat"].value_counts()
    gu = d["Golongan_Utama"].value_counts()
    poin.append(f"Golongan terbanyak adalah <b>{esc(p.index[0])}</b> ({format_angka(p.iloc[0])} peserta); "
                f"{esc(gu.index[0])} memegang {format_angka(gu.iloc[0] / n * 100, 1)}% dari seluruh peserta.")
    if not wilayah_tersaring:
        w = d["Wilayah"].value_counts()
        kecil = int((w <= 5).sum())
        poin.append(f"<b>{esc(w.index[0].title())}</b> memiliki peserta terbanyak "
                    f"({format_angka(w.iloc[0])} peserta, {format_angka(w.iloc[0] / n * 100, 1)}%); "
                    f"{kecil} dari {len(w)} wilayah hanya memiliki 5 peserta atau kurang.")
    tinggi = (d["Penghasilan"] >= 4_000_000).mean() * 100
    if pd.notna(tinggi):
        poin.append(f"{format_angka(tinggi, 1)}% peserta berpenghasilan estimasi Rp 4 juta atau lebih.")
    isi = "".join(f"<li>{x}</li>" for x in poin)
    return f'<div class="insight-box"><div class="insight-title">Temuan Utama</div><ul>{isi}</ul></div>'

def pangkat_sort(value):
    value = str(value).strip().upper()
    roman_order = {"I": 1, "II": 2, "III": 3, "IV": 4, "V": 5}
    match = re.match(r"^(IV|III|II|I|[1-5])\s*([A-E]?)$", value)
    if match:
        angka = match.group(1)
        huruf = match.group(2)
        urutan = roman_order.get(angka, int(angka) if angka.isdigit() else 99)
        return (urutan, huruf)
    return (99, value)

def buat_kartu(label, value, note):
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-label">{label}</div>
        <div class="kpi-value">{value}</div>
        <div class="kpi-delta">{note}</div>
    </div>
    """, unsafe_allow_html=True)

def buat_kartu_finansial(label, value, highlight=False):
    if highlight:
        st.markdown(f"""
        <div class="highlight-box">
            <div class="highlight-label">{label}</div>
            <div class="highlight-value">{value}</div>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div class="sim-card">
            <div class="sim-label">{label}</div>
            <div class="sim-value">{value}</div>
        </div>
        """, unsafe_allow_html=True)

def render_header():
    img_html = ""
    if GEDUNG_PATH and GEDUNG_PATH.exists():
        with open(GEDUNG_PATH, "rb") as f:
            img_data = base64.b64encode(f.read()).decode()
        ext = GEDUNG_PATH.suffix.lower()
        mime_type = "image/jpeg" if ext in [".jpg", ".jpeg"] else "image/png"
        img_html = f'<img src="data:{mime_type};base64,{img_data}" class="header-image" alt="Gedung Taspen">'

    st.markdown(f"""
        <div class="custom-header-wrapper">
            <div class="header-text-area">
                <h1>Dashboard Karakteristik Peserta Pensiun</h1>
                <p>PT TASPEN (Persero) | Analisis Data Pensiun 2021 - 2022</p>
            </div>
            {img_html}
        </div>
    """, unsafe_allow_html=True)


# =====================================================
# 4. LOAD DAN CLEANING DATA
# =====================================================

@st.cache_data
def load_and_clean_data():
    if not FILE_PATH.exists():
        raise FileNotFoundError(f"File {FILE_PATH.name} tidak ditemukan di folder aplikasi.")
    df = pd.read_csv(FILE_PATH, sep=None, engine="python")
    df.columns = df.columns.str.strip()
    df.rename(columns={
        "Tahun Pensiun": "Tahun", "Kantor Cabang": "Wilayah",
        "Golongan/Pangkat": "Pangkat", "Jenis Kelamin": "Gender",
        "Kategori Pensiun": "Kategori", "MIN GAPOK": "Min_Gapok",
        "MAX GAPOK": "Max_Gapok", "MIN PENPOK": "Min_Penpok",
        "MAX PENPOK": "Max_Penpok", "MID POINT GAPOK": "Mid_Gapok",
        "MID POINT PENPOK": "Mid_Penpok", "TUNJANGAN KELUARGA": "Tunjangan",
        "PENGHASILAN": "Penghasilan",
        "PENGHASILAN (PER BULAN)": "Penghasilan",
        "IURAN": "Iuran",
        "IURAN (PER BULAN)": "Iuran",
        "RASIO MANFAAT TERHDAP PENSIUN": "Rasio_Manfaat",
        "RASIO MANFAAT TERHADAP PENGHASILAN": "Rasio_Manfaat"
    }, inplace=True)
    required_columns = ["Tahun", "Wilayah", "Pangkat", "Gender", "Kategori"]
    missing_columns = [col for col in required_columns if col not in df.columns]
    if missing_columns:
        raise ValueError(f"Kolom berikut tidak ditemukan: {missing_columns}")
    for col in ["Wilayah", "Pangkat", "Gender", "Kategori"]:
        df[col] = df[col].astype("string").str.strip().str.upper()
    df["Wilayah"] = df["Wilayah"].str.replace(r"\s+", " ", regex=True).replace(PERBAIKAN_WILAYAH)
    # Kolom rentang GAPOK dan PENPOK menjadi dasar perhitungan finansial.
    # Nilai turunan dihitung ulang agar tidak memakai hasil perhitungan lama.
    numeric_columns = ["Min_Gapok", "Max_Gapok", "Min_Penpok", "Max_Penpok"]
    for col in numeric_columns:
        if col not in df.columns:
            raise ValueError(
                f"Kolom '{col}' tidak ditemukan. Pastikan file data memuat "
                "MIN/MAX GAPOK dan MIN/MAX PENPOK."
            )
        df[col] = (
            df[col].astype(str).str.strip()
            .str.replace(",", ".", regex=False)
        )
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # Midpoint = (nilai minimum + nilai maksimum) / 2
    df["Mid_Gapok"] = (df["Min_Gapok"] + df["Max_Gapok"]) / 2
    df["Mid_Penpok"] = (df["Min_Penpok"] + df["Max_Penpok"]) / 2

    # Tunjangan keluarga = 14% x midpoint GAPOK
    # Penghasilan bulanan = midpoint GAPOK + tunjangan keluarga
    # Iuran bulanan = 4,75% x penghasilan bulanan
    # Rasio manfaat = midpoint PENPOK / penghasilan bulanan x 100%
    df["Tunjangan"] = 0.14 * df["Mid_Gapok"]
    df["Penghasilan"] = df["Mid_Gapok"] + df["Tunjangan"]
    df["Iuran"] = 0.0475 * df["Penghasilan"]
    df["Rasio_Manfaat"] = (
        df["Mid_Penpok"] / df["Penghasilan"] * 100
    )

    df["Tahun"] = pd.to_numeric(df["Tahun"], errors="coerce")
    df = df.dropna(subset=required_columns)
    df = df[(df["Wilayah"] != "") & (df["Pangkat"] != "") & (df["Gender"] != "") & (df["Kategori"] != "")]
    df["Tahun"] = df["Tahun"].astype(int)
    df["Gender_Label"] = df["Gender"].map(LABEL_GENDER).fillna(df["Gender"].str.title()).astype(str)
    df["Kategori_Label"] = df["Kategori"].map(LABEL_KATEGORI).fillna(df["Kategori"]).astype(str)
    df["Golongan_Utama"] = df["Pangkat"].astype(str).map(lambda p: "Golongan " + ROMAWI[p[0]] if p[:1] in ROMAWI else p)
    df["Kelompok_Penghasilan"] = pd.cut(
        df["Penghasilan"], bins=[-float("inf"), 3_000_000, 4_000_000, float("inf")],
        labels=URUTAN_PENGHASILAN, right=False
    ).astype(str)
    return df

try:
    df = load_and_clean_data()
except Exception as e:
    st.error(f"Terjadi kesalahan saat membaca data: {e}")
    st.stop()


# =====================================================
# 5. SIDEBAR (HTML LINK MENU)
# =====================================================

tahun_filter = "Semua Tahun"
wilayah_filter = "Semua Wilayah"
gender_filter = "Semua Jenis Kelamin"
kategori_filter = "Semua Kategori"
pilih_pangkat = sorted(df["Pangkat"].dropna().unique(), key=pangkat_sort)[0] if not df.empty else "-"

query_params = st.query_params
menu_aktif = query_params.get("page", "dashboard")

with st.sidebar:
    img_foto_html = ""
    if FOTO_PATH is not None and FOTO_PATH.is_file():
        with open(FOTO_PATH, "rb") as f:
            foto_data = base64.b64encode(f.read()).decode()
        mime_foto = "image/png" if FOTO_PATH.suffix.lower() == ".png" else "image/jpeg"
        img_foto_html = (
            f'<div class="sidebar-avatar-wrap">'
            f'<div class="sidebar-avatar" style="background-image:url(data:{mime_foto};base64,{foto_data});"></div>'
            f'<div class="sidebar-avatar-title">Program Pensiun</div>'
            f'</div>'
        )
    st.markdown(img_foto_html, unsafe_allow_html=True)
    
    st.markdown('<div class="sidebar-heading">MENU UTAMA</div>', unsafe_allow_html=True)
    
    class_dash = "active" if menu_aktif == "dashboard" else ""
    class_fin = "active" if menu_aktif == "finansial" else ""

    st.markdown(f"""
        <div class="custom-menu-container">
            <a href="?page=dashboard" target="_self" class="custom-menu-link {class_dash}">Dashboard Visualisasi</a>
            <a href="?page=finansial" target="_self" class="custom-menu-link {class_fin}">Analisis Finansial</a>
        </div>
    """, unsafe_allow_html=True)

    if menu_aktif == "dashboard":
        st.markdown("---")
        st.markdown('<div class="sidebar-heading">FILTER DATA</div>', unsafe_allow_html=True)
        tahun_options = sorted(df["Tahun"].unique())
        tahun_filter = st.selectbox("Pilih Tahun:", options=["Semua Tahun"] + tahun_options)

        if tahun_filter == "Semua Tahun":
            wilayah_tersedia = df["Wilayah"].dropna().unique()
        else:
            wilayah_tersedia = df[df["Tahun"] == tahun_filter]["Wilayah"].dropna().unique()
        wilayah_options = sorted(wilayah_tersedia)
        wilayah_filter = st.selectbox("Pilih Wilayah:", options=["Semua Wilayah"] + wilayah_options)

        df_sementara = df.copy()
        if tahun_filter != "Semua Tahun":
            df_sementara = df_sementara[df_sementara["Tahun"] == tahun_filter]
        if wilayah_filter != "Semua Wilayah":
            df_sementara = df_sementara[df_sementara["Wilayah"] == wilayah_filter]
            
        gender_tersedia = [g for g in URUTAN_GENDER if g in set(df_sementara["Gender_Label"])]
        gender_filter = st.selectbox("Pilih Jenis Kelamin:", options=["Semua Jenis Kelamin"] + gender_tersedia)

        if gender_filter != "Semua Jenis Kelamin":
            df_sementara = df_sementara[df_sementara["Gender_Label"] == gender_filter]

        kategori_tersedia = [k for k in URUTAN_KATEGORI if k in set(df_sementara["Kategori_Label"])]
        kategori_filter = st.selectbox("Pilih Kategori Pensiun:", options=["Semua Kategori"] + kategori_tersedia)
        
    if menu_aktif == "finansial":
        st.markdown("---")
        st.markdown('<div class="sidebar-heading">PILIH GOLONGAN</div>', unsafe_allow_html=True)
        pangkat_options = sorted(df["Pangkat"].dropna().unique(), key=pangkat_sort)
        pilih_pangkat = st.selectbox("Golongan/Pangkat:", options=pangkat_options)


# =====================================================
# 6. FILTER DATA
# =====================================================

df_filtered = df.copy()
if menu_aktif == "dashboard":
    if tahun_filter != "Semua Tahun":
        df_filtered = df_filtered[df_filtered["Tahun"] == tahun_filter]
    if wilayah_filter != "Semua Wilayah":
        df_filtered = df_filtered[df_filtered["Wilayah"] == wilayah_filter]
    if gender_filter != "Semua Jenis Kelamin":
        df_filtered = df_filtered[df_filtered["Gender_Label"] == gender_filter]
    if kategori_filter != "Semua Kategori":
        df_filtered = df_filtered[df_filtered["Kategori_Label"] == kategori_filter]

if menu_aktif == "dashboard" and df_filtered.empty:
    st.warning("Tidak ada data yang sesuai dengan kombinasi filter yang dipilih.")
    st.stop()


# =====================================================
# 7. TAMPILAN HALAMAN
# =====================================================

render_header()

if menu_aktif == "dashboard":
    if df_filtered.empty:
        st.warning("Tidak ada data yang sesuai dengan filter yang dipilih.")
        st.stop()

    top_wilayah = df_filtered["Wilayah"].value_counts()
    nama_top = top_wilayah.index[0] if not top_wilayah.empty else "-"
    jml_top = top_wilayah.iloc[0] if not top_wilayah.empty else 0

    rata_penghasilan = df_filtered["Penghasilan"].mean()
    rata_iuran = df_filtered["Iuran"].mean()
    persen_iuran = (df_filtered["Iuran"] / df_filtered["Penghasilan"]).mean() * 100
    catatan_iuran = f"{format_angka(persen_iuran, 2)}% dari penghasilan" if pd.notna(persen_iuran) else "Dari penghasilan"

    if tahun_filter == "Semua Tahun":
        per_tahun = df_filtered["Tahun"].value_counts().sort_index()
        catatan_total = " | ".join(f"{t}: {format_angka(n)}" for t, n in per_tahun.items())
    else:
        catatan_total = f"Tahun {tahun_filter}"

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        buat_kartu("TOTAL PENSIUNAN", f"{format_angka(len(df_filtered))} Orang", catatan_total)
    with col2:
        buat_kartu("ESTIMASI RATA-RATA PENGHASILAN", format_rupiah(rata_penghasilan), "Per Bulan")
    with col3:
        buat_kartu("ESTIMASI RATA-RATA IURAN", format_rupiah(rata_iuran), catatan_iuran)
    with col4:
        buat_kartu("WILAYAH TERBANYAK", nama_top.title(), f"{jml_top} Pensiunan")

    st.markdown(buat_temuan(df_filtered, wilayah_filter != "Semua Wilayah"), unsafe_allow_html=True)

    st.markdown('<div class="section-title">📊 Visualisasi Karakteristik Peserta</div>', unsafe_allow_html=True)

    def buat_donut(kolom, peta_warna):
        data = df_filtered[kolom].value_counts().reset_index()
        data.columns = [kolom, "Jumlah"]
        fig = px.pie(
            data, names=kolom, values="Jumlah", hole=0.6,
            color=kolom, color_discrete_map=peta_warna
        )
        fig.update_traces(
            textinfo="percent+value", textposition="auto",
            insidetextfont=dict(color="white", size=10),
            outsidetextfont=dict(color=NAVY, size=10)
        )
        fig.update_layout(
            plot_bgcolor="white", paper_bgcolor="white", height=290,
            margin=dict(t=10, b=10, l=5, r=5),
            legend=dict(title="", orientation="h", yanchor="top", y=-0.02, xanchor="center", x=0.5),
            separators=SEPARATOR_ID,
            font=dict(family="Inter", size=10, color="#263746")
        )
        return fig

    col_graph1, col_graph2, col_graph3 = st.columns([1.3, 1, 1])

    with col_graph1:
        with st.container(border=True):
            st.markdown('<div class="chart-title">Distribusi Jumlah Pensiunan per Golongan</div>', unsafe_allow_html=True)
            df_pangkat = df_filtered.groupby(["Pangkat", "Tahun"]).size().reset_index(name="Jumlah")
            df_pangkat["Tahun"] = df_pangkat["Tahun"].astype(str)
            urutan_pangkat = sorted(df_pangkat["Pangkat"].unique(), key=pangkat_sort)

            fig1 = px.bar(
                df_pangkat, x="Pangkat", y="Jumlah", color="Tahun", barmode="group",
                category_orders={"Pangkat": urutan_pangkat, "Tahun": ["2021", "2022"]},
                color_discrete_map={"2021": NAVY, "2022": YELLOW}
            )
            fig1.update_layout(
                plot_bgcolor="white", paper_bgcolor="white",
                margin=dict(t=10, b=10, l=10, r=10),
                legend_title_text="Tahun", height=290,
                xaxis_title="Golongan/Pangkat", yaxis_title="Jumlah Peserta",
                separators=SEPARATOR_ID,
                font=dict(family="Inter", size=10, color="#263746")
            )
            st.plotly_chart(fig1, use_container_width=True, theme=None)

    with col_graph2:
        with st.container(border=True):
            st.markdown('<div class="chart-title">Proporsi Kategori Pensiun</div>', unsafe_allow_html=True)
            fig_kategori = buat_donut("Kategori_Label", {
                LABEL_KATEGORI["JD/DD"]: NAVY,
                LABEL_KATEGORI["SENDIRI"]: "#4A90E2",
                LABEL_KATEGORI["YATIM"]: YELLOW,
            })
            st.plotly_chart(fig_kategori, use_container_width=True, theme=None)

    with col_graph3:
        with st.container(border=True):
            st.markdown('<div class="chart-title">Proporsi Jenis Kelamin</div>', unsafe_allow_html=True)
            fig_gender = buat_donut("Gender_Label", {"Perempuan": NAVY, "Laki-laki": YELLOW})
            st.plotly_chart(fig_gender, use_container_width=True, theme=None)

    with st.container(border=True):
        st.markdown('<div class="chart-title">Top 10 Wilayah Terbanyak (Berdasarkan Jenis Kelamin)</div>', unsafe_allow_html=True)
        top_10 = df_filtered["Wilayah"].value_counts().nlargest(10, keep="all").index
        df_wilayah = df_filtered[df_filtered["Wilayah"].isin(top_10)]
        df_group = df_wilayah.groupby(["Wilayah", "Gender_Label"]).size().reset_index(name="Jumlah")
        df_group["Wilayah"] = df_group["Wilayah"].astype(str).str.title()

        fig2 = px.bar(
            df_group, x="Jumlah", y="Wilayah", color="Gender_Label", orientation="h", text="Jumlah", barmode="group",
            category_orders={"Gender_Label": ["Perempuan", "Laki-laki"]},
            labels={"Gender_Label": "Jenis Kelamin"},
            color_discrete_map={"Perempuan": NAVY, "Laki-laki": YELLOW}
        )
        fig2.update_layout(
            plot_bgcolor="white", paper_bgcolor="white",
            yaxis={"categoryorder": "total ascending"},
            margin=dict(t=25, b=0, l=0, r=0), height=max(300, 40 * len(top_10)),
            legend=dict(title="", orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5),
            separators=SEPARATOR_ID,
            font=dict(family="Inter", size=10, color="#263746")
        )
        fig2.update_traces(textposition="outside", textfont=dict(color=NAVY, size=9))
        st.plotly_chart(fig2, use_container_width=True, theme=None)
        if len(top_10) > 10:
            st.caption("Menampilkan lebih dari 10 wilayah karena ada wilayah dengan jumlah peserta sama di peringkat ke-10.")

    with st.container(border=True):
        st.markdown('<div class="chart-title">Estimasi Rata-rata Iuran dan Rasio Manfaat Berdasarkan Golongan</div>', unsafe_allow_html=True)
        urutan_combo = sorted(df_filtered["Pangkat"].unique(), key=pangkat_sort)
        df_combo = (
            df_filtered.groupby("Pangkat")
            .agg(Rata_Iuran=("Iuran", "mean"), Rata_Rasio=("Rasio_Manfaat", "mean"))
            .reindex(urutan_combo)
            .rename_axis("Pangkat")
            .dropna(subset=["Rata_Iuran", "Rata_Rasio"], how="all")
            .reset_index()
        )

        if not df_combo.empty:
            fig_combo = make_subplots(specs=[[{"secondary_y": True}]])
            fig_combo.add_trace(
                go.Bar(
                    x=df_combo["Pangkat"], y=df_combo["Rata_Iuran"],
                    name="Rata-rata Iuran", marker_color=NAVY,
                    hovertemplate="%{x}: Rp %{y:,.0f}<extra></extra>"
                ), secondary_y=False
            )
            fig_combo.add_trace(
                go.Scatter(
                    x=df_combo["Pangkat"], y=df_combo["Rata_Rasio"],
                    name="Rata-rata Rasio Manfaat", mode="lines+markers+text",
                    text=[format_angka(v, 2) for v in df_combo["Rata_Rasio"]],
                    textposition="top center", textfont=dict(color="#8A6D00", size=9),
                    line=dict(color="#E5B900", width=2), marker=dict(size=5),
                    hovertemplate="%{x}: %{y:.2f}%<extra></extra>"
                ), secondary_y=True
            )
            fig_combo.update_layout(
                plot_bgcolor="white", paper_bgcolor="white", height=290,
                margin=dict(t=30, b=10, l=10, r=20),
                legend=dict(orientation="h", y=1.15, x=0),
                xaxis_title="Golongan/Pangkat",
                separators=SEPARATOR_ID,
                font=dict(family="Inter", size=10, color="#263746")
            )
            fig_combo.update_yaxes(
                title_text="Estimasi Rata-rata Iuran (Rp)", tickformat=",.0f",
                range=[0, df_combo["Rata_Iuran"].max() / 0.5], automargin=True, secondary_y=False
            )
            fig_combo.update_yaxes(
                title_text="Estimasi Rasio Manfaat (%)", ticksuffix="%", showgrid=False, automargin=True,
                range=[0, 100], dtick=25, secondary_y=True
            )
            st.plotly_chart(fig_combo, use_container_width=True, theme=None)
            st.caption("Nilai dihitung dari nilai tengah rentang gaji pokok dan pensiun pokok per golongan (estimasi).")
        else:
            st.info("Data iuran dan rasio manfaat belum tersedia.")


elif menu_aktif == "finansial":
    st.markdown('<div class="section-title">Analisis Finansial</div>', unsafe_allow_html=True)

    data_pangkat = df[df["Pangkat"] == pilih_pangkat]

    if not data_pangkat.empty:
        data_pangkat = data_pangkat.iloc[0]

        st.markdown(f"""
        <div class="finance-header">
            <h3>Rincian Finansial Golongan {pilih_pangkat} (Estimasi)</h3>
        </div>
        """, unsafe_allow_html=True)

        c1, c2, c3, c4 = st.columns(4)
        financial_data = [
            (c1, "MIN GAPOK", data_pangkat["Min_Gapok"]),
            (c2, "MAX GAPOK", data_pangkat["Max_Gapok"]),
            (c3, "MIN PENPOK", data_pangkat["Min_Penpok"]),
            (c4, "MAX PENPOK", data_pangkat["Max_Penpok"])
        ]
        for col, label, value in financial_data:
            with col:
                buat_kartu_finansial(label, format_rupiah(value))

        st.write("")

        c5, c6, c7 = st.columns([1, 1.5, 1])
        with c5:
            buat_kartu_finansial("ESTIMASI TUNJANGAN KELUARGA (14%)", format_rupiah(data_pangkat["Tunjangan"]))
        with c6:
            buat_kartu_finansial("ESTIMASI TOTAL PENGHASILAN", format_rupiah(data_pangkat["Penghasilan"]), highlight=True)
        with c7:
            buat_kartu_finansial("ESTIMASI IURAN", format_rupiah(data_pangkat["Iuran"]))

        rasio_manfaat = data_pangkat["Rasio_Manfaat"]
        if pd.notna(rasio_manfaat):
            st.markdown(f"""
                <div class="ratio-box">
                    <div class="ratio-label">ESTIMASI RASIO MANFAAT</div>
                    <div class="ratio-value">{format_angka(rasio_manfaat, 2)}%</div>
                    <p style="margin: 5px 0 0 0; color: #64748B; font-size: 12px;">
                        Estimasi: manfaat pensiun pokok setara <b>{format_angka(rasio_manfaat, 2)}%</b> dari penghasilan bulanan.
                    </p>
                </div>
            """, unsafe_allow_html=True)
        else:
            st.info("Data rasio manfaat untuk golongan ini belum tersedia.")
        st.caption(
            "Seluruh nilai pada halaman ini merupakan estimasi per golongan berdasarkan "
            "nilai tengah rentang gaji pokok dan pensiun pokok PNS tahun 2024, "
            "bukan nominal aktual peserta. "
            "Gaji pokok dan pensiun pokok ditampilkan sebagai rentang golongan. "
            "Tunjangan keluarga = 14% × nilai tengah gaji pokok; "
            "penghasilan = nilai tengah gaji pokok + tunjangan keluarga; "
            "iuran = 4,75% × penghasilan; "
            "rasio manfaat = nilai tengah pensiun pokok ÷ penghasilan × 100%."
        )
    else:
        st.warning("Data untuk golongan ini tidak ditemukan.")


st.markdown("---")
st.markdown("""
<div class="footer-text">
    Sumber: Data Peserta Pensiun PT TASPEN (Persero) | Periode 2021–2022<br>
    Nilai finansial berupa estimasi per golongan (rentang gaji pokok dan pensiun pokok PNS 2024)
</div>
""", unsafe_allow_html=True)