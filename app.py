"""
SmartKantin FMIPA UHO — Single App
Jalankan: streamlit run app.py --server.port 8501

Routing:
  /?kantin=A          → halaman review Kantin A
  /?kantin=B          → halaman review Kantin B
  /?page=admin        → halaman login admin
  /?page=admin&...    → dashboard admin (jika sudah login)
"""
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import qrcode, io, socket, json as _json, base64, os
from datetime import datetime
from utils import (
    load_reviews, save_reviews, analyze_sentiment, load_model,
    register_user, login_user, load_users
)

# ── Deteksi halaman dari query param ──────────────────────────────────────────
params    = st.query_params
PAGE      = params.get("page", "").lower()       # "admin" atau kosong
KANTIN_QP = params.get("kantin", "").upper()     # "A", "B", atau kosong
IS_ADMIN  = (PAGE == "admin")

# ── Page config ───────────────────────────────────────────────────────────────
if IS_ADMIN:
    st.set_page_config(
        page_title="Admin – SmartKantin FMIPA UHO",
        page_icon="🔐",
        layout="wide",
        initial_sidebar_state="expanded",
    )
else:
    st.set_page_config(
        page_title="Review Kantin FMIPA UHO",
        page_icon="🥗",
        layout="centered",
    )

# ══════════════════════════════════════════════════════════════════════════════
#  HALAMAN MAHASISWA
# ══════════════════════════════════════════════════════════════════════════════
if not IS_ADMIN:

    def get_img_b64(path):
        try:
            with open(path, "rb") as f:
                return base64.b64encode(f.read()).decode()
        except Exception:
            return None

    script_dir = os.path.dirname(os.path.abspath(__file__))
    img_b64    = get_img_b64(os.path.join(script_dir, "uho.jpg"))
    bg_style   = (f"background-image:url('data:image/jpeg;base64,{img_b64}');"
                  "background-size:cover;background-position:center 40%;filter:brightness(0.38);") \
                 if img_b64 else "background:linear-gradient(135deg,#5850EC,#8B5CF6);"

    LOGO_SVG  = """<svg width="28" height="28" viewBox="0 0 32 32" fill="none"><rect width="32" height="32" rx="9" fill="url(#lg)"/><path d="M9 10.5C9 9.7 9.7 9 10.5 9S12 9.7 12 10.5V14c0 1.1-.9 2-2 2s-2-.9-2-2V10.5Z" fill="white" opacity=".9"/><path d="M10.5 9V7.5" stroke="white" stroke-width="1.5" stroke-linecap="round"/><path d="M16 9c0 0-2 2-2 4.5 0 1.9.9 3.5 2 3.5s2-1.6 2-3.5c0-2.5-2-4.5-2-4.5Z" fill="white" opacity=".9"/><path d="M16 17v6M10.5 16v7" stroke="white" stroke-width="1.8" stroke-linecap="round"/><path d="M22 9v4c0 1.7-1 3-2 3M24 9v4c0 1.7-1 3-2 3" stroke="white" stroke-width="1.5" stroke-linecap="round"/><path d="M23 16v7" stroke="white" stroke-width="1.8" stroke-linecap="round"/><defs><linearGradient id="lg" x1="0" y1="0" x2="32" y2="32" gradientUnits="userSpaceOnUse"><stop offset="0%" stop-color="#5850EC"/><stop offset="100%" stop-color="#8B5CF6"/></linearGradient></defs></svg>"""
    CHECK_SVG = """<svg width="64" height="64" viewBox="0 0 64 64" fill="none"><circle cx="32" cy="32" r="32" fill="#ECFDF5"/><circle cx="32" cy="32" r="20" fill="#10B981"/><path d="M22 32L28 38L42 26" stroke="white" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/></svg>"""

    st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=Space+Grotesk:wght@500;600;700&display=swap');
*,*::before,*::after{{box-sizing:border-box;}}
html,body,[data-testid="stAppViewContainer"],[data-testid="stAppViewContainer"]>.main{{
    font-family:'Plus Jakarta Sans',sans-serif!important;background:#ECEEFF!important;}}
[data-testid="stHeader"],#MainMenu,footer,header,.stDeployButton{{display:none!important;}}
.block-container{{max-width:430px!important;padding:16px 14px 80px!important;margin:0 auto!important;}}
[data-testid="stVerticalBlock"]{{gap:0!important;}}
.element-container{{margin:0!important;padding:0!important;min-height:0!important;}}
.element-container:empty{{display:none!important;}}
.topbar{{display:flex;align-items:center;justify-content:space-between;background:#fff;
    border:1px solid rgba(88,80,236,.12);border-radius:14px;padding:10px 14px;
    margin-bottom:12px;box-shadow:0 2px 12px rgba(88,80,236,.08);}}
.topbar-left{{display:flex;align-items:center;gap:8px;}}
.topbar-name{{font-family:'Space Grotesk',sans-serif;font-size:15px;font-weight:700;color:#1A1B2E;}}
.topbar-badge{{display:inline-flex;align-items:center;gap:4px;background:#EEF2FF;
    border:1px solid #C7D2FE;border-radius:20px;padding:5px 12px;
    font-size:12px;font-weight:600;color:#5850EC;}}
.hero{{border-radius:22px;overflow:hidden;position:relative;height:200px;
    margin-bottom:12px;box-shadow:0 8px 30px rgba(0,0,0,.18);}}
.hero-bg{{position:absolute;inset:0;{bg_style}}}
.hero-ov{{position:absolute;inset:0;background:linear-gradient(160deg,rgba(88,80,236,.4) 0%,rgba(10,5,40,.75) 100%);}}
.hero-body{{position:relative;z-index:2;height:100%;display:flex;flex-direction:column;
    align-items:center;justify-content:center;text-align:center;padding:20px;}}
.hero-icon{{width:46px;height:46px;background:rgba(255,255,255,.15);
    border:1.5px solid rgba(255,255,255,.3);border-radius:13px;
    display:flex;align-items:center;justify-content:center;font-size:22px;margin-bottom:10px;}}
.hero h1{{font-family:'Space Grotesk',sans-serif;font-size:21px;font-weight:700;color:#fff;
    margin-bottom:4px;text-shadow:0 2px 10px rgba(0,0,0,.5);}}
.hero p{{font-size:12px;color:rgba(255,255,255,.82);margin-bottom:10px;}}
.hero-badge{{display:inline-flex;align-items:center;gap:5px;background:rgba(255,255,255,.15);
    border:1px solid rgba(255,255,255,.3);border-radius:20px;padding:5px 14px;
    font-size:12px;font-weight:600;color:rgba(255,255,255,.95);}}
.sec-top{{background:#fff;border:1.5px solid #DDE0F2;border-bottom:none;
    border-radius:16px 16px 0 0;padding:13px 18px 11px 20px;
    display:flex;align-items:center;gap:8px;margin-top:10px;}}
.sec-top-emoji{{font-size:16px;line-height:1;flex-shrink:0;}}
.sec-top-txt{{font-family:'Space Grotesk',sans-serif;font-size:11px;font-weight:700;
    color:#6E74A4;letter-spacing:.08em;text-transform:uppercase;white-space:nowrap;}}
.stSelectbox{{margin:0!important;background:#fff;border:1.5px solid #DDE0F2;
    border-top:none;border-radius:0 0 16px 16px;padding:8px 14px 14px!important;}}
.stSelectbox label{{display:none!important;}}
.stSelectbox [data-baseweb="select"]>div{{background:#F2F3FB!important;
    border:1.5px solid #CDD0EC!important;border-radius:11px!important;
    color:#1A1B2E!important;font-size:14px!important;padding-left:12px!important;}}
.element-container:has(.stFeedback){{background:#fff!important;
    border:1.5px solid #DDE0F2!important;border-top:none!important;
    border-radius:0 0 16px 16px!important;padding:8px 14px 14px!important;
    margin:0!important;width:100%!important;}}
.stFeedback{{background:transparent!important;border:none!important;padding:0!important;margin:0!important;}}
.stFeedback>div{{display:flex!important;gap:6px!important;}}
.stFeedback button{{font-size:32px!important;background:transparent!important;border:none!important;
    padding:2px!important;color:#C8CCEC!important;min-width:unset!important;
    min-height:unset!important;width:auto!important;height:auto!important;
    line-height:1!important;box-shadow:none!important;transition:color .15s,transform .15s!important;}}
.stFeedback button:hover{{color:#F59E0B!important;transform:scale(1.2)!important;background:transparent!important;}}
.stFeedback button[aria-checked="true"]{{color:#F59E0B!important;}}
.stTextArea{{margin:0!important;background:#fff;border:1.5px solid #DDE0F2;
    border-top:none;border-radius:0 0 16px 16px;padding:8px 14px 14px!important;}}
.stTextArea label{{display:none!important;}}
.stTextArea textarea{{background:#F2F3FB!important;border:1.5px solid #CDD0EC!important;
    border-radius:12px!important;color:#1A1B2E!important;
    font-family:'Plus Jakarta Sans',sans-serif!important;
    font-size:14px!important;line-height:1.65!important;padding:12px 14px!important;
    resize:none!important;margin:0!important;}}
.stTextArea textarea::placeholder{{color:#9EA6C8!important;font-style:italic;}}
.stTextArea textarea:focus{{border-color:#5850EC!important;background:#fff!important;
    box-shadow:0 0 0 3px rgba(88,80,236,.12)!important;outline:none!important;}}
[data-testid="stButton"]>button{{width:100%!important;
    background:linear-gradient(135deg,#5850EC 0%,#7C6FF7 100%)!important;
    color:#fff!important;border:none!important;font-family:'Plus Jakarta Sans',sans-serif!important;
    font-size:15px!important;font-weight:700!important;height:54px!important;
    border-radius:16px!important;box-shadow:0 6px 20px rgba(88,80,236,.35)!important;
    transition:all .18s!important;margin-top:8px!important;}}
[data-testid="stButton"]>button:hover{{transform:translateY(-2px)!important;
    box-shadow:0 10px 28px rgba(88,80,236,.45)!important;}}
.sukses{{background:linear-gradient(135deg,#ECFDF5,#F0FDF4);border:1.5px solid #6EE7B7;
    border-radius:22px;padding:40px 24px;text-align:center;margin:16px 0;}}
.sukses h2{{font-family:'Space Grotesk',sans-serif;font-size:22px;font-weight:700;
    color:#065F46;margin:14px 0 8px;}}
.sukses p{{font-size:14px;color:#6B7280;line-height:1.6;}}
[data-testid="stAlert"]{{border-radius:12px!important;font-size:13px!important;margin-top:8px!important;}}

.footer-txt{{text-align:center;font-size:11px;color:#A8B0CC;letter-spacing:.4px;margin-top:24px;}}
.kantin-card{display:flex;justify-content:space-between;align-items:center;background:#fff;border:1.5px solid #5850EC;border-radius:16px;padding:12px 14px;margin-bottom:12px;}
.kantin-info{font-weight:700;color:#374151;}
.kantin-sub{font-size:11px;color:#6b7280;}
.ganti-btn{background:#6D5EF5;color:white;padding:12px 16px;border-radius:12px;font-weight:700;}
.rating-card,.comment-card{background:#fff;border:1.5px solid #DDE0F2;border-radius:16px;padding-bottom:12px;margin-bottom:12px;}
.rating-card .sec-top,.comment-card .sec-top{margin-top:0;}
.element-container:has(.stFeedback), .stTextArea{border:none!important;background:transparent!important;padding:10px 14px 14px!important;}
</style>
""", unsafe_allow_html=True)

    model_data  = load_model()
    kantin_name = f"Kantin {KANTIN_QP}" if KANTIN_QP in ["A","B"] else None

    st.markdown(f"""
<div class="topbar">
  <div class="topbar-left">{LOGO_SVG}<span class="topbar-name">SmartKantin</span></div>
  <span class="topbar-badge">📍 {kantin_name or "Pilih Kantin"}</span>
</div>""", unsafe_allow_html=True)

    st.markdown(f"""
<div class="hero">
  <div class="hero-bg"></div><div class="hero-ov"></div>
  <div class="hero-body">
    <div class="hero-icon">🍽️</div>
    <h1>Review Kantin FMIPA</h1>
    <p>Universitas Halu Oleo · Kendari, Sulawesi Tenggara</p>
    <span class="hero-badge">⭐ Bagikan Pengalamanmu</span>
  </div>
</div>""", unsafe_allow_html=True)

    
if kantin_name:
    st.markdown(f"""
    <div class="kantin-card">
      <div>
        <div class="kantin-info">🍜 &nbsp; {kantin_name}</div>
        <div class="kantin-sub">FMIPA · Universitas Halu Oleo</div>
      </div>
      <div class="ganti-btn">🔄 Ganti</div>
    </div>""", unsafe_allow_html=True)

    if "submitted" not in st.session_state:
        st.session_state.submitted = False

    if st.session_state.submitted:
        st.markdown(f"""<div class="sukses">{CHECK_SVG}
        <h2>Terima Kasih! 🎉</h2>
        <p>Review kamu sudah berhasil dikirim.<br>Pendapatmu sangat berarti untuk kemajuan kantin kami.</p>
        </div>""", unsafe_allow_html=True)
        if st.button("⬅️  Kirim Review Lagi"):
            st.session_state.submitted = False
            st.rerun()
        st.markdown('<div class="footer-txt">SmartKantin FMIPA UHO · Sistem Evaluasi Kantin</div>', unsafe_allow_html=True)
        st.stop()

    if not kantin_name:
        st.markdown('<div class="sec-top"><span class="sec-top-emoji">📍</span><span class="sec-top-txt">Lokasi Kantin</span></div>', unsafe_allow_html=True)
        kantin_name = st.selectbox("kantin", ["Kantin A","Kantin B"], label_visibility="collapsed")

    st.markdown('<div class="rating-card"><div class="sec-top"><span class="sec-top-emoji">🌟</span><span class="sec-top-txt">Tingkat Kepuasan</span></div>', unsafe_allow_html=True)
    rating = st.feedback("stars", key="rating")
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="comment-card"><div class="sec-top"><span class="sec-top-emoji">💬</span><span class="sec-top-txt">Komentar Kamu</span></div>', unsafe_allow_html=True)
    komentar = st.text_area(
        label="komentar",
        placeholder='Ceritakan pengalamanmu di kantin ini...\n"Makanannya enak dan harganya terjangkau!"',
        height=110,
        label_visibility="collapsed",
    )
    st.markdown('</div>', unsafe_allow_html=True)

    if st.button("📤  Kirim Ulasan Sekarang"):
        if not komentar.strip():
            st.error("⚠️  Komentar tidak boleh kosong!")
        elif rating is None:
            st.error("⚠️  Pilih rating bintang terlebih dahulu!")
        else:
            sentimen, skor = analyze_sentiment(komentar.strip(), model_data)
            bintang = int(rating) + 1
            reviews = load_reviews()
            reviews.append({
                "kantin": kantin_name, "rating": bintang,
                "komentar": komentar.strip(), "sentimen": sentimen,
                "skor": skor, "waktu": datetime.now().strftime("%Y-%m-%d %H:%M"),
            })
            save_reviews(reviews)
            st.session_state.submitted = True
            st.rerun()

    st.markdown('<div class="footer-txt">SmartKantin FMIPA UHO · Sistem Evaluasi Kantin</div>', unsafe_allow_html=True)
    st.stop()


# ══════════════════════════════════════════════════════════════════════════════
#  HALAMAN ADMIN  (?page=admin)
# ══════════════════════════════════════════════════════════════════════════════

# ── CSS Admin ─────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Syne:wght@700;800&display=swap');
*,*::before,*::after{box-sizing:border-box;}
html,body{font-family:'Inter',sans-serif!important;}
[data-testid="stHeader"]{display:none!important;}
#MainMenu{display:none!important;}
footer{display:none!important;}
.stDeployButton{display:none!important;}
[data-testid="stAppViewContainer"]{background:#F4F6FB!important;}

[data-testid="stSidebar"]{background:#111827!important;border-right:none!important;min-width:230px!important;}
[data-testid="stSidebarContent"]{padding:0!important;background:#111827!important;}
[data-testid="stSidebar"] [data-testid="stRadio"]>label{display:none!important;}
[data-testid="stSidebar"] [data-testid="stRadio"]>div{flex-direction:column!important;gap:2px!important;padding:0 12px!important;background:transparent!important;}
[data-testid="stSidebar"] [data-testid="stRadio"]>div>label{display:flex!important;align-items:center!important;padding:11px 14px!important;border-radius:10px!important;cursor:pointer!important;background:transparent!important;border:none!important;}
[data-testid="stSidebar"] [data-testid="stRadio"]>div>label:hover{background:rgba(255,255,255,0.07)!important;}
[data-testid="stSidebar"] [data-testid="stRadio"]>div>label>div:first-child{display:none!important;}
[data-testid="stSidebar"] [data-testid="stRadio"]>div>label>div:last-child{font-size:13.5px!important;font-weight:500!important;color:rgba(255,255,255,0.55)!important;}
[data-testid="stSidebar"] [data-testid="stRadio"]>div>label[data-checked="true"],
[data-testid="stSidebar"] [data-testid="stRadio"]>div>label:has(input:checked){background:rgba(59,130,246,0.2)!important;}
[data-testid="stSidebar"] [data-testid="stRadio"]>div>label[data-checked="true"]>div:last-child,
[data-testid="stSidebar"] [data-testid="stRadio"]>div>label:has(input:checked)>div:last-child{color:#93C5FD!important;font-weight:600!important;}
[data-testid="stSidebar"] .stButton>button{background:rgba(239,68,68,0.12)!important;border:1px solid rgba(239,68,68,0.3)!important;color:#FCA5A5!important;border-radius:10px!important;font-size:13px!important;font-weight:600!important;height:42px!important;}

[data-testid="stSidebarCollapsedControl"]{top:0.6rem!important;left:0.4rem!important;z-index:999!important;}
[data-testid="stSidebarCollapsedControl"]>button{background:#1D4ED8!important;border-radius:8px!important;width:36px!important;height:36px!important;border:none!important;box-shadow:0 2px 8px rgba(0,0,0,0.3)!important;}
[data-testid="stSidebarCollapsedControl"]>button svg{fill:white!important;color:white!important;stroke:white!important;}

.block-container{padding:1.5rem 1.5rem 2rem!important;max-width:1200px!important;}
@media(max-width:768px){.block-container{padding:3rem 0.75rem 2rem!important;}}

[data-testid="stMetric"]{background:#FFFFFF!important;border:1px solid #E5E9F2!important;border-radius:16px!important;padding:16px 18px!important;}
[data-testid="stMetricLabel"]{color:#64748B!important;font-size:11px!important;font-weight:600!important;text-transform:uppercase!important;letter-spacing:0.5px!important;}
[data-testid="stMetricValue"]{color:#0F172A!important;font-weight:800!important;font-size:22px!important;font-family:'Syne',sans-serif!important;}

.stTabs [data-baseweb="tab-list"]{background:#E8EDF5!important;border-radius:12px!important;padding:4px!important;}
.stTabs [data-baseweb="tab"]{border-radius:9px!important;color:#64748B!important;font-weight:500!important;font-size:13px!important;padding:8px 16px!important;background:transparent!important;}
.stTabs [aria-selected="true"]{background:#FFFFFF!important;color:#1D4ED8!important;font-weight:700!important;}
.stTabs [data-baseweb="tab-highlight"]{display:none!important;}

.stTextInput>div>div>input{background:#F8FAFC!important;border:1.5px solid #E2E8F0!important;border-radius:10px!important;color:#0F172A!important;font-size:14px!important;height:44px!important;}
.stTextInput label{font-size:13px!important;font-weight:600!important;color:#374151!important;}
.stSelectbox>div>div{background:#F8FAFC!important;border:1.5px solid #E2E8F0!important;border-radius:10px!important;color:#0F172A!important;}
.stSelectbox label{font-size:13px!important;font-weight:600!important;color:#374151!important;}
.block-container .stButton>button{background:#2563EB!important;color:#FFFFFF!important;border:none!important;border-radius:12px!important;height:46px!important;font-size:14px!important;font-weight:700!important;}
.stDownloadButton>button{background:#EFF6FF!important;border:1.5px solid #BFDBFE!important;color:#1D4ED8!important;border-radius:10px!important;font-weight:600!important;}
[data-testid="stDataFrame"]{border-radius:12px!important;overflow:hidden!important;}
.streamlit-expanderHeader{background:#FFFFFF!important;border-radius:12px!important;border:1px solid #E5E9F2!important;color:#1E293B!important;font-weight:600!important;}
</style>
""", unsafe_allow_html=True)

# ── Session State ─────────────────────────────────────────────────────────────
if "logged_in" not in st.session_state:
    st.session_state.logged_in  = False
    st.session_state.nama_admin = ""
    st.session_state.username   = ""

# ── AUTH ──────────────────────────────────────────────────────────────────────
if not st.session_state.logged_in:
    st.markdown("""
    <style>
    [data-testid="stAppViewContainer"]{background:linear-gradient(140deg,#0A0F1E 0%,#111827 50%,#1A0F2E 100%)!important;}
    [data-testid="stSidebar"]{display:none!important;}
    [data-testid="stSidebarCollapsedControl"]{display:none!important;}
    </style>""", unsafe_allow_html=True)

    _, col_c, _ = st.columns([1, 1.2, 1])
    with col_c:
        st.markdown("""
        <div style="text-align:center;padding:48px 0 24px;">
            <div style="font-size:52px;margin-bottom:12px;">🔐</div>
            <div style="font-family:'Syne',sans-serif;font-size:28px;font-weight:800;
                color:#FFFFFF;letter-spacing:-0.8px;margin-bottom:8px;">SmartKantin</div>
            <div style="font-size:13px;color:rgba(255,255,255,0.45);">
                Portal Admin · FMIPA Universitas Halu Oleo</div>
        </div>""", unsafe_allow_html=True)

        st.markdown("""<div style="height:3px;background:linear-gradient(90deg,#3B82F6,#8B5CF6,#EC4899);
            border-radius:3px 3px 0 0;"></div>""", unsafe_allow_html=True)

        tab_login, tab_reg = st.tabs(["🔐  Masuk", "✨  Daftar Akun"])

        with tab_login:
            st.markdown("<div style='height:6px'></div>", unsafe_allow_html=True)
            st.markdown('<p style="font-size:13px;font-weight:700;color:#E2E8F0;margin:0 0 4px;">👤 Username</p>', unsafe_allow_html=True)
            l_user = st.text_input("_lu", key="l_user", placeholder="Masukkan username", label_visibility="collapsed")
            st.markdown('<p style="font-size:13px;font-weight:700;color:#E2E8F0;margin:8px 0 4px;">🔒 Password</p>', unsafe_allow_html=True)
            l_pass = st.text_input("_lp", type="password", key="l_pass", placeholder="Masukkan password", label_visibility="collapsed")
            st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)
            if st.button("Masuk ke Dashboard →", use_container_width=True, key="btn_login"):
                if not l_user or not l_pass:
                    st.error("⚠️ Username dan password wajib diisi!")
                else:
                    ok, result = login_user(l_user, l_pass)
                    if ok:
                        st.session_state.logged_in  = True
                        st.session_state.nama_admin = result
                        st.session_state.username   = l_user
                        st.rerun()
                    else:
                        st.error(f"❌ {result}")

        with tab_reg:
            st.markdown("<div style='height:6px'></div>", unsafe_allow_html=True)
            vals = {}
            for lbl, key, is_pw, ph in [
                ("👤 Nama Lengkap","r_nama",False,"Nama lengkap kamu"),
                ("🆔 Username","r_user",False,"Buat username unik"),
                ("🔒 Password","r_pass",True,"Minimal 6 karakter"),
                ("🔑 Konfirmasi","r_pass2",True,"Ulangi password"),
            ]:
                st.markdown(f'<p style="font-size:13px;font-weight:700;color:#E2E8F0;margin:4px 0 3px;">{lbl}</p>', unsafe_allow_html=True)
                vals[key] = st.text_input(f"_{key}", type="password" if is_pw else "default",
                                          key=key, placeholder=ph, label_visibility="collapsed")
            st.markdown("<div style='height:6px'></div>", unsafe_allow_html=True)
            if st.button("✨ Buat Akun →", use_container_width=True, key="btn_reg"):
                r_nama,r_user,r_pass,r_pass2 = vals["r_nama"],vals["r_user"],vals["r_pass"],vals["r_pass2"]
                if not all([r_nama,r_user,r_pass,r_pass2]):
                    st.error("⚠️ Semua field wajib diisi!")
                elif len(r_pass)<6:
                    st.error("⚠️ Password minimal 6 karakter!")
                elif r_pass!=r_pass2:
                    st.error("⚠️ Konfirmasi password tidak cocok!")
                else:
                    ok,msg = register_user(r_user,r_pass,r_nama)
                    st.success(f"✅ {msg}") if ok else st.error(f"❌ {msg}")

        st.markdown('<div style="text-align:center;margin-top:20px;font-size:12px;color:rgba(255,255,255,0.18);">© 2024 SmartKantin FMIPA UHO</div>', unsafe_allow_html=True)
    st.stop()

# ── SIDEBAR (setelah login) ───────────────────────────────────────────────────
model_data = load_model()
reviews    = load_reviews()

with st.sidebar:
    st.markdown("""
    <div style="padding:18px 16px 12px;border-bottom:1px solid rgba(255,255,255,0.07);margin-bottom:10px;">
        <div style="font-family:'Syne',sans-serif;font-size:17px;font-weight:800;color:#F8FAFC;letter-spacing:-0.3px;">
            🥗 SmartKantin
        </div>
        <div style="font-size:10px;color:rgba(255,255,255,0.28);margin-top:3px;">
            FMIPA · Universitas Halu Oleo
        </div>
    </div>
    """, unsafe_allow_html=True)

    nama  = st.session_state.nama_admin
    uname = st.session_state.username
    inits = ''.join(w[0].upper() for w in nama.split()[:2]) if nama else "A"
    st.markdown(
        "<div style='display:flex;align-items:center;gap:10px;padding:10px 12px;"
        "background:rgba(255,255,255,0.05);border:1px solid rgba(255,255,255,0.09);"
        "border-radius:12px;margin:0 10px 14px;'>"
        f"<div style='width:34px;height:34px;border-radius:8px;background:#3B82F6;"
        f"display:flex;align-items:center;justify-content:center;"
        f"font-size:13px;color:white;font-weight:700;flex-shrink:0;'>{inits}</div>"
        f"<div><div style='font-size:13px;font-weight:700;color:#F1F5F9;'>{nama}</div>"
        f"<div style='font-size:10px;color:rgba(255,255,255,0.38);'>@{uname} · Admin</div>"
        "</div></div>",
        unsafe_allow_html=True
    )

    st.markdown(
        "<div style='font-size:9px;font-weight:700;letter-spacing:1.8px;"
        "text-transform:uppercase;color:rgba(255,255,255,0.25);"
        "padding:0 18px;margin-bottom:6px;'>NAVIGASI</div>",
        unsafe_allow_html=True
    )

    menu = st.radio("", [
        "🏠  Dashboard",
        "📋  Semua Review",
        "🔳  QR Code Kantin",
        "📎  Info Model",
        "👥  Kelola Admin",
    ], label_visibility="collapsed")

    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)

    if model_data:
        sc="rgba(16,185,129,0.1)";sb="rgba(16,185,129,0.25)";stc="#6EE7B7"
        si="✅";st_title="Model Aktif"
        st_sub=f"{model_data.get('nama_model','–')} · {model_data.get('akurasi','–')}"
    else:
        sc="rgba(239,68,68,0.1)";sb="rgba(239,68,68,0.25)";stc="#FCA5A5"
        si="❌";st_title="Model Belum Ada";st_sub="Letakkan sentiment_model.pkl di model/"

    st.markdown(
        f"<div style='margin:0 10px 4px;padding:10px 12px;background:{sc};"
        f"border:1px solid {sb};border-radius:11px;font-size:11px;color:{stc};'>"
        f"<div style='font-weight:700;'>{si} {st_title}</div>"
        f"<div style='font-size:10px;opacity:.75;margin-top:2px;'>{st_sub}</div>"
        "</div>",
        unsafe_allow_html=True
    )

    st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)
    if st.button("🚪  Logout", use_container_width=True):
        st.session_state.logged_in = False
        st.rerun()


# ── Helpers ───────────────────────────────────────────────────────────────────
def page_header(title, sub):
    st.markdown(
        f"<div style='margin-bottom:24px;padding-bottom:16px;border-bottom:1px solid #E5E9F2;'>"
        f"<div style='font-family:Syne,sans-serif;font-size:24px;font-weight:800;"
        f"color:#0F172A;letter-spacing:-0.5px;margin-bottom:4px;'>{title}</div>"
        f"<div style='font-size:13px;color:#94A3B8;'>{sub}</div></div>",
        unsafe_allow_html=True
    )

def sec_label(text):
    st.markdown(
        f"<div style='font-size:10px;font-weight:700;letter-spacing:1.4px;"
        f"text-transform:uppercase;color:#94A3B8;margin:20px 0 10px;'>{text}</div>",
        unsafe_allow_html=True
    )

def buat_qr(url, fill_color="#1D4ED8"):
    qr = qrcode.QRCode(version=1, error_correction=qrcode.constants.ERROR_CORRECT_H, box_size=12, border=4)
    qr.add_data(url); qr.make(fit=True)
    img = qr.make_image(fill_color=fill_color, back_color="white")
    buf = io.BytesIO(); img.save(buf, format="PNG")
    return buf.getvalue()


# ══════════════════════════════════════════════════════════════════════════════
# 1. DASHBOARD
# ══════════════════════════════════════════════════════════════════════════════
if menu == "🏠  Dashboard":
    page_header("Dashboard", "Analisis sentimen review mahasiswa — Kantin FMIPA UHO")
    if not reviews:
        st.info("Belum ada review masuk."); st.stop()

    df = pd.DataFrame(reviews)
    for col, default in [("sentimen","Netral"),("rating",3),("kantin","Kantin A"),
                         ("waktu",""),("komentar",""),("skor",50)]:
        if col not in df.columns: df[col] = default

    total = len(df)
    pos = int((df["sentimen"]=="Positif").sum())
    neg = int((df["sentimen"]=="Negatif").sum())
    neu = int((df["sentimen"]=="Netral").sum())

    c1,c2,c3,c4 = st.columns(4)
    c1.metric("Total Review", total)
    c2.metric("😊 Positif", f"{pos} ({int(pos/total*100)}%)" if total else "0")
    c3.metric("😡 Negatif", f"{neg} ({int(neg/total*100)}%)" if total else "0")
    c4.metric("😐 Netral",  f"{neu} ({int(neu/total*100)}%)" if total else "0")

    sec_label("Visualisasi Sentimen")
    col_a, col_b = st.columns(2)
    with col_a:
        data_vals = [(s,l,c) for s,l,c in zip([pos,neg,neu],["Positif","Negatif","Netral"],
                ["#10B981","#EF4444","#F59E0B"]) if s > 0]
        if data_vals:
            sizes,labels,colors = zip(*data_vals)
            fig = go.Figure(go.Pie(values=list(sizes),labels=list(labels),
                marker_colors=list(colors),hole=0.55,textinfo="percent+label",
                textfont=dict(size=12),hovertemplate="%{label}: %{value}<extra></extra>"))
            fig.update_layout(title=dict(text="Distribusi Sentimen",font=dict(size=14,color="#0F172A"),x=0.5),
                paper_bgcolor="white",plot_bgcolor="white",
                margin=dict(t=50,b=30,l=10,r=10),showlegend=False,height=280)
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar":False})
        else:
            st.info("Belum ada data sentimen.")
    with col_b:
        kv = df[df["kantin"].isin(["Kantin A","Kantin B"])]
        if not kv.empty:
            kc = kv.groupby(["kantin","sentimen"]).size().unstack(fill_value=0)
            for c in ["Positif","Negatif","Netral"]:
                if c not in kc.columns: kc[c] = 0
            kc = kc[["Positif","Negatif","Netral"]]
            fig2 = go.Figure()
            fig2.add_trace(go.Bar(name="Positif",x=kc.index.tolist(),y=kc["Positif"],marker_color="#10B981"))
            fig2.add_trace(go.Bar(name="Negatif",x=kc.index.tolist(),y=kc["Negatif"],marker_color="#EF4444"))
            fig2.add_trace(go.Bar(name="Netral", x=kc.index.tolist(),y=kc["Netral"], marker_color="#F59E0B"))
            fig2.update_layout(title=dict(text="Kantin A vs Kantin B",font=dict(size=14,color="#0F172A"),x=0.5),
                barmode="group",paper_bgcolor="white",plot_bgcolor="white",
                margin=dict(t=50,b=30,l=10,r=10),
                legend=dict(orientation="h",yanchor="bottom",y=-0.3,xanchor="center",x=0.5,font=dict(size=11)),
                height=280,xaxis=dict(gridcolor="#F1F5F9"),yaxis=dict(gridcolor="#F1F5F9"))
            st.plotly_chart(fig2, use_container_width=True, config={"displayModeBar":False})

    sec_label("Ringkasan per Kantin")
    for kantin in ["Kantin A","Kantin B"]:
        kr = df[df["kantin"]==kantin]
        if kr.empty: continue
        p=int((kr["sentimen"]=="Positif").sum()); t=len(kr)
        avg_r=float(kr["rating"].mean()) if t>0 else 0.0
        with st.expander(f"📍 {kantin}  ·  {t} review  ·  ⭐ {avg_r:.1f}  ·  😊 {int(p/t*100) if t else 0}% Positif"):
            cols_show=[c for c in ["waktu","rating","komentar","sentimen","skor"] if c in kr.columns]
            st.dataframe(kr[cols_show].sort_values("waktu",ascending=False) if "waktu" in kr.columns else kr[cols_show], use_container_width=True)

    sec_label("Review Terbaru")
    sort_col="waktu" if "waktu" in df.columns else df.columns[0]
    st.markdown("""<div style="background:#FFFFFF;border:1px solid #E5E9F2;border-radius:16px;padding:8px 16px 12px;">""", unsafe_allow_html=True)
    for _,row in df.sort_values(sort_col,ascending=False).head(6).iterrows():
        sent=row.get("sentimen","Netral")
        emoji="😊" if sent=="Positif" else ("😡" if sent=="Negatif" else "😐")
        bg={"Positif":"#D1FAE5","Negatif":"#FEE2E2","Netral":"#FEF3C7"}.get(sent,"#F1F5F9")
        bdg={"Positif":"background:#ECFDF5;color:#059669;border:1px solid #6EE7B7;",
             "Negatif":"background:#FEF2F2;color:#DC2626;border:1px solid #FCA5A5;",
             "Netral":"background:#FFFBEB;color:#D97706;border:1px solid #FCD34D;"}.get(sent,"background:#F1F5F9;color:#64748B;border:1px solid #CBD5E1;")
        r=int(row.get("rating",3)); stars="★"*r+"☆"*(5-r)
        st.markdown(f"""
        <div style="display:flex;align-items:flex-start;gap:12px;padding:12px 0;border-bottom:1px solid #F1F5F9;">
            <div style="width:38px;height:38px;border-radius:10px;background:{bg};
                display:flex;align-items:center;justify-content:center;font-size:17px;flex-shrink:0;">{emoji}</div>
            <div style="flex:1;min-width:0;">
                <div style="font-size:13.5px;color:#1E293B;line-height:1.6;margin-bottom:5px;">{row.get("komentar","–")}</div>
                <div style="display:flex;align-items:center;gap:6px;flex-wrap:wrap;">
                    <span style="font-size:11px;color:#94A3B8;">{row.get("kantin","–")}</span>
                    <span style="font-size:11px;color:#CBD5E1;">·</span>
                    <span style="font-size:11px;color:#94A3B8;">{row.get("waktu","–")}</span>
                    <span style="font-size:12px;color:#F59E0B;">{stars}</span>
                    <span style="padding:2px 8px;border-radius:20px;font-size:10px;font-weight:700;{bdg}">{sent}</span>
                </div>
            </div>
        </div>""", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# 2. SEMUA REVIEW
# ══════════════════════════════════════════════════════════════════════════════
elif menu == "📋  Semua Review":
    page_header("Semua Review","Data review lengkap dari mahasiswa")
    if not reviews: st.info("Belum ada review."); st.stop()
    df=pd.DataFrame(reviews)
    c1,c2=st.columns(2)
    kf=c1.selectbox("Filter Kantin",["Semua","Kantin A","Kantin B"])
    sf=c2.selectbox("Filter Sentimen",["Semua","Positif","Negatif","Netral"])
    if kf!="Semua" and "kantin" in df.columns: df=df[df["kantin"]==kf]
    if sf!="Semua" and "sentimen" in df.columns: df=df[df["sentimen"]==sf]
    st.dataframe(df.sort_values("waktu",ascending=False) if "waktu" in df.columns else df, use_container_width=True)
    st.download_button("⬇️  Download CSV",df.to_csv(index=False).encode("utf-8"),"reviews_fmipa_uho.csv","text/csv")


# ══════════════════════════════════════════════════════════════════════════════
# 3. QR CODE
# ══════════════════════════════════════════════════════════════════════════════
elif menu == "🔳  QR Code Kantin":
    page_header("QR Code Kantin","Generate QR Code untuk Admin, Kantin A & B — 1 URL, 1 Tunnel Ngrok")

    ngrok_url=""
    try:
        with open("data/ngrok_url.json","r") as _f:
            ngrok_url=_json.load(_f).get("url","")
    except Exception: pass
    try: ip_lokal=socket.gethostbyname(socket.gethostname())
    except Exception: ip_lokal="192.168.1.100"
    default_url=ngrok_url if ngrok_url else f"http://{ip_lokal}:8501"

    if ngrok_url:
        st.markdown(f"""<div style="background:#ECFDF5;border:1.5px solid #6EE7B7;border-radius:14px;
            padding:14px 18px;margin-bottom:18px;">
            <div style="font-weight:700;color:#065F46;font-size:13px;">🌐 Ngrok Aktif — Bisa Diakses Siapa Saja!</div>
            <div style="font-size:11px;color:#047857;margin-top:4px;word-break:break-all;">
            URL: <code style="background:#A7F3D0;padding:1px 6px;border-radius:4px;">{ngrok_url}</code></div>
            </div>""", unsafe_allow_html=True)
    else:
        st.markdown(f"""<div style="background:#FFFBEB;border:1.5px solid #FCD34D;border-radius:14px;
            padding:14px 18px;margin-bottom:18px;">
            <div style="font-weight:700;color:#92400E;font-size:13px;">⚠️ Mode Lokal — Hanya WiFi yang Sama</div>
            <div style="font-size:11px;color:#B45309;margin-top:4px;">
            Jalankan <code>python jalankan.py</code> untuk aktifkan Ngrok.</div>
            </div>""", unsafe_allow_html=True)

    sec_label("URL Dasar Aplikasi")
    base_url=st.text_input("URL (dipakai untuk semua QR)", value=default_url, label_visibility="visible")

    # URL dengan query param
    url_admin = f"{base_url.rstrip('/')}/?page=admin"
    url_a     = f"{base_url.rstrip('/')}/?kantin=A"
    url_b     = f"{base_url.rstrip('/')}/?kantin=B"

    sec_label("QR Code Admin")
    st.markdown(f"""<div style="background:#EEF2FF;border:2px solid #818CF8;border-radius:16px;
        padding:14px 18px;margin-bottom:14px;">
        <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin-bottom:8px;">
            <span style="font-size:15px;">🔐</span>
            <span style="font-weight:700;color:#3730A3;font-size:14px;">Portal Admin</span>
            <span style="background:#E0E7FF;border:1px solid #A5B4FC;border-radius:20px;
                padding:2px 9px;font-size:10px;font-weight:700;color:#3730A3;">Admin Only</span>
        </div>
        <div style="background:#fff;border:1px solid #C7D2FE;border-radius:8px;padding:6px 10px;
            font-family:monospace;font-size:11px;color:#1D4ED8;word-break:break-all;">{url_admin}</div>
    </div>""", unsafe_allow_html=True)
    col1,col2,col3=st.columns([1,2,1])
    with col2:
        qr_admin=buat_qr(url_admin,fill_color="#4338CA")
        st.image(qr_admin, caption="QR Code Admin", use_container_width=True)
        st.download_button("⬇️  Download QR Admin",qr_admin,"QR_Admin_SmartKantin.png","image/png",use_container_width=True,key="dl_admin")

    sec_label("QR Code Kantin Mahasiswa")
    col_a,col_b=st.columns(2)
    for col,label,url,key in [(col_a,"Kantin A",url_a,"dl_a"),(col_b,"Kantin B",url_b,"dl_b")]:
        with col:
            st.markdown(f"""<div style="background:#fff;border:1px solid #E5E9F2;border-radius:14px;
                padding:12px;text-align:center;margin-bottom:8px;">
                <div style="font-weight:700;color:#0F172A;margin-bottom:5px;">📍 {label}</div>
                <div style="background:#EEF2FF;border:1px solid #C7D2FE;border-radius:7px;
                    padding:4px 8px;font-family:monospace;font-size:10px;color:#1D4ED8;
                    word-break:break-all;">{url}</div></div>""", unsafe_allow_html=True)
            qr_bytes=buat_qr(url)
            st.image(qr_bytes, caption=f"QR {label}", use_container_width=True)
            st.download_button(f"⬇️ Download QR {label}",qr_bytes,f"QR_{label.replace(' ','')}.png","image/png",use_container_width=True,key=key)


# ══════════════════════════════════════════════════════════════════════════════
# 4. INFO MODEL
# ══════════════════════════════════════════════════════════════════════════════
elif menu == "📎  Info Model":
    page_header("Info Model","Model dilatih di Google Colab dan dipasang di sini")
    if model_data:
        c1,c2,c3=st.columns(3)
        c1.metric("Nama Model",model_data.get("nama_model","–"))
        c2.metric("Akurasi",model_data.get("akurasi","–"))
        c3.metric("Data Latih",str(model_data.get("jumlah_data","–"))+" data")
        st.metric("Tanggal Latih",model_data.get("tanggal","–"))
        sec_label("Classification Report")
        st.code(model_data.get("report","–"),language=None)
    else:
        st.error("Model belum ada!")
        st.markdown("""**Cara memasang model:**
1. Buka `SmartKantin_FMIPA_UHO.ipynb` di Google Colab
2. Jalankan semua sel → download `sentiment_model.pkl`
3. Letakkan di folder `model/sentiment_model.pkl`
4. Refresh halaman ini""")


# ══════════════════════════════════════════════════════════════════════════════
# 5. KELOLA ADMIN
# ══════════════════════════════════════════════════════════════════════════════
elif menu == "👥  Kelola Admin":
    page_header("Kelola Admin","Daftar akun admin yang terdaftar di sistem")
    users=load_users()
    if users:
        rows=[{"Username":u,"Nama":i.get("nama","–"),"Tanggal Daftar":i.get("tanggal_daftar","–")} for u,i in users.items()]
        st.dataframe(pd.DataFrame(rows),use_container_width=True)
    else:
        st.info("Belum ada admin terdaftar.")
