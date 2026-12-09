# 🚆 Commuter Rail Ridership Dashboard (Bokeh)

![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)
![Bokeh](https://img.shields.io/badge/Bokeh-3.x-E6522C)
![pandas](https://img.shields.io/badge/pandas-2.x-150458?logo=pandas&logoColor=white)
![Output](https://img.shields.io/badge/Output-Standalone%20HTML-4F46E5)
![License](https://img.shields.io/badge/License-MIT-12A150)

Dashboard deret waktu (*time-series*) interaktif berbasis **Python** dan **Bokeh** untuk membandingkan volume penumpang harian kereta komuter di **4 stasiun utama selama 2 tahun** (2024–2025; 2.924 baris observasi).

Hasil visualisasi diekspor menjadi **satu file HTML mandiri** (BokehJS sudah ter-embed) sehingga dapat dibuka langsung di browser tanpa server dan tanpa koneksi internet.

**Author:** [Roji Ihsan Azmi](https://github.com/rojiihsanazmi)

---

## 🖼️ Preview

![Commuter Rail Ridership Bokeh Dashboard](screenshots/preview.png)

---

## ✨ Fitur Utama

- **Linked 2×2 Gridplot:** Empat grafik batang vertikal (`vbar`) untuk stasiun *Manggarai*, *Tanah Abang*, *Depok*, dan *Bekasi* yang berbagi satu objek `Range1d` pada sumbu X sehingga proses *pan* dan *zoom* berjalan serentak.
- **Diferensiasi Hari Kerja vs Akhir Pekan:** Pewarnaan otomatis menggunakan `CategoricalColorMapper` (*Indigo* untuk Hari Kerja, *Amber* untuk Akhir Pekan).
- **Multi-Year Tabs:** Perpindahan cepat antara **Tahun 1 (2024)** dan **Tahun 2 (2025)** melalui komponen `Tabs` & `TabPanel`.
- **Focused Initial Window & Bounds:** Tampilan awal difokuskan pada **30 hari pertama** dengan batas geser (`bounds`) agar grafik tetap berada di rentang data, plus tombol *Reset* untuk kembali ke jendela awal.
- **KPI Summary Cards:** Menampilkan rata-rata penumpang hari kerja, rata-rata akhir pekan, persentase pertumbuhan tahun ke-2, dan stasiun tersibuk.
- **Interactive Hover & Toolbar:** Tooltip tanggal, tipe hari, serta jumlah penumpang berformat ribuan (`xpan`, `xwheel_zoom`, `reset`, `save`).

---

## 📊 Ringkasan Data (Data Sintetis, Seed 42)

- Rata-rata hari kerja mencapai **41.761** penumpang per stasiun per hari dibanding **23.772** pada akhir pekan (**43% lebih sepi**).
- Total penumpang tahun 2025 tumbuh **+4,5%** dibanding tahun 2024 (`54.750.680` vs `52.391.197` penumpang).
- **Manggarai** merupakan stasiun tersibuk (rata-rata **47.813** penumpang/hari), sedangkan **Tanah Abang** memiliki penurunan akhir pekan paling kecil mengikuti karakteristik stasiun kawasan niaga/belanja.

> Catatan: Seluruh data bersifat sintetis (`seed=42`) dengan tren pertumbuhan tahunan, efek musiman, dan variasi hari kerja/akhir pekan untuk demonstrasi visualisasi interaktif.

---

## 🚀 Cara Menjalankan

### 1. Siapkan environment
```bash
# macOS / Linux
python -m venv .venv
source .venv/bin/activate

# Windows (PowerShell)
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 2. Install dependensi
```bash
pip install -r requirements.txt
```

### 3. Jalankan dashboard
```bash
python dashboard.py             # membuat output/penumpang_komuter.html dan membukanya di browser
python dashboard.py --no-show   # hanya membuat file HTML tanpa membuka browser
```

> File `output/penumpang_komuter.html` sudah tersedia dan dapat langsung dibuka di browser.

### 4. Jalankan unit test
```bash
python -m unittest discover -s tests -v
```

---

## 🗂️ Struktur Project

```
commuter-rail-bokeh/
├── dashboard.py                 # Generator data, gridplot 2x2, tabs, & layout Bokeh
├── theme.py                     # Palet warna, kartu KPI/HTML, gaya figure, & export HTML
├── requirements.txt             # Dependensi Python
├── LICENSE                      # Lisensi MIT
├── .gitignore
├── output/
│   └── penumpang_komuter.html   # Hasil render HTML mandiri
├── screenshots/
│   └── preview.png              # Cuplikan tampilan dashboard
└── tests/
    └── test_dashboard.py        # Unit test generator data & pembangunan layout
```

---

## 🔧 Kustomisasi

- **Menggunakan data operasional riil:** Ganti fungsi `generate_data()` di `dashboard.py` dengan pembacaan CSV/DataFrame yang memiliki kolom `stasiun`, `tanggal`, `penumpang`, dan `tipe_hari`.
- **Mengubah stasiun:** Edit dictionary `STASIUN` di `dashboard.py` (layout gridplot 2×2 dirancang untuk 4 stasiun).
- **Mengubah rentang tampilan awal:** Ubah nilai konstanta `JENDELA_AWAL` di `dashboard.py`.
- **Memperkecil ukuran HTML:** Ubah `INLINE` menjadi `CDN` pada `theme.py` jika dashboard selalu dibuka dalam keadaan online.

---

## 🛠️ Tech Stack

[Python](https://www.python.org/) · [Bokeh](https://docs.bokeh.org/) 3.x · [pandas](https://pandas.pydata.org/) · [NumPy](https://numpy.org/) · [Jinja2](https://jinja.palletsprojects.com/)

---

© 2026 Roji Ihsan Azmi · Lisensi [MIT](LICENSE)
