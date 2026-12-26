# Timbang Rasa — Analisis Sentimen Indonesia, Inggris, dan Campuran

Website yang menerima teks ulasan/komentar berbahasa Indonesia, Inggris, atau campuran
keduanya (code-mixing), lalu menampilkan sentimen (Positif / Netral / Negatif), tingkat
keyakinannya, dan bahasa yang terdeteksi (persentase per bahasa + label tiap kata).

## Tampilan
<img width="1366" height="1190" alt="Timbang Rasa" src="https://github.com/user-attachments/assets/6af400b5-8765-47a5-bee2-23e30a6015a7" />

## Cara kerja 

1. `bahasa.py` memberi label bahasa **per kata** (Indonesia / Inggris / ambigu / tidak dikenal)
   dari frekuensi kata di pustaka `wordfreq`.
2. Dua model Naive Bayes (TF-IDF + Multinomial NB) dilatih terpisah:
   - `model_id.pkl`: SmSA (IndoNLU) + dataset campuran ID-EN
   - `model_en.pkl`: dataset berbahasa Inggris (0=negatif, 1=netral, 2=positif)
3. `multibahasa.py` menggabungkan probabilitas kedua model dengan bobot = porsi bahasa
   (dihitung dari kata isi; kata sambung Inggris tidak dihitung karena model Inggris tidak memakainya).
   Contoh: teks 80% Indonesia dan 20% Inggris -> suara model Indonesia 0,8 dan model Inggris 0,2.

## Struktur

```
data/
  indo/      train_preprocess.tsv, valid_preprocess.tsv   (SmSA)
  english/   sentiment_data.csv
  mixed/     training.csv, validation.csv, test.csv        (campuran ID-EN)
preprocess.py    pembersihan teks (+ bersihkan_en untuk model Inggris)
bahasa.py        deteksi bahasa per kata
multibahasa.py   penggabungan dua model + kata berpengaruh
train.py         melatih model_id.pkl dan model_en.pkl, menulis evaluasi.txt
app.py           backend Flask + API /api/analisis
static/          style css dan javasript untuk tampilan
templates/       tampilan web
```

## Menjalankan di komputer

```
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python train.py                    # wajib sekali: membuat model_id.pkl, model_en.pkl, evaluasi.txt
python app.py                      # buka http://127.0.0.1:5000
```

`train.py` perlu beberapa puluh detik. Latih ulang setelah `pip install -r requirements.txt`,
supaya versi scikit-learn saat melatih dan saat menjalankan aplikasi sama.

## Hasil evaluasi 

| Kelompok teks                | Model ID saja | Model EN saja | Gabungan |
| ---------------------------- | ------------- | ------------- | -------- |
| Indonesia (SmSA, validasi)   | ±0,87         | ±0,11         | ±0,87    |
| Campuran ID-EN (test)        | ±0,60         | ±0,28         | ±0,58    |
| Inggris (test, sampel 3.000) | ±0,36         | ±0,64         | ±0,64    |

Catatan penting:

- Penggabungan unggul bila dilihat di **semua** kelompok sekaligus; model tunggal hanya baik di satu bahasa.
- Pada data campuran, model Indonesia saja yang sedikit lebih tinggi daripada yang gabungan (selisih kecil).
- Dataset Inggris yang dipakai sudah dibuang kata sambungnya dan banyak berisi tweet/komentar politik,
  jadi model Inggris lebih lemah untuk ulasan produk. Datanya perlu diganti dengan ulasan tentang produk bila ingin lebih akurat.
- Naive Bayes cenderung terlalu percaya diri: persentase keyakinan bukan peluang yang terkalibrasi.

## Sumber Data
1. [Indonesia](https://www.kaggle.com/datasets/alvinhanafie/dataset-for-indonesian-sentiment-analysis/data)
2. [Inggris](https://www.kaggle.com/datasets/abdelmalekeladjelet/sentiment-analysis-dataset)
3. [Campuran Indonesia & Inggris](https://github.com/laksmitawidya/indonglish-dataset)
