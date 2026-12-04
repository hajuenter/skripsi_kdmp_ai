# Scraping & Analisis Data

## Koperasi Desa Merah Putih

Proyek ini mengumpulkan dan menganalisis komentar dari media sosial terkait topik **Koperasi Desa Merah Putih**. Data diambil menggunakan teknik scraping dan API resmi, lalu diolah untuk analisis lebih lanjut seperti pelabelan sentimen dan visualisasi hasil.

---

## Teknologi yang Digunakan

- **Python + Jupyter Notebook (`.ipynb`)**
- **Apify** → scraping komentar TikTok dan balasan X (Twitter)
- **YouTube Data API v3** → mengambil komentar video YouTube
- **Pandas** → pengolahan dan manipulasi data
- **Matplotlib / Seaborn** → pembuatan grafik visualisasi
- **python-dotenv** → manajemen API key melalui environment variables

---

## Struktur Project

```text
project_kdmp_ai/                    # root repository
│
├── preprocessing/                  # folder siap pakai (kosong, ada .gitkeep)
│   ├── dataset/.gitkeep
│   └── notebook/.gitkeep
│   └── plan.txt
│
├── scraping/                       # inti proses scraping dan analisis
│   ├── .env                        # API key & token (buat sendiri, tidak di-commit)
│   ├── code_merge_data.py          # gabungkan data berlabel -> dataset final
│   ├── code_visualisation.py       # generate grafik dari dataset final
│   ├── link_source_scraping.txt    # daftar URL sumber data (YouTube, TikTok, X)
│   ├── propmt_labelling.txt        # acuan/pedoman pelabelan sentimen & aspek
│   ├── target_dataset.txt          # target jumlah data per platform
│   ├── tools_scraping.txt          # daftar Apify actor & API yang digunakan
│   │
│   ├── results/                    # hasil scraping mentah (.csv)
│   │   ├── tiktok_comments.csv
│   │   ├── x_comments.csv
│   │   └── youtube_comments.csv
│   │
│   ├── results_clean/              # hasil setelah pembersihan/normalisasi
│   │   ├── tiktok_comments_normalized.csv
│   │   ├── x_comments_normalized.csv
│   │   └── youtube_comments_normalized.csv
│   │
│   ├── results_label/              # data yang sudah dilabeli sentimen & aspek
│   │   ├── tiktok_comments_labeled.csv
│   │   ├── x_comments_labeled.csv
│   │   └── youtube_comments_labeled.csv
│   │
│   ├── results_final/              # dataset final hasil penggabungan
│   │   └── dataset_labeled_final.csv
│   │
│   ├── results_visualisation/      # output grafik (.png)
│   │   ├── 01_distribusi_sentimen.png
│   │   ├── 02_distribusi_aspek.png
│   │   ├── 03_sentimen_per_sumber.png
│   │   ├── 04_aspek_per_sumber.png
│   │   ├── 05_heatmap_sentimen_aspek.png
│   │   ├── 06_panjang_teks.png
│   │   └── 07_komposisi_sumber.png
│   │
│   ├── scrape_tiktok/
│   │   └── scraping.ipynb          # scraping komentar TikTok
│   │
│   ├── scrape_x/
│   │   └── scraping.ipynb          # scraping balasan X (Twitter)
│   │
│   └── scrape_youtube/
│       └── scraping.ipynb          # scraping komentar YouTube
│
├── venv/                           # virtual environment (tidak di-commit)
├── .gitignore
├── LICENSE                         # lisensi MIT
├── README.md                       # dokumentasi project (file ini)
└── requirements.txt                # daftar dependency Python
```

> `venv/`, `.env`, dan folder hasil (`results/`, `results_clean/`, `results_label/`, `results_final/`, `results_visualisation/`) **tidak ikut di-commit** ke repository (lihat `.gitignore` di root project).

---

## Konfigurasi Environment

Salin `scraping/.env.example` menjadi `scraping/.env`, lalu isi nilainya:

```bash
# Windows (PowerShell)
Copy-Item scraping\.env.example scraping\.env

# Linux / macOS
cp scraping/.env.example scraping/.env
```

Isi file `.env` (jangan sampai ter-commit ke git):

```env
API_TOKEN=your_apify_token_here
API_TOKEN_BACKUP=your_apify_backup_token_here
YOUTUBE_API_KEY=your_youtube_api_key_here
X_COOKIES=auth_token=xxx; ct0=yyy; twid=zzz
```

---

## Instalasi

Dari **root project** (`project_kdmp_ai/`):

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux / macOS
source venv/bin/activate

pip install -r requirements.txt
```

---

## Cara Menjalankan

Semua skrip Python di folder `scraping/` menggunakan path relatif otomatis dari lokasi file skrip itu sendiri, sehingga bisa dijalankan dari root project maupun dari folder lain. Hasil disimpan di bawah folder `scraping/`, dan key API dibaca dari `scraping/.env`.

### 1. Scraping TikTok

Buka `scraping/scrape_tiktok/scraping.ipynb`, atur daftar `postURLs` dan jumlah komentar, lalu jalankan semua cell. Hasil disimpan ke `scraping/results/tiktok_comments.csv`.

### 2. Scraping YouTube

Buka `scraping/scrape_youtube/scraping.ipynb`, tambahkan atau ubah `VIDEO_IDS`, lalu jalankan semua cell. Hasil disimpan ke `scraping/results/youtube_comments.csv`.

### 3. Scraping X (Twitter)

Buka `scraping/scrape_x/scraping.ipynb`, atur `TWEET_URLS`, `MAX_DEPTH`, dan `ONLY_DIRECT_REPLIES`, lalu jalankan semua cell. Butuh Apify actor [Twitter (X) Comment Scraper](https://apify.com/muhammetakkurtt/twitter-x-comment-scraper) dan cookie akun X di `X_COOKIES`.

Hasil disimpan ke `scraping/results/x_comments.csv`.

Daftar URL sumber lengkap ada di `scraping/link_source_scraping.txt`.

### 4. Pelabelan

Dataset yang sudah dilabeli tersedia di `scraping/results_label/` sebagai file `.csv`:

| Platform | File                                                        |
| -------- | ----------------------------------------------------------- |
| TikTok   | `results_label/tiktok_comments_labeled.csv` (500 baris)     |
| X        | `results_label/x_comments_labeled.csv` (500 baris)          |
| YouTube  | `results_label/youtube_comments_labeled.csv` (4.000 baris)  |

Setiap file memiliki kolom tambahan:
- `Sentimen` → Negatif, Netral, atau Positif
- `Aspek` → Regulasi atau Politik, Infrastruktur Fisik, Kelembagaan atau Tata Kelola, Ekonomi atau Unit Usaha, Operasional dan Pengadaan

Acuan pelabelan ada di `scraping/propmt_labelling.txt`.

### 5. Penggabungan Dataset

Setelah pelabelan selesai, gabungkan ketiga platform menjadi satu dataset final di `scraping/results_final/`.

Dari root project (`project_kdmp_ai/`):

```bash
python scraping/code_merge_data.py
```

Skrip membaca data berlabel dari `results_label/`, menyelaraskan kolomnya ke satu skema baku, lalu menyimpan hasil ke `results_final/dataset_labeled_final.csv`:

- Total 5.000 baris (TikTok 500, X 500, YouTube 4.000)
- Kolom: `id`, `text`, `Sentimen`, `Aspek`, `Sumber`

Opsi tambahan:

```bash
python scraping/code_merge_data.py --dry-run   # hanya validasi, tidak menulis file
```

### 6. Visualisasi

Dari root project (`project_kdmp_ai/`):

```bash
python scraping/code_visualisation.py
```

Output grafik disimpan di `scraping/results_visualisation/`:

- `01_distribusi_sentimen.png`       → Distribusi sentimen keseluruhan
- `02_distribusi_aspek.png`          → Distribusi aspek keseluruhan
- `03_sentimen_per_sumber.png`       → Sentimen per platform (jumlah + komposisi)
- `04_aspek_per_sumber.png`          → Aspek per platform (100% stacked bar)
- `05_heatmap_sentimen_aspek.png`    → Tabulasi silang sentimen x aspek
- `06_panjang_teks.png`              → Sebaran panjang komentar (jumlah kata)
- `07_komposisi_sumber.png`          → Komposisi jumlah data per platform

Opsi tambahan:

```bash
python scraping/code_visualisation.py --input path/ke/dataset.csv --output-dir path/keluaran
```

---

## Output Data

- `.csv` → untuk pemrosesan data
- `.png` → grafik untuk laporan

---

## Lisensi

Proyek ini menggunakan lisensi **MIT**. Lihat file [LICENSE](LICENSE).

Copyright (c) 2026 ACH. BAHRUL MA'ARIP

---

## Tujuan Pengembangan

Proyek ini merupakan bagian dari:

- Pengumpulan dataset media sosial
- Analisis sentimen masyarakat
- Studi terhadap persepsi publik terkait **Koperasi Desa Merah Putih**

Project ini dikembangkan untuk keperluan penelitian dan pembelajaran dalam bidang data science dan machine learning.