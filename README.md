# SmartKantin FMIPA UHO – Final v4

## Struktur File
```
smartkantin_v4/
├── mahasiswa.py              ← App mahasiswa (scan QR → isi review)
├── admin.py                  ← App admin (register/login, dashboard, QR)
├── utils.py                  ← Fungsi bersama (auth, data, model)
├── requirements.txt
├── SmartKantin_FMIPA_UHO.ipynb  ← Notebook Colab (latih model)
├── data/
│   ├── reviews.json          ← Data review (auto-generated)
│   └── users.json            ← Data akun admin (auto-generated)
└── model/
    └── sentiment_model.pkl   ← Model dari Colab (letakkan di sini)
```

---

## Install
```bash
pip install -r requirements.txt
```

## Jalankan (2 terminal)
```bash
python jalankan.py
```
BERHASIL! SmartKantin sudah online.

   📱 URL MAHASISWA (untuk QR Kantin A & B):
      https://nanometer-ending-treadmill.ngrok-free.dev

   🔐 URL ADMIN (untuk QR Admin):
      https://nanometer-ending-treadmill.ngrok-free.dev

   ⚡ Kedua URL aktif selama jendela ini terbuka.
---

## Alur Sistem
1. Admin buka port 8502 → Register → Login
2. Admin ke menu QR Code → masukkan IP/URL → Generate & Download QR
3. Print QR, tempel di Kantin A dan B
4. Mahasiswa scan QR dengan HP → langsung ke form review
5. Mahasiswa isi rating & komentar → Submit (tanpa lihat hasil sentimen)
6. Admin lihat Dashboard → grafik & semua data review

---

## Cara Deploy agar HP bisa akses dari mana saja
Gunakan ngrok (gratis):
```bash
pip install pyngrok
ngrok http 8501
```
Salin URL ngrok → masukkan ke kolom URL di menu QR Code admin.
