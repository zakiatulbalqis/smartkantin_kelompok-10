import os, json, pickle, hashlib
import numpy as np
from datetime import datetime

# Gunakan path absolut berdasarkan lokasi utils.py
# Supaya mahasiswa.py dan admin.py baca/tulis file yang SAMA
_BASE = os.path.dirname(os.path.abspath(__file__))

DATA_FILE    = os.path.join(_BASE, "data", "reviews.json")
USERS_FILE   = os.path.join(_BASE, "data", "users.json")
MODEL_FILE   = os.path.join(_BASE, "model", "model_sentimen.pkl")
TFIDF_FILE   = os.path.join(_BASE, "model", "tfidf.pkl")
STEMMER_FILE = os.path.join(_BASE, "model", "stemmer.pkl")

# ── Reviews ───────────────────────────────────────────────────────────────────
def load_reviews():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def save_reviews(reviews):
    os.makedirs(os.path.join(_BASE, "data"), exist_ok=True)
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(reviews, f, ensure_ascii=False, indent=2)

# ── Model ─────────────────────────────────────────────────────────────────────
def load_model():
    try:
        with open(MODEL_FILE,  "rb") as f: model   = pickle.load(f)
        with open(TFIDF_FILE,  "rb") as f: tfidf   = pickle.load(f)
        with open(STEMMER_FILE,"rb") as f: stemmer = pickle.load(f)
        return {"model": model, "tfidf": tfidf, "stemmer": stemmer}
    except Exception as e:
        print(f"[load_model] gagal: {e}")
        return None

def analyze_sentiment(text, model_data):
    if model_data is None:
        return "Netral", 50
    try:
        try:
            teks = model_data["stemmer"].stem(text.lower())
        except Exception:
            teks = text.lower()

        vec    = model_data["tfidf"].transform([teks])
        pred   = model_data["model"].predict(vec)[0]

        scores = model_data["model"].decision_function(vec)[0]
        exp_s  = np.exp(scores - np.max(scores))
        proba  = exp_s / exp_s.sum()
        skor   = int(np.max(proba) * 100)

        return str(pred), skor
    except Exception as e:
        print(f"[analyze_sentiment] error: {e}")
        return "Netral", 50

# ── Auth ──────────────────────────────────────────────────────────────────────
def hash_password(pw):
    return hashlib.sha256(pw.encode()).hexdigest()

def load_users():
    if os.path.exists(USERS_FILE):
        with open(USERS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

def save_users(users):
    os.makedirs(os.path.join(_BASE, "data"), exist_ok=True)
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(users, f, ensure_ascii=False, indent=2)

def register_user(username, password, nama, email=""):
    users = load_users()
    if username in users:
        return False, "Username sudah digunakan!"
    # Cek duplikat email
    if email:
        for u in users.values():
            if u.get("email", "").lower() == email.lower().strip():
                return False, "Email sudah terdaftar!"
    users[username] = {
        "password": hash_password(password),
        "nama": nama,
        "email": email.lower().strip(),
        "tanggal_daftar": datetime.now().strftime("%Y-%m-%d %H:%M"),
    }
    save_users(users)
    return True, "Registrasi berhasil!"

def login_user(username, password):
    users = load_users()
    if username not in users:
        return False, "Username tidak ditemukan!"
    if users[username]["password"] != hash_password(password):
        return False, "Password salah!"
    return True, users[username]["nama"]

def reset_password_by_email(email, new_password):
    """Cari akun berdasarkan email, ganti password-nya. Return (ok, username_or_msg)."""
    users = load_users()
    for username, data in users.items():
        if data.get("email", "").lower() == email.lower().strip():
            users[username]["password"] = hash_password(new_password)
            save_users(users)
            return True, username
    return False, "Email tidak ditemukan!"
