"""
APLIKASI ADMIN – SmartKantin FMIPA UHO
Jalankan: streamlit run admin.py --server.port 8502
"""
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import qrcode, io, socket, json as _json, os
from utils import (
    load_reviews, load_model,
    register_user, login_user, load_users, reset_password_by_email
)

# Path absolut folder project — agar admin.py selalu baca file yang benar
# tidak peduli dari mana perintah streamlit dijalankan
_BASE = os.path.dirname(os.path.abspath(__file__))

st.set_page_config(
    page_title="Admin – SmartKantin FMIPA UHO",
    page_icon="🥗",
    layout="wide",
    initial_sidebar_state="expanded",
)

LOGO_SVG = """
<svg width="32" height="32" viewBox="0 0 36 36" fill="none" xmlns="http://www.w3.org/2000/svg">
  <rect width="36" height="36" rx="10" fill="#3B82F6"/>
  <path d="M10 12 C10 11 10.9 10 12 10 C13.1 10 14 11 14 12 L14 16 C14 17.4 13 18.5 11.8 18.5 C10.6 18.5 9.5 17.4 9.5 16 L9.5 12Z" fill="white" opacity="0.95"/>
  <path d="M11.8 10 L11.8 8.5" stroke="white" stroke-width="1.6" stroke-linecap="round"/>
  <path d="M18 10 C18 10 15.5 12.5 15.5 15.5 C15.5 17.6 16.6 19 18 19 C19.4 19 20.5 17.6 20.5 15.5 C20.5 12.5 18 10 18 10Z" fill="white" opacity="0.95"/>
  <path d="M18 19 L18 26" stroke="white" stroke-width="2" stroke-linecap="round"/>
  <path d="M11.8 18.5 L11.8 26" stroke="white" stroke-width="2" stroke-linecap="round"/>
  <path d="M25 10 L25 15 C25 17 24 18.5 22.8 18.5" stroke="white" stroke-width="1.6" stroke-linecap="round"/>
  <path d="M27.5 10 L27.5 15 C27.5 17 26.5 18.5 25.2 18.5" stroke="white" stroke-width="1.6" stroke-linecap="round"/>
  <path d="M26.2 18.5 L26.2 26" stroke="white" stroke-width="2" stroke-linecap="round"/>
</svg>
"""

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Syne:wght@700;800&display=swap');

*, *::before, *::after { box-sizing: border-box; }
html, body { font-family: 'Inter', sans-serif !important; }
[data-testid="stHeader"] { display: none !important; }
#MainMenu { display: none !important; }
footer { display: none !important; }
.stDeployButton { display: none !important; }

[data-testid="stAppViewContainer"] {
    background: #F4F6FB !important;
}

/* ═══ SIDEBAR ═══ */
[data-testid="stSidebar"] {
    background: #111827 !important;
    border-right: none !important;
    min-width: 230px !important;
}
[data-testid="stSidebarContent"] {
    padding: 0 !important;
    background: #111827 !important;
}
[data-testid="stSidebar"] [data-testid="stRadio"] > label { display: none !important; }
[data-testid="stSidebar"] [data-testid="stRadio"] > div {
    flex-direction: column !important;
    gap: 2px !important;
    padding: 0 12px !important;
    background: transparent !important;
}
[data-testid="stSidebar"] [data-testid="stRadio"] > div > label {
    display: flex !important;
    align-items: center !important;
    padding: 11px 14px !important;
    border-radius: 10px !important;
    cursor: pointer !important;
    background: transparent !important;
    border: none !important;
}
[data-testid="stSidebar"] [data-testid="stRadio"] > div > label:hover {
    background: rgba(255,255,255,0.07) !important;
}
[data-testid="stSidebar"] [data-testid="stRadio"] > div > label > div:first-child { display: none !important; }
[data-testid="stSidebar"] [data-testid="stRadio"] > div > label > div:last-child {
    font-size: 13.5px !important;
    font-weight: 500 !important;
    color: rgba(255,255,255,0.55) !important;
    font-family: 'Inter', sans-serif !important;
}
[data-testid="stSidebar"] [data-testid="stRadio"] > div > label[data-checked="true"],
[data-testid="stSidebar"] [data-testid="stRadio"] > div > label:has(input:checked) {
    background: rgba(59,130,246,0.2) !important;
}
[data-testid="stSidebar"] [data-testid="stRadio"] > div > label[data-checked="true"] > div:last-child,
[data-testid="stSidebar"] [data-testid="stRadio"] > div > label:has(input:checked) > div:last-child {
    color: #93C5FD !important;
    font-weight: 600 !important;
}
[data-testid="stSidebar"] .stButton > button {
    background: rgba(239,68,68,0.12) !important;
    border: 1px solid rgba(239,68,68,0.3) !important;
    color: #FCA5A5 !important;
    border-radius: 10px !important;
    font-size: 13px !important;
    font-weight: 600 !important;
    height: 42px !important;
    font-family: 'Inter', sans-serif !important;
}

/* ═══ SIDEBAR TOGGLE MOBILE — tombol burger ═══ */
[data-testid="stSidebarCollapsedControl"] {
    top: 0.6rem !important;
    left: 0.4rem !important;
    z-index: 999 !important;
}
[data-testid="stSidebarCollapsedControl"] > button {
    background: #1D4ED8 !important;
    border-radius: 8px !important;
    width: 36px !important;
    height: 36px !important;
    border: none !important;
    box-shadow: 0 2px 8px rgba(0,0,0,0.3) !important;
}
[data-testid="stSidebarCollapsedControl"] > button svg {
    fill: white !important;
    color: white !important;
    stroke: white !important;
}

/* ═══ MAIN ═══ */
.block-container {
    padding: 1.5rem 1.5rem 2rem !important;
    max-width: 1200px !important;
}
@media (max-width: 768px) {
    .block-container {
        padding: 3rem 0.75rem 2rem !important;
    }
}

/* ═══ AUTH ═══ */
.auth-wrap .stTextInput label {
    font-size: 13.5px !important;
    font-weight: 700 !important;
    color: #E2E8F0 !important;
    margin-bottom: 6px !important;
    display: block !important;
}
.auth-wrap .stTextInput > div > div > input {
    background: rgba(255,255,255,0.09) !important;
    border: 1.5px solid rgba(255,255,255,0.18) !important;
    color: #F1F5F9 !important;
    border-radius: 12px !important;
    font-size: 14px !important;
    height: 48px !important;
}
.auth-wrap .stTextInput > div > div > input:focus {
    border-color: #3B82F6 !important;
    box-shadow: 0 0 0 3px rgba(59,130,246,0.22) !important;
}
.auth-wrap .stTabs [data-baseweb="tab-list"] {
    background: rgba(255,255,255,0.07) !important;
    border-radius: 14px !important;
    padding: 5px !important;
    gap: 4px !important;
    border: 1px solid rgba(255,255,255,0.1) !important;
}
.auth-wrap .stTabs [data-baseweb="tab"] {
    border-radius: 10px !important;
    color: rgba(255,255,255,0.45) !important;
    font-weight: 600 !important;
    font-size: 13.5px !important;
    padding: 9px 22px !important;
    background: transparent !important;
    border: none !important;
}
.auth-wrap .stTabs [aria-selected="true"] {
    background: rgba(59,130,246,0.4) !important;
    color: #FFFFFF !important;
    font-weight: 700 !important;
}
.auth-wrap .stTabs [data-baseweb="tab-highlight"] { display: none !important; }
.auth-wrap .stButton > button {
    background: #2563EB !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 14px !important;
    height: 50px !important;
    font-size: 15px !important;
    font-weight: 700 !important;
    width: 100% !important;
}

/* ═══ METRICS ═══ */
[data-testid="stMetric"] {
    background: #FFFFFF !important;
    border: 1px solid #E5E9F2 !important;
    border-radius: 16px !important;
    padding: 16px 18px !important;
}
[data-testid="stMetricLabel"] {
    color: #64748B !important;
    font-size: 11px !important;
    font-weight: 600 !important;
    text-transform: uppercase !important;
    letter-spacing: 0.5px !important;
}
[data-testid="stMetricValue"] {
    color: #0F172A !important;
    font-weight: 800 !important;
    font-size: 22px !important;
    font-family: 'Syne', sans-serif !important;
}

/* ═══ TABS ═══ */
.stTabs [data-baseweb="tab-list"] {
    background: #E8EDF5 !important;
    border-radius: 12px !important;
    padding: 4px !important;
}
.stTabs [data-baseweb="tab"] {
    border-radius: 9px !important;
    color: #64748B !important;
    font-weight: 500 !important;
    font-size: 13px !important;
    padding: 8px 16px !important;
    background: transparent !important;
}
.stTabs [aria-selected="true"] {
    background: #FFFFFF !important;
    color: #1D4ED8 !important;
    font-weight: 700 !important;
}
.stTabs [data-baseweb="tab-highlight"] { display: none !important; }

/* ═══ INPUTS ═══ */
.stTextInput > div > div > input {
    background: #F8FAFC !important;
    border: 1.5px solid #E2E8F0 !important;
    border-radius: 10px !important;
    color: #0F172A !important;
    font-size: 14px !important;
    height: 44px !important;
}
.stTextInput label { font-size: 13px !important; font-weight: 600 !important; color: #374151 !important; }
.stSelectbox > div > div {
    background: #F8FAFC !important;
    border: 1.5px solid #E2E8F0 !important;
    border-radius: 10px !important;
    color: #0F172A !important;
}
.stSelectbox label { font-size: 13px !important; font-weight: 600 !important; color: #374151 !important; }
.block-container .stButton > button {
    background: #2563EB !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 12px !important;
    height: 46px !important;
    font-size: 14px !important;
    font-weight: 700 !important;
}
.stDownloadButton > button {
    background: #EFF6FF !important;
    border: 1.5px solid #BFDBFE !important;
    color: #1D4ED8 !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
}
[data-testid="stDataFrame"] { border-radius: 12px !important; overflow: hidden !important; }
.streamlit-expanderHeader {
    background: #FFFFFF !important;
    border-radius: 12px !important;
    border: 1px solid #E5E9F2 !important;
    color: #1E293B !important;
    font-weight: 600 !important;
}
</style>
""", unsafe_allow_html=True)

# ── Session State ─────────────────────────────────────────────────────────────
for _k, _v in [("logged_in", False), ("nama_admin", ""), ("username", ""), ("auth_mode", "login")]:
    if _k not in st.session_state:
        st.session_state[_k] = _v

# ══════════════════════════════════════════════════════════════════════════════
# AUTH PAGE
# ══════════════════════════════════════════════════════════════════════════════
if not st.session_state.logged_in:
    st.markdown("""
    <style>
    [data-testid="stAppViewContainer"] {
        background: linear-gradient(140deg, #0A0F1E 0%, #111827 50%, #1A0F2E 100%) !important;
    }
    [data-testid="stSidebar"] { display: none !important; }
    [data-testid="stSidebarCollapsedControl"] { display: none !important; }
    </style>
    """, unsafe_allow_html=True)

    _, col_c, _ = st.columns([1, 1.2, 1])
    with col_c:
        st.markdown(f"""
        <div style="text-align:center; padding:48px 0 24px;">
            <div style="width:72px;height:72px;background:rgba(255,255,255,0.07);
                border:1px solid rgba(255,255,255,0.15);border-radius:22px;
                display:inline-flex;align-items:center;justify-content:center;margin-bottom:18px;">
                {LOGO_SVG}</div>
            <div style="font-family:'Syne',sans-serif;font-size:30px;font-weight:800;
                color:#FFFFFF;letter-spacing:-0.8px;margin-bottom:8px;">SmartKantin</div>
            <div style="font-size:13px;color:rgba(255,255,255,0.45);">
                Portal Admin · FMIPA Universitas Halu Oleo</div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""<div style="height:3px;background:linear-gradient(90deg,#3B82F6,#8B5CF6,#EC4899);
            border-radius:3px 3px 0 0;"></div>""", unsafe_allow_html=True)

        st.markdown('<div class="auth-wrap">', unsafe_allow_html=True)
        tab_login, tab_reg, tab_lupa = st.tabs(["🔐  Masuk", "✨  Daftar Akun", "🔑  Lupa Password"])

        # ── TAB LOGIN ────────────────────────────────────────────────────────
        with tab_login:
            st.markdown("<div style='height:4px'></div>", unsafe_allow_html=True)
            st.markdown('<p style="font-size:13.5px;font-weight:700;color:#E2E8F0;margin:0 0 6px;">👤 Username</p>', unsafe_allow_html=True)
            l_user = st.text_input("u_hidden", key="l_user", placeholder="Masukkan username", label_visibility="collapsed")
            st.markdown("<div style='height:4px'></div>", unsafe_allow_html=True)
            st.markdown('<p style="font-size:13.5px;font-weight:700;color:#E2E8F0;margin:0 0 6px;">🔒 Password</p>', unsafe_allow_html=True)
            l_pass = st.text_input("p_hidden", type="password", key="l_pass", placeholder="Masukkan password", label_visibility="collapsed")
            st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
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

        # ── TAB REGISTER ─────────────────────────────────────────────────────
        with tab_reg:
            st.markdown("<div style='height:4px'></div>", unsafe_allow_html=True)
            vals = {}
            for label, key, is_pw, ph in [
                ("👤 Nama Lengkap", "r_nama",  False, "Nama lengkap kamu"),
                ("🆔 Username",     "r_user",  False, "Buat username unik"),
                ("📧 Email",        "r_email", False, "email@contoh.com"),
                ("🔒 Password",     "r_pass",  True,  "Minimal 6 karakter"),
                ("🔑 Konfirmasi",   "r_pass2", True,  "Ulangi password"),
            ]:
                st.markdown(f'<p style="font-size:13.5px;font-weight:700;color:#E2E8F0;margin:0 0 4px;">{label}</p>', unsafe_allow_html=True)
                vals[key] = st.text_input(f"_{key}", type="password" if is_pw else "default",
                                          key=key, placeholder=ph, label_visibility="collapsed")
                st.markdown("<div style='height:2px'></div>", unsafe_allow_html=True)
            st.markdown("<div style='height:6px'></div>", unsafe_allow_html=True)
            if st.button("✨ Buat Akun →", use_container_width=True, key="btn_reg"):
                r_nama  = vals["r_nama"]
                r_user  = vals["r_user"]
                r_email = vals["r_email"].strip()
                r_pass  = vals["r_pass"]
                r_pass2 = vals["r_pass2"]
                if not all([r_nama, r_user, r_email, r_pass, r_pass2]):
                    st.error("⚠️ Semua field wajib diisi!")
                elif "@" not in r_email or "." not in r_email:
                    st.error("⚠️ Format email tidak valid!")
                elif len(r_pass) < 6:
                    st.error("⚠️ Password minimal 6 karakter!")
                elif r_pass != r_pass2:
                    st.error("⚠️ Konfirmasi password tidak cocok!")
                else:
                    ok, msg = register_user(r_user, r_pass, r_nama, r_email)
                    if ok:
                        st.success(f"✅ {msg} Silakan masuk di tab Masuk.")
                    else:
                        st.error(f"❌ {msg}")

        # ── TAB LUPA PASSWORD ─────────────────────────────────────────────────
        with tab_lupa:
            st.markdown("<div style='height:6px'></div>", unsafe_allow_html=True)
            st.markdown(
                '<p style="font-size:13px;color:rgba(255,255,255,0.5);margin-bottom:14px;">'                'Masukkan email yang terdaftar. Password akan diganti langsung di sini.</p>',
                unsafe_allow_html=True
            )
            st.markdown('<p style="font-size:13.5px;font-weight:700;color:#E2E8F0;margin:0 0 4px;">📧 Email Terdaftar</p>', unsafe_allow_html=True)
            fp_email = st.text_input("_fp_email", key="fp_email", placeholder="email@contoh.com", label_visibility="collapsed")
            st.markdown("<div style='height:4px'></div>", unsafe_allow_html=True)
            st.markdown('<p style="font-size:13.5px;font-weight:700;color:#E2E8F0;margin:0 0 4px;">🔒 Password Baru</p>', unsafe_allow_html=True)
            fp_pass1 = st.text_input("_fp_pass1", type="password", key="fp_pass1", placeholder="Minimal 6 karakter", label_visibility="collapsed")
            st.markdown("<div style='height:4px'></div>", unsafe_allow_html=True)
            st.markdown('<p style="font-size:13.5px;font-weight:700;color:#E2E8F0;margin:0 0 4px;">🔑 Konfirmasi Password Baru</p>', unsafe_allow_html=True)
            fp_pass2 = st.text_input("_fp_pass2", type="password", key="fp_pass2", placeholder="Ulangi password baru", label_visibility="collapsed")
            st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)
            if st.button("🔄 Reset Password →", use_container_width=True, key="btn_reset"):
                if not fp_email or not fp_pass1 or not fp_pass2:
                    st.error("⚠️ Semua field wajib diisi!")
                elif "@" not in fp_email:
                    st.error("⚠️ Format email tidak valid!")
                elif len(fp_pass1) < 6:
                    st.error("⚠️ Password minimal 6 karakter!")
                elif fp_pass1 != fp_pass2:
                    st.error("⚠️ Konfirmasi password tidak cocok!")
                else:
                    ok, result = reset_password_by_email(fp_email, fp_pass1)
                    if ok:
                        st.success(f"✅ Password untuk akun '{result}' berhasil direset! Silakan masuk di tab Masuk.")
                    else:
                        st.error(f"❌ {result}")

        st.markdown('</div>', unsafe_allow_html=True)
        st.markdown('<div style="text-align:center;margin-top:20px;font-size:12px;color:rgba(255,255,255,0.18);">© 2024 SmartKantin FMIPA UHO</div>', unsafe_allow_html=True)

    st.stop()

# ══════════════════════════════════════════════════════════════════════════════
# SIDEBAR
# ══════════════════════════════════════════════════════════════════════════════
model_data = load_model()
# reviews TIDAK di-load di sini — di-load fresh di tiap halaman supaya selalu update

with st.sidebar:
    # Brand header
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

    # User card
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

    # Status model
    if model_data:
        sc = "rgba(16,185,129,0.1)"; sb = "rgba(16,185,129,0.25)"; stc = "#6EE7B7"
        si = "✅"; st_title = "Model Aktif"
        st_sub = f"{model_data.get('nama_model','–')} · {model_data.get('akurasi','–')}"
    else:
        sc = "rgba(239,68,68,0.1)"; sb = "rgba(239,68,68,0.25)"; stc = "#FCA5A5"
        si = "❌"; st_title = "Model Belum Ada"; st_sub = "Letakkan sentiment_model.pkl di model/"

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
        # Reset semua session state supaya bisa login ulang dengan akun berbeda
        for k in ["logged_in", "nama_admin", "username", "auth_mode"]:
            st.session_state[k] = False if k == "logged_in" else ""
        st.rerun()

# ── Helpers ───────────────────────────────────────────────────────────────────
def page_header(title, sub):
    st.markdown(f"""
    <div style="margin-bottom:24px;padding-bottom:16px;border-bottom:1px solid #E5E9F2;">
        <div style="font-family:'Syne',sans-serif;font-size:24px;font-weight:800;
                    color:#0F172A;letter-spacing:-0.5px;line-height:1.1;margin-bottom:4px;">{title}</div>
        <div style="font-size:13px;color:#94A3B8;">{sub}</div>
    </div>""", unsafe_allow_html=True)

def sec_label(text):
    st.markdown(f"""
    <div style="font-size:10px;font-weight:700;letter-spacing:1.4px;text-transform:uppercase;
                color:#94A3B8;margin:20px 0 10px;font-family:'Inter',sans-serif;">{text}</div>
    """, unsafe_allow_html=True)

def buat_qr(url, fill_color="#1D4ED8"):
    qr = qrcode.QRCode(version=1, error_correction=qrcode.constants.ERROR_CORRECT_H, box_size=12, border=4)
    qr.add_data(url); qr.make(fit=True)
    img = qr.make_image(fill_color=fill_color, back_color="white")
    buf = io.BytesIO(); img.save(buf, format="PNG"); buf.seek(0)
    return buf


# ══════════════════════════════════════════════════════════════════════════════
# 1. DASHBOARD
# ══════════════════════════════════════════════════════════════════════════════
if menu == "🏠  Dashboard":
    page_header("Dashboard", "Analisis sentimen review mahasiswa — Kantin FMIPA UHO")
    col_ref, _ = st.columns([1, 5])
    with col_ref:
        if st.button("🔄 Refresh Data", use_container_width=True):
            st.rerun()
    reviews = load_reviews()
    from utils import DATA_FILE as _DF
    import os as _os
    print(f"[DEBUG admin] Baca dari: {_DF}")
    print(f"[DEBUG admin] File ada: {_os.path.exists(_DF)}")
    print(f"[DEBUG admin] Jumlah review: {len(reviews)}")
    if not reviews:
        st.info("Belum ada review masuk.")
        st.stop()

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
    col_a, col_b = st.columns([1, 1])

    with col_a:
        data_vals = [(s,l,c) for s,l,c in zip([pos,neg,neu],["Positif","Negatif","Netral"],
                ["#10B981","#EF4444","#F59E0B"]) if s > 0]
        if data_vals:
            sizes, labels, colors = zip(*data_vals)
            fig_pie = go.Figure(go.Pie(
                values=list(sizes), labels=list(labels),
                marker_colors=list(colors),
                hole=0.55,
                textinfo="percent+label",
                textfont=dict(size=12),
                hovertemplate="%{label}: %{value} review<extra></extra>",
            ))
            fig_pie.update_layout(
                title=dict(text="Distribusi Sentimen", font=dict(size=14, color="#0F172A"), x=0.5),
                paper_bgcolor="white", plot_bgcolor="white",
                margin=dict(t=50, b=30, l=10, r=10),
                showlegend=False,
                height=280,
            )
            st.plotly_chart(fig_pie, use_container_width=True, config={"displayModeBar": False})
        else:
            st.info("Belum ada data sentimen.")

    with col_b:
        kv = df[df["kantin"].isin(["Kantin A","Kantin B"])]
        if not kv.empty:
            kc = kv.groupby(["kantin","sentimen"]).size().unstack(fill_value=0)
            for c in ["Positif","Negatif","Netral"]:
                if c not in kc.columns: kc[c] = 0
            kc = kc[["Positif","Negatif","Netral"]]
            fig_bar = go.Figure()
            fig_bar.add_trace(go.Bar(name="Positif", x=kc.index.tolist(), y=kc["Positif"], marker_color="#10B981"))
            fig_bar.add_trace(go.Bar(name="Negatif", x=kc.index.tolist(), y=kc["Negatif"], marker_color="#EF4444"))
            fig_bar.add_trace(go.Bar(name="Netral",  x=kc.index.tolist(), y=kc["Netral"],  marker_color="#F59E0B"))
            fig_bar.update_layout(
                title=dict(text="Kantin A vs Kantin B", font=dict(size=14, color="#0F172A"), x=0.5),
                barmode="group", paper_bgcolor="white", plot_bgcolor="white",
                margin=dict(t=50, b=30, l=10, r=10),
                legend=dict(orientation="h", yanchor="bottom", y=-0.3, xanchor="center", x=0.5, font=dict(size=11)),
                height=280,
                xaxis=dict(gridcolor="#F1F5F9"),
                yaxis=dict(gridcolor="#F1F5F9"),
            )
            st.plotly_chart(fig_bar, use_container_width=True, config={"displayModeBar": False})
        else:
            st.info("Belum ada data per kantin.")

    sec_label("Ringkasan per Kantin")
    for kantin in ["Kantin A","Kantin B"]:
        kr = df[df["kantin"]==kantin]
        if kr.empty: st.markdown(f"**{kantin}** — belum ada review"); continue
        p = (kr["sentimen"]=="Positif").sum(); t = len(kr)
        avg_r = float(kr["rating"].mean()) if t > 0 else 0.0
        with st.expander(f"📍 {kantin}  ·  {t} review  ·  ⭐ {avg_r:.1f}  ·  😊 {int(p/t*100) if t else 0}% Positif"):
            cols_show = [c for c in ["waktu","rating","komentar","sentimen","skor"] if c in kr.columns]
            st.dataframe(kr[cols_show].sort_values("waktu",ascending=False) if "waktu" in kr.columns else kr[cols_show], use_container_width=True)

    sec_label("Review Terbaru")
    sort_col = "waktu" if "waktu" in df.columns else df.columns[0]
    st.markdown("""<div style="background:#FFFFFF;border:1px solid #E5E9F2;border-radius:16px;padding:8px 16px 12px;">""", unsafe_allow_html=True)
    for _,row in df.sort_values(sort_col,ascending=False).head(6).iterrows():
        sent = row.get("sentimen","Netral")
        emoji = "😊" if sent=="Positif" else ("😡" if sent=="Negatif" else "😐")
        bg_map = {"Positif":"#D1FAE5","Negatif":"#FEE2E2","Netral":"#FEF3C7"}
        bdg_map = {"Positif":"background:#ECFDF5;color:#059669;border:1px solid #6EE7B7;",
                   "Negatif":"background:#FEF2F2;color:#DC2626;border:1px solid #FCA5A5;",
                   "Netral":"background:#FFFBEB;color:#D97706;border:1px solid #FCD34D;"}
        av_bg = bg_map.get(sent,"#F1F5F9"); badge_s = bdg_map.get(sent,"background:#F1F5F9;color:#64748B;border:1px solid #CBD5E1;")
        rating_v = int(row.get("rating",3)); stars = "★"*rating_v+"☆"*(5-rating_v)
        st.markdown(f"""
        <div style="display:flex;align-items:flex-start;gap:12px;padding:12px 0;border-bottom:1px solid #F1F5F9;">
            <div style="width:38px;height:38px;border-radius:10px;background:{av_bg};
                        display:flex;align-items:center;justify-content:center;font-size:17px;flex-shrink:0;">{emoji}</div>
            <div style="flex:1;min-width:0;">
                <div style="font-size:13.5px;color:#1E293B;line-height:1.6;margin-bottom:5px;">{row.get("komentar","–")}</div>
                <div style="display:flex;align-items:center;gap:6px;flex-wrap:wrap;">
                    <span style="font-size:11px;color:#94A3B8;">{row.get("kantin","–")}</span>
                    <span style="font-size:11px;color:#CBD5E1;">·</span>
                    <span style="font-size:11px;color:#94A3B8;">{row.get("waktu","–")}</span>
                    <span style="font-size:12px;color:#F59E0B;">{stars}</span>
                    <span style="padding:2px 8px;border-radius:20px;font-size:10px;font-weight:700;{badge_s}">{sent}</span>
                </div>
            </div>
        </div>""", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# 2. SEMUA REVIEW
# ══════════════════════════════════════════════════════════════════════════════
elif menu == "📋  Semua Review":
    page_header("Semua Review", "Data review lengkap dari mahasiswa")
    col_ref, _ = st.columns([1, 5])
    with col_ref:
        if st.button("🔄 Refresh Data", use_container_width=True):
            st.rerun()
    reviews = load_reviews()
    from utils import DATA_FILE as _DF
    import os as _os
    print(f"[DEBUG admin Semua Review] Baca dari: {_DF}")
    print(f"[DEBUG admin Semua Review] File ada: {_os.path.exists(_DF)}")
    print(f"[DEBUG admin Semua Review] Jumlah review: {len(reviews)}")
    if not reviews: st.info("Belum ada review."); st.stop()
    df = pd.DataFrame(reviews)
    c1,c2 = st.columns(2)
    kf = c1.selectbox("Filter Kantin",["Semua","Kantin A","Kantin B"])
    sf = c2.selectbox("Filter Sentimen",["Semua","Positif","Negatif","Netral"])
    if kf != "Semua" and "kantin" in df.columns: df = df[df["kantin"]==kf]
    if sf != "Semua" and "sentimen" in df.columns: df = df[df["sentimen"]==sf]
    st.dataframe(df.sort_values("waktu",ascending=False) if "waktu" in df.columns else df, use_container_width=True)
    st.download_button("⬇️  Download CSV", df.to_csv(index=False).encode("utf-8"), "reviews_fmipa_uho.csv", "text/csv")


# ══════════════════════════════════════════════════════════════════════════════
# 3. QR CODE
# ══════════════════════════════════════════════════════════════════════════════
elif menu == "🔳  QR Code Kantin":
    page_header("QR Code Kantin","2 QR Code: satu untuk Admin, satu untuk semua Mahasiswa")

    ngrok_url = ""
    ngrok_admin_url = ""
    try:
        with open(os.path.join(_BASE, "data", "ngrok_url.json"),"r") as _f:
            _data = _json.load(_f)
            ngrok_url       = _data.get("url","")
            ngrok_admin_url = _data.get("admin_url","")
    except Exception: pass
    try: ip_lokal = socket.gethostbyname(socket.gethostname())
    except Exception: ip_lokal = "192.168.1.100"
    default_mhs_url   = ngrok_url       if ngrok_url       else f"http://{ip_lokal}:8501"
    default_admin_url = ngrok_admin_url if ngrok_admin_url else f"http://{ip_lokal}:8502"

    # Status ngrok
    if ngrok_url:
        st.markdown(
            "<div style=\'background:#ECFDF5;border:1.5px solid #6EE7B7;border-radius:14px;"
            "padding:14px 18px;margin-bottom:18px;\'>"
            "<div style=\'font-weight:700;color:#065F46;font-size:13px;\'>🌐 Ngrok Aktif — Bisa Diakses Siapa Saja!</div>"
            f"<div style=\'font-size:11px;color:#047857;margin-top:4px;word-break:break-all;\'>Mahasiswa: <code>{ngrok_url}</code></div>"
            f"<div style=\'font-size:11px;color:#047857;margin-top:2px;word-break:break-all;\'>Admin: <code>{ngrok_admin_url}</code></div>"
            "</div>",
            unsafe_allow_html=True
        )
    else:
        st.markdown(
            "<div style=\'background:#FFFBEB;border:1.5px solid #FCD34D;border-radius:14px;"
            "padding:14px 18px;margin-bottom:18px;\'>"
            "<div style=\'font-weight:700;color:#92400E;font-size:13px;\'>⚠️ Mode Lokal — Hanya WiFi yang Sama</div>"
            f"<div style=\'font-size:11px;color:#B45309;margin-top:4px;\'>Jalankan <code>python jalankan.py</code> untuk aktifkan Ngrok.</div>"
            "</div>",
            unsafe_allow_html=True
        )

    sec_label("URL Aplikasi")
    col_u1, col_u2 = st.columns(2)
    with col_u1:
        url_mhs   = st.text_input("URL Mahasiswa (port 8501)", value=default_mhs_url)
    with col_u2:
        url_admin = st.text_input("URL Admin (port 8502)",    value=default_admin_url)

    sec_label("QR Code — 2 Kode Saja")

    col_a, col_b = st.columns(2)

    # ── QR MAHASISWA ──
    with col_a:
        st.markdown(
            "<div style=\'background:#FFFFFF;border:2px solid #7C3AED;border-radius:20px;"
            "padding:18px 14px 14px;text-align:center;margin-bottom:10px;\'>"
            "<div style=\'font-size:28px;margin-bottom:6px;\'>📱</div>"
            "<div style=\'font-family:monospace;font-size:11px;font-weight:700;color:#1A1B2E;"
            "margin-bottom:4px;\'>QR MAHASISWA</div>"
            "<div style=\'font-size:10px;color:#7C3AED;margin-bottom:8px;\'>"
            "Scan → pilih Kantin 1 atau Kantin 2</div>"
            f"<div style=\'background:#F5F3FF;border:1px solid #DDD6FE;border-radius:8px;"
            f"padding:5px 8px;font-family:monospace;font-size:9px;color:#5B21B6;"
            f"word-break:break-all;\'>{url_mhs}</div>"
            "</div>",
            unsafe_allow_html=True
        )
        qr_mhs_buf   = buat_qr(url_mhs, fill_color="#7C3AED")
        qr_mhs_bytes = qr_mhs_buf.getvalue()
        st.image(qr_mhs_bytes, caption="Scan untuk review kantin", use_container_width=True)
        st.download_button(
            "⬇️  Download QR Mahasiswa",
            data=qr_mhs_bytes,
            file_name="QR_Mahasiswa_SmartKantin_FMIPA_UHO.png",
            mime="image/png",
            use_container_width=True,
            key="dl_mhs"
        )

    # ── QR ADMIN ──
    with col_b:
        st.markdown(
            "<div style=\'background:#FFFFFF;border:2px solid #4338CA;border-radius:20px;"
            "padding:18px 14px 14px;text-align:center;margin-bottom:10px;\'>"
            "<div style=\'font-size:28px;margin-bottom:6px;\'>🔐</div>"
            "<div style=\'font-family:monospace;font-size:11px;font-weight:700;color:#1A1B2E;"
            "margin-bottom:4px;\'>QR ADMIN</div>"
            "<div style=\'font-size:10px;color:#4338CA;margin-bottom:8px;\'>"
            "Khusus pengelola kantin</div>"
            f"<div style=\'background:#EEF2FF;border:1px solid #C7D2FE;border-radius:8px;"
            f"padding:5px 8px;font-family:monospace;font-size:9px;color:#1D4ED8;"
            f"word-break:break-all;\'>{url_admin}</div>"
            "</div>",
            unsafe_allow_html=True
        )
        qr_adm_buf   = buat_qr(url_admin, fill_color="#4338CA")
        qr_adm_bytes = qr_adm_buf.getvalue()
        st.image(qr_adm_bytes, caption="Scan untuk masuk admin", use_container_width=True)
        st.download_button(
            "⬇️  Download QR Admin",
            data=qr_adm_bytes,
            file_name="QR_Admin_SmartKantin_FMIPA_UHO.png",
            mime="image/png",
            use_container_width=True,
            key="dl_adm"
        )

    st.markdown(
        "<div style=\'background:#F8FAFC;border:1px solid #E5E9F2;border-radius:14px;"
        "padding:14px 18px;margin-top:10px;text-align:center;\'>"
        "<div style=\'font-size:12px;color:#64748B;\'>"
        "💡 <strong>Cara pakai:</strong> Cetak kedua QR di atas · "
        "Tempel QR Mahasiswa di area kantin · Simpan QR Admin untuk pengelola saja."
        "</div></div>",
        unsafe_allow_html=True
    )

# ══════════════════════════════════════════════════════════════════════════════
# 4. INFO MODEL
# ══════════════════════════════════════════════════════════════════════════════
elif menu == "📎  Info Model":
    page_header("Info Model", "Informasi model sentimen yang aktif digunakan")
    if model_data:
        mdl   = model_data["model"]
        tfidf = model_data["tfidf"]
        import os
        ukuran = round(os.path.getsize(os.path.join(_BASE, "model", "model_sentimen.pkl")) / 1024, 1)

        c1, c2, c3 = st.columns(3)
        c1.metric("Algoritma",      type(mdl).__name__)
        c2.metric("Jumlah Fitur",   f"{len(tfidf.vocabulary_)} kata")
        c3.metric("Ukuran Model",   f"{ukuran} KB")

        st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)

        c4, c5 = st.columns(2)
        c4.metric("Kelas Sentimen", ", ".join(mdl.classes_))
        c5.metric("Status",         "✅ Aktif & Berjalan")

        sec_label("Uji Coba Model")
        uji_teks = st.text_input("Masukkan teks untuk diuji:", placeholder="contoh: makanannya enak sekali")
        if uji_teks.strip():
            from utils import analyze_sentiment
            hasil, skor = analyze_sentiment(uji_teks.strip(), model_data)
            warna = {"Positif": "#10B981", "Negatif": "#EF4444", "Netral": "#F59E0B"}
            w = warna.get(hasil, "#6B7280")
            st.markdown(
                f"<div style='padding:14px 18px;background:{w}22;border:1.5px solid {w}44;"
                f"border-radius:12px;margin-top:8px;'>"
                f"<b style='color:{w};font-size:16px'>{hasil}</b>"
                f"<span style='color:#6B7280;font-size:13px;margin-left:10px;'>Keyakinan: {skor}%</span></div>",
                unsafe_allow_html=True
            )
    else:
        st.error("Model belum ditemukan! Pastikan file model/ sudah ada.")


# ══════════════════════════════════════════════════════════════════════════════
# 5. KELOLA ADMIN
# ══════════════════════════════════════════════════════════════════════════════
elif menu == "👥  Kelola Admin":
    page_header("Kelola Admin","Daftar akun admin yang terdaftar di sistem")
    users = load_users()
    if users:
        rows = [{"Username":u,"Nama":i.get("nama","–"),"Tanggal Daftar":i.get("tanggal_daftar","–")} for u,i in users.items()]
        st.dataframe(pd.DataFrame(rows), use_container_width=True)
    else:
        st.info("Belum ada admin terdaftar.")
