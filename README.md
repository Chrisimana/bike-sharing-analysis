# 🚲 Bike Sharing Analytics: Analisis Data & Dashboard Interaktif

Proyek akhir kelas **Belajar Fundamental Analisis Data** dalam program **Coding Camp powered by DBS Foundation x Dicoding**.

Proyek ini menganalisis data penyewaan sepeda di Washington D.C. (2011–2012) untuk menjawab: *kapan, di musim apa, dan dalam kondisi cuaca seperti apa sepeda paling banyak disewa?* Hasilnya disajikan dalam notebook analisis dan dashboard interaktif.

🔗 **Dashboard (live):** ...

<!-- Setelah mengunggah ke GitHub, ganti USERNAME dan REPO lalu aktifkan badge Colab di bawah:
[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/USERNAME/REPO/blob/main/Proyek_Analisis_Data.ipynb) -->


---

## 📌 Ringkasan Temuan

| # | Pertanyaan bisnis | Temuan utama |
|---|---|---|
| 1 | Bagaimana penyewaan antar musim, dan pertumbuhannya 2011 → 2012? | **Musim Panas tertinggi (≈5.644 sewa/hari)** dan **Musim Dingin terendah (≈2.604/hari)**, selisih ≈2,2×. Rata-rata harian tumbuh **+64%** (3.406 → 5.600). |
| 2 | Jam berapa penyewaan tertinggi, hari kerja vs hari libur? | **Hari kerja:** puncak 08:00 (≈477) dan **17:00 (≈525)**, pola komuter. **Hari libur:** puncak ≈13:00 (≈373), pola rekreasi. |
| 3 | Distribusi hari High vs Low Demand pada 2012 dan kondisi cuacanya? | **68,6% hari High Demand** vs **4,1% Low Demand**. Hari Low Demand cenderung dingin (≈11 °C) dan sebagian besar berkabut/hujan. Korelasi suhu–penyewaan **+0,63**. |

**Rekomendasi:** siapkan stok sepeda di titik komuter sebelum 07:00 dan 16:00 pada hari kerja, jadwalkan perawatan armada saat Musim Dingin, dan beri insentif pada musim/cuaca berpermintaan rendah.

<p align="center">
  <img src="assets/01_penyewaan_per_musim.png" width="49%" alt="Penyewaan per musim">
  <img src="assets/02_pola_jam.png" width="49%" alt="Pola jam sibuk">
</p>

> ⚠️ **Catatan kualitas data:** dokumentasi dataset melabeli kode musim `1 = Spring`, namun tanggalnya menunjukkan kode 1 = Januari–Maret (musim dingin). Proyek ini mengoreksi label sesuai kalender sebenarnya (dibuktikan di bagian *Assessing Data* pada notebook).

---

## 🧰 Alur & Teknologi

- **Data wrangling:** gathering, assessing (missing value, duplikat, konsistensi `day` vs `hour`, outlier IQR, validasi label musim), cleaning (tipe data, label, denormalisasi suhu/kelembapan/angin)
- **EDA:** agregasi per musim, tahun, jam, cuaca; korelasi; *manual grouping* (Low/Medium/High Demand)
- **Visualisasi:** Matplotlib & Seaborn (notebook), Plotly (dashboard)
- **Dashboard:** Streamlit dengan filter rentang tanggal dan musim, insight yang ikut berubah mengikuti filter
- **Bahasa & library:** Python, pandas, NumPy, Matplotlib, Seaborn, Plotly, Streamlit

## 📊 Fitur Dashboard

- Ringkasan KPI: total penyewaan, rata-rata harian, puncak harian, dan pertumbuhan 2012 vs 2011
- Tren per musim (rata-rata, 2011 vs 2012, *casual* vs *registered*)
- Pola jam sibuk hari kerja vs hari libur
- Pengaruh cuaca dan suhu (disertai korelasi)
- Segmentasi hari berdasarkan tingkat permintaan
- Kesimpulan dan rekomendasi bisnis

## 🗂️ Struktur Repositori

```
├── dashboard.py                  # Aplikasi Streamlit
├── Proyek_Analisis_Data.ipynb    # Notebook analisis lengkap (dengan output)
├── data/
│   ├── day.csv                   # Data harian (731 baris)
│   └── hour.csv                  # Data per jam (17.379 baris)
├── assets/                       # Gambar hasil visualisasi untuk README
├── .streamlit/config.toml        # Konfigurasi tema Streamlit
├── requirements.txt
├── url.txt                       # Tautan dashboard
└── README.md
```

## ▶️ Menjalankan Secara Lokal

```bash
# 1. Clone repositori
git clone https://github.com/USERNAME/REPO.git
cd REPO

# 2. (Opsional) buat virtual environment
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# 3. Instal dependensi
pip install -r requirements.txt

# 4. Jalankan dashboard
streamlit run dashboard.py
```

Untuk membuka notebook: `jupyter notebook Proyek_Analisis_Data.ipynb` atau unggah ke Google Colab (jika file data belum ada, notebook akan meminta Anda mengunggah `day.csv` dan `hour.csv` dari folder `data/`).

## 📚 Sumber Data

Bike Sharing Dataset (Capital Bikeshare, Washington D.C., 2011–2012), UCI Machine Learning Repository.
Fanaee-T, H., & Gama, J. (2013). *Event labeling combining ensemble detectors and background knowledge.* Progress in Artificial Intelligence.

## 👤 Penulis

**Christian Imanuel Admojo** · ID Dicoding: `chrisimana`
