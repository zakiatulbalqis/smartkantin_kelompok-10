"""
APLIKASI MAHASISWA – SmartKantin FMIPA UHO
Jalankan: streamlit run mahasiswa.py --server.port 8501
"""
import streamlit as st
import base64, os
from datetime import datetime
from utils import load_reviews, save_reviews, analyze_sentiment, load_model

st.set_page_config(page_title="Review Kantin FMIPA UHO", page_icon="🥗", layout="centered")

def get_img_b64(path):
    try:
        with open(path, "rb") as f: return base64.b64encode(f.read()).decode()
    except: return None

script_dir = os.path.dirname(os.path.abspath(__file__))
img_b64    = get_img_b64(os.path.join(script_dir, "uho.jpg"))
bg_style   = (
    f"background-image:url('data:image/jpeg;base64,{img_b64}');"
    "background-size:cover;background-position:center 40%;filter:brightness(0.38);"
) if img_b64 else "background:linear-gradient(135deg,#5850EC,#8B5CF6);"

LOGO_SVG  = '<svg width="26" height="26" viewBox="0 0 32 32" fill="none"><rect width="32" height="32" rx="9" fill="url(#lg)"/><path d="M9 10.5C9 9.7 9.7 9 10.5 9S12 9.7 12 10.5V14c0 1.1-.9 2-2 2s-2-.9-2-2V10.5Z" fill="white" opacity=".9"/><path d="M10.5 9V7.5" stroke="white" stroke-width="1.5" stroke-linecap="round"/><path d="M16 9c0 0-2 2-2 4.5 0 1.9.9 3.5 2 3.5s2-1.6 2-3.5c0-2.5-2-4.5-2-4.5Z" fill="white" opacity=".9"/><path d="M16 17v6M10.5 16v7" stroke="white" stroke-width="1.8" stroke-linecap="round"/><path d="M22 9v4c0 1.7-1 3-2 3M24 9v4c0 1.7-1 3-2 3" stroke="white" stroke-width="1.5" stroke-linecap="round"/><path d="M23 16v7" stroke="white" stroke-width="1.8" stroke-linecap="round"/><defs><linearGradient id="lg" x1="0" y1="0" x2="32" y2="32" gradientUnits="userSpaceOnUse"><stop offset="0%" stop-color="#5850EC"/><stop offset="100%" stop-color="#8B5CF6"/></linearGradient></defs></svg>'
CHECK_SVG = '<svg width="64" height="64" viewBox="0 0 64 64" fill="none"><circle cx="32" cy="32" r="32" fill="#ECFDF5"/><circle cx="32" cy="32" r="20" fill="#10B981"/><path d="M22 32L28 38L42 26" stroke="white" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/></svg>'

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=Space+Grotesk:wght@500;600;700&display=swap');

*, *::before, *::after { box-sizing: border-box; }
html, body,
[data-testid="stAppViewContainer"],
[data-testid="stAppViewContainer"] > .main {
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    background: #F0F1FA !important;
}
[data-testid="stHeader"], #MainMenu, footer, header, .stDeployButton { display:none !important; }

.block-container {
    max-width: 440px !important;
    padding: 14px 12px 80px !important;
    margin: 0 auto !important;
}
/* gap: 0 hanya untuk block utama, bukan di dalam card */
[data-testid="stVerticalBlock"]:not(div[data-testid="stVerticalBlockBorderWrapper"] [data-testid="stVerticalBlock"]) { gap: 0 !important; }
.element-container { margin: 0 !important; padding: 0 !important; min-height: 0 !important; }
.element-container:empty { display: none !important; }

/* TOPBAR */
.topbar {
    display:flex; align-items:center; justify-content:space-between;
    background:#fff; border:1.5px solid #E4E6F8; border-radius:16px;
    padding:10px 14px; margin-bottom:12px;
    box-shadow:0 2px 10px rgba(88,80,236,.07);
}
.topbar-left { display:flex; align-items:center; gap:8px; }
.topbar-name { font-family:'Space Grotesk',sans-serif; font-size:15px; font-weight:700; color:#1A1B2E; }
.topbar-badge {
    background:#EEF2FF; border:1px solid #C7D2FE; border-radius:20px;
    padding:4px 12px; font-size:11px; font-weight:600; color:#5850EC;
}

/* HERO */
.hero {
    border-radius:20px; overflow:hidden; position:relative;
    height:190px; margin-bottom:16px;
    box-shadow:0 6px 24px rgba(0,0,0,.15);
}
.hero-ov { position:absolute; inset:0; background:linear-gradient(155deg,rgba(88,80,236,.45) 0%,rgba(10,5,40,.8) 100%); }
.hero-body {
    position:relative; z-index:2; height:100%;
    display:flex; flex-direction:column; align-items:center;
    justify-content:center; text-align:center; padding:20px;
}
.hero-icon {
    width:44px; height:44px; background:rgba(255,255,255,.15); border:1.5px solid rgba(255,255,255,.3);
    border-radius:12px; display:flex; align-items:center; justify-content:center;
    font-size:20px; margin-bottom:10px;
}
.hero h1 { font-family:'Space Grotesk',sans-serif; font-size:20px; font-weight:700; color:#fff; margin:0 0 4px; text-shadow:0 2px 8px rgba(0,0,0,.4); }
.hero p  { font-size:11px; color:rgba(255,255,255,.78); margin:0 0 10px; }
.hero-badge {
    background:rgba(255,255,255,.15); border:1px solid rgba(255,255,255,.28); border-radius:20px;
    padding:5px 14px; font-size:11px; font-weight:600; color:rgba(255,255,255,.92);
    cursor:pointer;
}

/* SECTION DIVIDER */
.sec-div { display:flex; align-items:center; gap:10px; margin:22px 0 14px; }
.sec-div-line { flex:1; height:1.5px; background:#C7CBEE; }
.sec-div-txt {
    font-family:'Space Grotesk',sans-serif; font-size:13px; font-weight:800;
    color:#3730A3; letter-spacing:.04em; text-transform:uppercase; white-space:nowrap;
}

/* KANTIN CARD */
.kcard-outer {
    margin-bottom: 0;
    border-radius: 18px 18px 0 0;
    overflow: hidden;
    box-shadow: 0 2px 14px rgba(88,80,236,.09);
    border: 1.5px solid #E4E6F8;
    border-bottom: none;
    background: #fff;
}
.kcard-wrap-bottom [data-testid="stButton"] > button,
.element-container:has(.kcard-outer) + .element-container [data-testid="stButton"] > button {
    border-radius: 0 0 18px 18px !important;
    margin-top: 0 !important;
    border: 1.5px solid #E4E6F8 !important;
    border-top: none !important;
    box-shadow: 0 6px 18px rgba(88,80,236,.22) !important;
}
.kcard-head {
    background: linear-gradient(135deg,#EEF2FF 0%,#F5F3FF 100%);
    padding: 14px 16px;
    border-bottom: 1.5px solid #E4E6F8;
    display: flex;
    align-items: center;
    gap: 12px;
}
.kcard-emoji { font-size:38px; line-height:1; flex-shrink:0; }
.kcard-info  { flex:1; min-width:0; }
.kcard-name  { font-family:'Space Grotesk',sans-serif; font-size:17px; font-weight:700; color:#1A1B2E; margin-bottom:2px; }
.kcard-loc   { font-size:11px; color:#6366F1; font-weight:500; }
.kcard-stat  { display:flex; flex-direction:column; align-items:flex-end; gap:1px; flex-shrink:0; }
.kcard-rating { font-family:'Space Grotesk',sans-serif; font-size:22px; font-weight:800; color:#F59E0B; line-height:1; }
.kcard-count  { font-size:10px; color:#9EA6C8; }
.kcard-body   { padding: 14px 16px 14px; }
.kcard-desc   { font-size:12.5px; color:#4B5280; line-height:1.6; margin:0 0 12px; }
.kcard-menu-lbl { font-size:10px; font-weight:700; color:#9EA6C8; text-transform:uppercase; letter-spacing:.07em; margin-bottom:8px; }
.kcard-menu-grid { display:grid; grid-template-columns:1fr 1fr; gap:6px; }
.kcard-menu-item {
    background:#F8F9FF; border:1px solid #E8EAF6; border-radius:10px;
    padding:7px 10px; font-size:12px; color:#1A1B2E;
    display:flex; align-items:center; gap:6px;
}
/* Tombol menyatu di bawah card */
/* tombol kantin menggunakan style tombol umum */

/* JADWAL */
.jadwal-wrap {
    background:#fff; border:1.5px solid #E4E6F8;
    border-radius:16px; overflow:hidden; margin-bottom:4px;
}
.jadwal-head {
    background:linear-gradient(135deg,#EEF2FF,#F5F3FF);
    padding:11px 16px; border-bottom:1.5px solid #E4E6F8;
    display:flex; align-items:center; gap:7px;
}
.jadwal-head-txt { font-family:'Space Grotesk',sans-serif; font-size:13px; font-weight:700; color:#3730A3; }
.jadwal-row { display:flex; justify-content:space-between; align-items:center; padding:11px 16px; border-bottom:1px solid #F1F3FB; }
.jadwal-row:last-child { border-bottom:none; }
.jadwal-day  { font-size:13px; color:#3D4270; font-weight:500; }
.jadwal-time { font-size:13px; font-weight:700; color:#1A1B2E; }
.jadwal-tutup { background:#FEE2E2; color:#DC2626; border:1px solid #FCA5A5; border-radius:20px; padding:3px 12px; font-size:11px; font-weight:700; }

/* EXPANDER — jadwal accordion */
[data-testid="stExpander"] {
    background:#fff !important;
    border:1.5px solid #E4E6F8 !important;
    border-radius:16px !important;
    overflow:hidden !important;
    box-shadow:none !important;
}
[data-testid="stExpander"] summary {
    font-family:'Space Grotesk',sans-serif !important;
    font-size:13px !important; font-weight:700 !important;
    color:#3730A3 !important;
    padding:12px 16px !important;
    background:linear-gradient(135deg,#EEF2FF,#F5F3FF) !important;
}
[data-testid="stExpander"] summary:hover { background:#E0E7FF !important; }
[data-testid="stExpander"] > div > div { padding:0 !important; }

/* REVIEW CARD */
.rv-card { background:#fff; border:1.5px solid #E4E6F8; border-radius:14px; padding:12px 14px; margin-bottom:8px; }
.rv-top  { display:flex; align-items:center; justify-content:space-between; margin-bottom:6px; }
.rv-stars { font-size:13px; letter-spacing:-1px; }
.rv-meta  { font-size:10px; color:#9EA6C8; }
.rv-text  { font-size:12.5px; color:#3D4270; line-height:1.6; }

/* TOMBOL UMUM */
[data-testid="stButton"] > button {
    width:100% !important;
    background:linear-gradient(135deg,#5850EC 0%,#7C6FF7 100%) !important;
    color:#fff !important; border:none !important;
    font-size:14px !important; font-weight:700 !important;
    height:50px !important; border-radius:14px !important;
    box-shadow:0 4px 16px rgba(88,80,236,.28) !important;
    transition:all .18s !important; margin-top:0 !important;
}
[data-testid="stButton"] > button:hover {
    background:linear-gradient(135deg,#4740D4 0%,#6C5FF5 100%) !important;
    box-shadow:0 8px 24px rgba(88,80,236,.38) !important;
}

/* FORM CARDS - sama style dengan card Kantin */
.form-card {
    background: #ffffff;
    border: 1.5px solid #E4E6F8;
    border-radius: 16px;
    overflow: hidden;
    margin-bottom: 14px;
    box-shadow: 0 2px 12px rgba(88,80,236,.08);
}
.form-card-head {
    background: #ffffff;
    border-bottom: 1.5px solid #ECEEF8;
    padding: 12px 18px;
    display: flex;
    align-items: center;
    gap: 8px;
}
.form-card-head-txt {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 11px; font-weight: 700;
    color: #4338CA; text-transform: uppercase; letter-spacing: .08em;
}
.form-card-body {
    padding: 14px 18px 16px;
}

/* FORM HALAMAN REVIEW */
.form-section { background:#fff; border:1.5px solid #E4E6F8; border-radius:16px; overflow:hidden; margin-bottom:14px; }
.form-section-head {
    background: #ffffff;
    border-bottom: 1.5px solid #ECEEF8;
    padding: 12px 18px;
    display: flex;
    align-items: center;
    gap: 8px;
}
.form-section-head-txt {
    font-family:'Space Grotesk',sans-serif; font-size:11px; font-weight:700;
    color:#4338CA; text-transform:uppercase; letter-spacing:.08em;
}
.form-section-body { padding:12px 18px 16px; }

/* stFeedback global — detail diatur di bagian fcard di bawah */

.stTextArea textarea {
    background:#F8F9FF !important; border:1.5px solid #E0E4F8 !important; border-radius:12px !important;
    color:#1A1B2E !important; font-family:'Plus Jakarta Sans',sans-serif !important;
    font-size:13.5px !important; line-height:1.65 !important; padding:11px 13px !important; resize:none !important;
}
.stTextArea textarea::placeholder { color:#9EA6C8 !important; font-style:italic; }
.stTextArea textarea:focus { border-color:#5850EC !important; background:#fff !important; box-shadow:0 0 0 3px rgba(88,80,236,.12) !important; }
.stTextArea label { display:none !important; }
.stTextArea { margin:0 !important; }

/* BANNER KANTIN TERPILIH */
.kantin-card-selected {
    background: #ffffff;
    border: 1.5px solid #E4E6F8;
    border-radius: 16px 16px 0 0;
    padding: 16px 18px;
    display: flex;
    align-items: center;
    margin-top: 20px;
    margin-bottom: 0;
    box-shadow: 0 2px 10px rgba(88,80,236,.07);
}
.kantin-card-left { display:flex; align-items:center; gap:12px; }
.sel-banner-icon { font-size:32px; flex-shrink:0; }
.sel-banner-name { font-family:'Space Grotesk',sans-serif; font-size:15px; font-weight:700; color:#1A1B2E; }
.sel-banner-sub  { font-size:11px; color:#6366F1; font-weight:500; margin-top:2px; }

/* Tombol Ganti menyatu di bawah kantin card */
div:has(.kantin-card-selected) + div [data-testid="stButton"] > button {
    border-radius: 0 0 16px 16px !important;
    border: 1.5px solid #E4E6F8 !important;
    border-top: 1px solid #EEF0FB !important;
    background: linear-gradient(135deg,#5850EC,#7C6FF7) !important;
    height: 44px !important;
    margin-top: 0 !important;
    margin-bottom: 20px !important;
    box-shadow: 0 4px 14px rgba(88,80,236,.22) !important;
}
div:has(.kantin-card-selected) { margin-bottom: 0 !important; }
div:has(.kantin-card-selected) + div { margin-top: 0 !important; }

/* SUCCESS */
.sukses { background:linear-gradient(135deg,#ECFDF5,#F0FDF4); border:1.5px solid #6EE7B7; border-radius:20px; padding:36px 20px; text-align:center; margin:14px 0; }
.sukses h2 { font-family:'Space Grotesk',sans-serif; font-size:21px; font-weight:700; color:#065F46; margin:12px 0 6px; }
.sukses p  { font-size:13px; color:#6B7280; line-height:1.6; margin:0; }

[data-testid="stAlert"] { border-radius:12px !important; font-size:13px !important; margin-top:8px !important; }
.footer-txt { text-align:center; font-size:10px; color:#B0B8D4; letter-spacing:.4px; margin-top:20px; padding-bottom:10px; }
.no-review  { text-align:center; padding:18px 0; font-size:13px; color:#9EA6C8; }

/* FIX SPACING UI */
.sec-div{margin:12px 0 18px!important;}
.kcard-outer{margin-bottom:0!important;}
.kcard-body{padding:18px 16px 20px!important;}
.kcard-desc{margin:0 0 18px!important;}
.kcard-menu-lbl{margin-bottom:12px!important;}
.kcard-menu-grid{gap:10px!important;margin-bottom:18px!important;}
.kcard-menu-item{padding:10px 12px!important;}
.element-container:has(.kcard-outer){margin-bottom:22px!important;}
[data-testid="stButton"] > button{margin-top:8px!important;}

/* FINAL FIX */
.element-container:has(.kcard-outer){margin-bottom:0!important;}
[data-testid="stButton"] > button{margin-top:0!important;}
div[data-testid="stVerticalBlock"] > div:has(.kcard-outer){margin-bottom:0!important;}
.kantin-spacer{height:28px!important;}

/* === PURE CARD — 100% HTML, tidak bergantung container Streamlit === */
.pure-card {
    background: #ffffff;
    border: 1.5px solid #E4E6F8;
    border-radius: 16px;
    overflow: hidden;
    box-shadow: 0 2px 12px rgba(88,80,236,.08);
    margin-bottom: 0;
}
.pure-card-head {
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 12px 18px;
    border-bottom: 1.5px solid #ECEEF8;
    background: #ffffff;
}
.pure-card-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 11px; font-weight: 700;
    color: #4338CA; text-transform: uppercase; letter-spacing: .08em;
}
.pure-card-body {
    padding: 14px 18px 16px;
}
.star-display {
    font-size: 30px;
    letter-spacing: 4px;
    line-height: 1;
    padding: 4px 0 2px;
}
.star-hint {
    font-size: 11px;
    color: #9EA6C8;
    margin-top: 6px;
}
/* ── Kepuasan card ── */
.kepuasan-wrap { margin-bottom: 0 !important; }
.kepuasan-header {
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 12px 18px;
    background: #ffffff;
    border: 1.5px solid #E4E6F8;
    border-bottom: 1.5px solid #ECEEF8;
    border-radius: 16px 16px 0 0;
    box-shadow: none;
}
.element-container:has(.kepuasan-wrap) {
    margin-bottom: 0 !important;
    padding-bottom: 0 !important;
}
.element-container:has([data-testid="stFeedback"]) {
    background: #ffffff !important;
    border: 1.5px solid #E4E6F8 !important;
    border-top: none !important;
    border-radius: 0 0 16px 16px !important;
    padding: 14px 18px 18px !important;
    margin-top: 0 !important;
    margin-bottom: 14px !important;
    box-shadow: 0 2px 12px rgba(88,80,236,.08) !important;
    width: 100% !important;
    display: block !important;
    box-sizing: border-box !important;
}
div[data-testid="stFeedback"] {
    padding: 0 !important;
    width: 100% !important;
    display: flex !important;
    gap: 8px !important;
}
div[data-testid="stFeedback"] svg {
    width: 34px !important;
    height: 34px !important;
    flex-shrink: 0 !important;
}




/* TextArea card */
.element-container:has(.stTextArea) {
    background: #ffffff !important;
    border: 1.5px solid #E4E6F8 !important;
    border-top: none !important;
    border-radius: 0 0 16px 16px !important;
    padding: 12px 14px 14px !important;
    margin: -2px 0 14px 0 !important;
    box-shadow: 0 2px 12px rgba(88,80,236,.08) !important;
}
.stTextArea { margin: 0 !important; }
.stTextArea label { display: none !important; }
.stTextArea textarea {
    background: #F8F9FF !important; border: 1.5px solid #E0E4F8 !important;
    border-radius: 12px !important; color: #1A1B2E !important;
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    font-size: 13.5px !important; line-height: 1.65 !important;
    padding: 11px 13px !important; resize: none !important;
}
.stTextArea textarea::placeholder { color: #9EA6C8 !important; font-style: italic; }
.stTextArea textarea:focus { border-color: #5850EC !important; background: #fff !important; box-shadow: 0 0 0 3px rgba(88,80,236,.12) !important; }

[data-testid="stButton"] > button { margin-top: 16px !important; }


</style>
""", unsafe_allow_html=True)

st.markdown(f'<style>.hero-bg {{ position:absolute; inset:0; {bg_style} }}</style>', unsafe_allow_html=True)

# ── Session State ─────────────────────────────────────────────────────────────
model_data = load_model()
if "submitted"         not in st.session_state: st.session_state.submitted         = False
if "kantin_dipilih"    not in st.session_state: st.session_state.kantin_dipilih    = None
if "show_all_comments" not in st.session_state: st.session_state.show_all_comments = False

def get_stats(reviews, kantin_name):
    r = [x for x in reviews if x.get("kantin") == kantin_name]
    if not r: return {"count": 0, "avg": 0.0}
    return {"count": len(r), "avg": sum(x.get("rating", 0) for x in r) / len(r)}

def stars_html(rating, max_s=5):
    full = int(round(rating))
    return "⭐" * full + "☆" * (max_s - full)

def sec_div(label):
    st.markdown(
        f'<div class="sec-div"><div class="sec-div-line"></div>'
        f'<div class="sec-div-txt">{label}</div>'
        f'<div class="sec-div-line"></div></div>',
        unsafe_allow_html=True
    )

# ── Topbar ────────────────────────────────────────────────────────────────────
kantin_label = st.session_state.kantin_dipilih or "Pilih Kantin"
st.markdown(
    f'<div class="topbar">'
    f'<div class="topbar-left">{LOGO_SVG}<span class="topbar-name">SmartKantin</span></div>'
    f'<span class="topbar-badge">📍 {kantin_label}</span>'
    f'</div>',
    unsafe_allow_html=True
)

# ── Hero ──────────────────────────────────────────────────────────────────────
st.markdown(
    '<div class="hero"><div class="hero-bg"></div><div class="hero-ov"></div>'
    '<div class="hero-body"><div class="hero-icon">🍽️</div>'
    '<h1>Review Kantin FMIPA</h1>'
    '<p>Universitas Halu Oleo · Kendari</p>'
    '<span class="hero-badge">⭐ Bagikan Pengalamanmu</span>'
    '</div></div>',
    unsafe_allow_html=True
)

# ══════════════════════════════════════════════════════════════════════════════
# SUKSES PAGE
# ══════════════════════════════════════════════════════════════════════════════
if st.session_state.submitted:
    st.markdown(
        f'<div class="sukses">{CHECK_SVG}<h2>Terima Kasih! 🎉</h2>'
        f'<p>Review kamu untuk <strong>{st.session_state.kantin_dipilih}</strong> berhasil dikirim.<br>'
        f'Pendapatmu sangat berarti untuk kemajuan kantin kami.</p></div>',
        unsafe_allow_html=True
    )
    if st.button("⬅️  Kirim Review Lagi"):
        st.session_state.submitted      = False
        st.session_state.kantin_dipilih = None
        st.rerun()
    st.markdown('<div class="footer-txt">SmartKantin FMIPA UHO · Sistem Evaluasi Kantin</div>', unsafe_allow_html=True)
    st.stop()

# ══════════════════════════════════════════════════════════════════════════════
# HALAMAN UTAMA
# ══════════════════════════════════════════════════════════════════════════════
if st.session_state.kantin_dipilih is None:
    all_reviews = load_reviews()
    s1 = get_stats(all_reviews, "Kantin A")
    s2 = get_stats(all_reviews, "Kantin B")

    KANTIN_INFO = {
        "Kantin A": {
            "display": "Kantin A",
            "icon": "🍜", "lokasi": "Gedung FMIPA Barat",
            "menu": [("🍜","Mie Ayam"),("🍚","Nasi Campur"),("🥤","Es Teh Manis"),("🍳","Gorengan")],
            "deskripsi": "Andalan mahasiswa sejak 2015. Terkenal dengan harga terjangkau dan porsi besar.",
        },
        "Kantin B": {
            "display": "Kantin B",
            "icon": "🍱", "lokasi": "Gedung FMIPA Timur",
            "menu": [("🍱","Nasi Kotak"),("🥗","Gado-gado"),("☕","Kopi & Minuman"),("🥪","Roti & Snack")],
            "deskripsi": "Pilihan menu lebih beragam, suasana nyaman untuk belajar sambil makan.",
        },
    }

    sec_div("🏪 Pilih Kantin")

    for k_name, info in KANTIN_INFO.items():
        s       = s1 if k_name == "Kantin A" else s2
        avg_str = f"{s['avg']:.1f}" if s["count"] > 0 else "–"
        count   = s["count"]
        menu_items = "".join(
            f'<div class="kcard-menu-item"><span>{em}</span><span>{nm}</span></div>'
            for em, nm in info["menu"]
        )

        # Card HTML (tanpa tombol, tombol dirender terpisah via Streamlit)
        card_html = (
            f'<div class="kcard-outer">'
              f'<div class="kcard-head">'
                f'<span class="kcard-emoji">{info["icon"]}</span>'
                f'<div class="kcard-info">'
                  f'<div class="kcard-name">{info["display"]}</div>'
                  f'<div class="kcard-loc">📍 {info["lokasi"]}</div>'
                f'</div>'
                f'<div class="kcard-stat">'
                  f'<div class="kcard-rating">{avg_str}</div>'
                  f'<div class="kcard-count">{"Belum ada ulasan" if count == 0 else f"{count} ulasan"}</div>'
                f'</div>'
              f'</div>'
              f'<div class="kcard-body">'
                f'<p class="kcard-desc">{info["deskripsi"]}</p>'
                f'<div class="kcard-menu-lbl">Menu Populer</div>'
                f'<div class="kcard-menu-grid">{menu_items}</div>'
              f'</div>'
            f'</div>'
        )
        st.markdown(card_html, unsafe_allow_html=True)


        btn_key = "btn_k1" if k_name == "Kantin A" else "btn_k2"
        if st.button(f"{info['icon']}  Ulas {info['display']} Sekarang", use_container_width=True, key=btn_key):
            st.session_state.kantin_dipilih = k_name
            st.rerun()
        st.markdown('<div class="kantin-spacer"></div>', unsafe_allow_html=True)

    # ── Jadwal Operasional ──
    sec_div("🕐 Jadwal Operasional")
    with st.expander("📋  Lihat Jadwal Operasional Kantin", expanded=False):
        st.markdown(
            '<div style="margin:-4px -12px -8px;">'
            '<div class="jadwal-row"><span class="jadwal-day">Senin – Jumat</span><span class="jadwal-time">07.00 – 16.00 WITA</span></div>'
            '<div class="jadwal-row"><span class="jadwal-day">Sabtu</span><span class="jadwal-time">07.00 – 13.00 WITA</span></div>'
            '<div class="jadwal-row"><span class="jadwal-day">Minggu &amp; Hari Libur</span><span class="jadwal-tutup">Tutup</span></div>'
            '</div>',
            unsafe_allow_html=True
        )

    # ── Komentar ──
    sec_div("💬 Komentar")

    # Filter kantin — selectbox compact
    pilihan_kantin = ["Semua", "Kantin A", "Kantin B"]
    idx_default = pilihan_kantin.index(st.session_state.get("filter_kantin", "Semua"))
    filter_terpilih = st.selectbox(
        "Filter Kantin", pilihan_kantin,
        index=idx_default, key="filter_kantin_sel",
        label_visibility="collapsed"
    )
    if filter_terpilih != st.session_state.get("filter_kantin", "Semua"):
        st.session_state.filter_kantin = filter_terpilih
        st.session_state.show_all_comments = False
        st.rerun()

    st.markdown("<div style='height:4px'></div>", unsafe_allow_html=True)

    # Terapkan filter
    if filter_terpilih == "Semua":
        filtered = sorted(all_reviews, key=lambda x: x.get("waktu", ""), reverse=True)
    else:
        filtered = sorted(
            [r for r in all_reviews if r.get("kantin") == filter_terpilih],
            key=lambda x: x.get("waktu", ""), reverse=True
        )

    LIMIT    = 3
    show_all = st.session_state.show_all_comments
    tampil   = filtered if show_all else filtered[:LIMIT]
    if tampil:
        for rv in tampil:
            st.markdown(
                '<div class="rv-card">'
                '<div class="rv-top">'
                f'<span class="rv-stars">{stars_html(rv.get("rating", 0))}</span>'
                f'<span class="rv-meta">🏪 {rv.get("kantin","")} · {rv.get("waktu","")[:10]}</span>'
                '</div>'
                f'<div class="rv-text">{rv.get("komentar","")[:120]}{"..." if len(rv.get("komentar","")) > 120 else ""}</div>'
                '</div>',
                unsafe_allow_html=True
            )
        if len(filtered) > LIMIT:
            if not show_all:
                if st.button(f"💬  Lihat {len(filtered) - LIMIT} Komentar Lainnya", use_container_width=True, key="btn_more"):
                    st.session_state.show_all_comments = True
                    st.rerun()
            else:
                if st.button("🔼  Sembunyikan", use_container_width=True, key="btn_less"):
                    st.session_state.show_all_comments = False
                    st.rerun()
    else:
        lbl = filter_terpilih
        msg = (f"✍️ Belum ada komentar untuk {lbl}." if lbl != "Semua"
               else "✍️ Belum ada komentar. Jadilah yang pertama!")
        st.markdown(f'<div class="no-review">{msg}</div>', unsafe_allow_html=True)

    st.markdown('<div class="footer-txt">SmartKantin FMIPA UHO · Sistem Evaluasi Kantin</div>', unsafe_allow_html=True)
    st.stop()

# ══════════════════════════════════════════════════════════════════════════════
# HALAMAN FORM REVIEW
# ══════════════════════════════════════════════════════════════════════════════
kantin_name = st.session_state.kantin_dipilih
icon_map    = {"Kantin A": "🍜", "Kantin B": "🍱"}
icon        = icon_map.get(kantin_name, "🍽️")

st.markdown(
    f'<div class="kantin-card-selected">'
    f'  <div class="kantin-card-left">'
    f'    <span class="sel-banner-icon">{icon}</span>'
    f'    <div>'
    f'      <div class="sel-banner-name">{kantin_name}</div>'
    f'      <div class="sel-banner-sub">FMIPA · Universitas Halu Oleo</div>'
    f'    </div>'
    f'  </div>'
    f'</div>',
    unsafe_allow_html=True
)
if st.button("🔄 Ganti", key="btn_ganti", use_container_width=True):
    st.session_state.kantin_dipilih = None
    st.rerun()

# ── Card Tingkat Kepuasan ─────────────────────────────────────────────────────
if "star_rating" not in st.session_state:
    st.session_state["star_rating"] = 0

def _simpan_bintang():
    val = st.session_state.get("star_feedback")
    if val is not None:
        st.session_state["star_rating"] = val + 1

st.markdown("""
<div class="kepuasan-wrap">
  <div class="kepuasan-header">
    <span>🌟</span><span class="pure-card-title">Tingkat Kepuasan</span>
  </div>
</div>
""", unsafe_allow_html=True)
st.feedback("stars", key="star_feedback", on_change=_simpan_bintang)

rating = st.session_state["star_rating"] if st.session_state["star_rating"] > 0 else None

# ── Card Komentar ─────────────────────────────────────────────────────────────
st.markdown("""
<div class="pure-card" style="margin-top:14px">
  <div class="pure-card-head"><span>💬</span><span class="pure-card-title">Komentar Kamu</span></div>
</div>
""", unsafe_allow_html=True)
komentar = st.text_area(
    label="komentar",
    placeholder='Ceritakan pengalamanmu...\n"Makanannya enak dan harganya terjangkau!"',
    height=110,
    label_visibility="collapsed",
)

st.markdown('<div style="height:8px"></div>', unsafe_allow_html=True)
if st.button("📤  Kirim Ulasan Sekarang"):
    if not rating:
        st.error("⚠️  Pilih rating bintang terlebih dahulu!")
    elif not komentar.strip():
        st.error("⚠️  Komentar tidak boleh kosong!")
    else:
        sentimen, skor = analyze_sentiment(komentar.strip(), model_data)
        bintang        = int(rating)
        reviews        = load_reviews()
        reviews.append({
            "kantin": kantin_name, "rating": bintang,
            "komentar": komentar.strip(), "sentimen": sentimen,
            "skor": skor, "waktu": datetime.now().strftime("%Y-%m-%d %H:%M"),
        })
        save_reviews(reviews)
        # DEBUG - tampil di terminal untuk verifikasi
        from utils import DATA_FILE as _DF
        import os as _os
        print(f"[DEBUG mahasiswa] Review disimpan ke: {_DF}")
        print(f"[DEBUG mahasiswa] File ada: {_os.path.exists(_DF)}")
        print(f"[DEBUG mahasiswa] Total review sekarang: {len(reviews)}")
        st.session_state.submitted      = True
        st.session_state['star_rating'] = 0
        # Reset widget feedback supaya bersih saat review berikutnya
        if 'star_feedback' in st.session_state:
            del st.session_state['star_feedback']
        st.rerun()

st.markdown('<div class="footer-txt">SmartKantin FMIPA UHO · Sistem Evaluasi Kantin</div>', unsafe_allow_html=True)
