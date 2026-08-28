# 🌱 Smart Irrigation

Smart Irrigation adalah project sistem penyiraman tanaman otomatis berbasis **IoT** menggunakan **ESP32**, sensor kelembapan tanah, dan aplikasi web berbasis **Flask**.

Sistem ini dapat memantau kelembapan tanah, mengontrol status pompa, menyimpan data monitoring ke database MySQL, serta menampilkan data secara realtime melalui dashboard web.

---

## ✨ Fitur

- 🔐 Login pengguna
- 📊 Dashboard monitoring
- 💧 Monitoring kelembapan tanah
- 🚰 Status pompa ON/OFF
- 📈 Grafik kelembapan
- 🕒 Riwayat monitoring
- 🔍 Pencarian data riwayat
- ⚙️ Pengaturan batas kelembapan
- 🔄 REST API untuk ESP32
- 🗄️ Penyimpanan data menggunakan MySQL

---

## 🛠️ Teknologi

Project ini menggunakan:

- Python
- Flask
- MySQL
- HTML
- CSS
- JavaScript
- Bootstrap 5
- Chart.js
- ESP32
- Soil Moisture Sensor

---

## 📁 Struktur Project

```text
smart-irrigation/
│
├── app.py
├── config.py
├── config.example.py
├── requirements.txt
├── .gitignore
├── README.md
│
├── templates/
│   ├── layout.html
│   ├── login.html
│   ├── dashboard.html
│   ├── monitoring.html
│   ├── history.html
│   └── settings.html
│
└── static/
    └── css/
        └── style.css
```

> `config.py` tidak disertakan di repository karena berisi konfigurasi rahasia.

---

# ⚙️ Instalasi

## 1. Clone Repository

```bash
git clone https://github.com/USERNAME/smart-irrigation.git
```

Masuk ke folder project:

```bash
cd smart-irrigation
```

---

## 2. Buat Virtual Environment

```bash
python3 -m venv venv
```

Aktifkan virtual environment:

```bash
source venv/bin/activate
```

---

## 3. Install Dependencies

```bash
pip install -r requirements.txt
```

---

## 4. Buat File Konfigurasi

Salin file contoh:

```bash
cp config.example.py config.py
```

Kemudian edit:

```bash
nano config.py
```

Contoh konfigurasi:

```python
MYSQL_HOST = "localhost"
MYSQL_USER = "your_mysql_username"
MYSQL_PASSWORD = "your_mysql_password"
MYSQL_DB = "smart_irrigation"

SECRET_KEY = "your_secret_key"
```

---

## 🗄️ Database

Buat database MySQL:

```sql
CREATE DATABASE smart_irrigation;
```

Pastikan database dan tabel yang dibutuhkan sudah dibuat sebelum menjalankan aplikasi.

---

## ▶️ Menjalankan Aplikasi

Aktifkan virtual environment:

```bash
source venv/bin/activate
```

Jalankan aplikasi:

```bash
python3 app.py
```

Kemudian buka browser:

```text
http://127.0.0.1:5000
```

---

# 🔌 API

## Status Server

```text
GET /api/status
```

Contoh response:

```json
{
    "status": "success",
    "server": "online",
    "database": "connected",
    "api": "ready"
}
```

---

## Data Sensor Terbaru

```text
GET /api/latest
```

---

## Riwayat Sensor

```text
GET /api/history
```

---

## Kirim Data Sensor

```text
POST /api/sensor
```

Contoh JSON:

```json
{
    "kelembapan": 45,
    "status_pompa": "OFF"
}
```

---

## Dashboard API

```text
GET /api/dashboard
```

---

## ⚙️ Pengaturan Sistem

API ini digunakan untuk mengambil pengaturan batas kelembapan yang nantinya dapat digunakan oleh ESP32.

```text
GET /api/settings
```

---

# 🔄 Alur Sistem

```text
Soil Moisture Sensor
        │
        ▼
      ESP32
        │
        ▼
     Flask API
        │
        ▼
      MySQL
        │
        ▼
 Web Dashboard
```

---

# 👨‍💻 Pengembangan

Project ini dibuat sebagai project pembelajaran dan pengembangan sistem **Smart Irrigation berbasis IoT**.

---

## 📌 Catatan

File berikut tidak di-upload ke repository:

```text
config.py
```

Karena file tersebut dapat berisi:

- Username database
- Password database
- SECRET_KEY

Gunakan `config.example.py` sebagai template untuk membuat `config.py`.

---

## 📄 License

Project ini dibuat untuk keperluan pembelajaran dan pengembangan.
