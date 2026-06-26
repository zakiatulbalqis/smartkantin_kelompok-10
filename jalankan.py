"""
SmartKantin – Launcher dengan Ngrok
====================================
Jalankan: python jalankan.py
Cara dapat Ngrok token: https://dashboard.ngrok.com/get-started/your-authtoken
"""

import subprocess
import sys
import time
import os
import json

# ── Cek & install dependency ──────────────────────────────────────────────────
def install_if_missing(package):
    try:
        __import__(package)
    except ImportError:
        print(f"[*] Menginstall {package}...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", package, "-q"])

install_if_missing("pyngrok")
install_if_missing("streamlit")

from pyngrok import ngrok, conf

# ══════════════════════════════════════════════════════════════════════════════
# KONFIGURASI — isi token Ngrok kamu di sini
# Daftar gratis di: https://dashboard.ngrok.com/signup
# ══════════════════════════════════════════════════════════════════════════════
NGROK_TOKEN = "3FfJVCbrbvT7DAImHqK63FBCmJ6_3d57RTzRjNUyioxDtS1y1"   # ← Paste token Ngrok kamu di sini (wajib)

PORT_MAHASISWA = 8501
PORT_ADMIN     = 8502

# ══════════════════════════════════════════════════════════════════════════════

def tampilkan_banner():
    print("\n" + "═"*56)
    print("   SmartKantin FMIPA UHO – Launcher")
    print("═"*56)

def cek_token():
    global NGROK_TOKEN
    if not NGROK_TOKEN:
        print("\n⚠️  NGROK TOKEN belum diisi!")
        print("   1. Daftar gratis di: https://dashboard.ngrok.com/signup")
        print("   2. Login → salin token di halaman 'Your Authtoken'")
        print("   3. Paste di bawah ini:\n")
        NGROK_TOKEN = input("   Token Ngrok kamu: ").strip()
        if not NGROK_TOKEN:
            print("❌ Token tidak boleh kosong.")
            sys.exit(1)

def jalankan_streamlit(file, port):
    # Pastikan cwd selalu di folder project agar path data/reviews.json konsisten
    project_dir = os.path.dirname(os.path.abspath(__file__))
    cmd = [
        sys.executable, "-m", "streamlit", "run", file,
        "--server.port", str(port),
        "--server.headless", "true",
        "--browser.gatherUsageStats", "false",
    ]
    subprocess.Popen(cmd, cwd=project_dir,
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def buka_tunnel(port):
    tunnel = ngrok.connect(port, "http")
    return tunnel.public_url

def simpan_url(url_mahasiswa, url_admin):
    os.makedirs("data", exist_ok=True)
    with open("data/ngrok_url.json", "w") as f:
        json.dump({
            "url": url_mahasiswa,
            "admin_url": url_admin
        }, f)

def main():
    tampilkan_banner()
    cek_token()

    conf.get_default().auth_token = NGROK_TOKEN

    print("\n[1/4] Menjalankan aplikasi Mahasiswa (port 8501)...")
    jalankan_streamlit("mahasiswa.py", PORT_MAHASISWA)

    print("[2/4] Menjalankan aplikasi Admin (port 8502)...")
    jalankan_streamlit("admin.py", PORT_ADMIN)

    print("[3/4] Menunggu aplikasi siap...")
    time.sleep(4)

    # Tunnel untuk mahasiswa
    print("\n[4/4] Membuka tunnel Ngrok...")
    try:
        url_mahasiswa = buka_tunnel(PORT_MAHASISWA)
        print(f"      ✅ Tunnel mahasiswa: {url_mahasiswa}")
    except Exception as e:
        print(f"❌ Gagal buka tunnel mahasiswa: {e}")
        sys.exit(1)

    # Tunnel terpisah untuk admin
    try:
        url_admin = buka_tunnel(PORT_ADMIN)
        print(f"      ✅ Tunnel admin:     {url_admin}")
    except Exception as e:
        print(f"⚠️  Tunnel admin gagal (pakai lokal): {e}")
        try:
            import socket
            ip = socket.gethostbyname(socket.gethostname())
        except Exception:
            ip = "localhost"
        url_admin = f"http://{ip}:{PORT_ADMIN}"

    simpan_url(url_mahasiswa, url_admin)

    print("\n" + "═"*56)
    print("✅  BERHASIL! SmartKantin sudah online.\n")
    print(f"   📱 URL MAHASISWA (untuk QR Kantin A & B):")
    print(f"      {url_mahasiswa}")
    print(f"\n   🔐 URL ADMIN (untuk QR Admin):")
    print(f"      {url_admin}")
    print(f"\n   ⚡ Kedua URL aktif selama jendela ini terbuka.")
    print("   ⚡ Tekan Ctrl+C untuk menghentikan.\n")
    print("═"*56 + "\n")

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n[*] Menghentikan SmartKantin...")
        ngrok.kill()
        print("✅  Semua tunnel ditutup. Sampai jumpa!")

if __name__ == "__main__":
    main()
