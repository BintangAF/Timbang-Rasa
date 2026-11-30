"""Melatih dua model sentimen dan mengevaluasi gabungannya.

model_id.pkl : TF-IDF + Multinomial Naive Bayes, data: SmSA (Indonesia) + data campuran ID-EN
model_en.pkl : TF-IDF + Multinomial Naive Bayes, data: dataset berbahasa Inggris (stopword dibuang)

Saat prediksi, probabilitas kedua model digabung menurut porsi bahasa (multibahasa.py).
Ringkasan evaluasi dicetak dan disimpan ke evaluasi.txt (bahan untuk laporan).
"""
import time

import joblib
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline

from bahasa import deteksi_bahasa
from multibahasa import KELAS, proba_gabungan, proba_kelas
from preprocess import bersihkan, bersihkan_en

DATA = "data/"
ALPHA_KANDIDAT = (0.02, 0.05, 0.1, 0.3)
LABEL_EN = {0: "negative", 1: "neutral", 2: "positive"}
LABEL_CAMPURAN = {"Negatif": "negative", "Netral": "neutral", "Positif": "positive"}

LOG = []


def cetak(*bagian):
    teks = " ".join(str(b) for b in bagian)
    print(teks)
    LOG.append(teks)


# ---------------------------------------------------------------- memuat data
def tidak_kosong(df, prep=bersihkan):
    """Buang baris yang kosong setelah dibersihkan (mis. hanya berisi emoji)."""
    return df[df["teks"].map(lambda t: prep(t) != "")].reset_index(drop=True)


def muat_indo(path):
    """TSV tanpa header. File valid punya baris judul ("text\tsentiment"), jadi dibuang."""
    df = pd.read_csv(path, sep="\t", header=None, names=["teks", "label"]).dropna()
    return tidak_kosong(df[df["label"] != "sentiment"])


def muat_inggris(path):
    """CSV dengan kolom: (indeks), Comment, Sentiment (0=negatif, 1=netral, 2=positif)."""
    df = pd.read_csv(path, index_col=0).dropna(subset=["Comment", "Sentiment"])
    df = df.rename(columns={"Comment": "teks"})
    df["label"] = df["Sentiment"].astype(int).map(LABEL_EN)
    df = df[["teks", "label"]]
    bentrok = df.groupby("teks")["label"].transform("nunique") > 1   # teks sama, label berbeda
    df = df[~bentrok].drop_duplicates("teks")
    return tidak_kosong(df, bersihkan_en)


def muat_campuran(nama):
    df = pd.read_csv(f"{DATA}mixed/{nama}.csv").dropna()
    df["label"] = df["label"].map(LABEL_CAMPURAN)
    return tidak_kosong(df.rename(columns={"tweet": "teks"}).dropna())


# ------------------------------------------------------------------ melatih
def latih(train, val_sets, nama, prep=bersihkan):
    """Latih TF-IDF sekali, pilih alpha Naive Bayes terbaik (rata-rata akurasi di val_sets)."""
    t0 = time.time()
    tfidf = TfidfVectorizer(preprocessor=prep, ngram_range=(1, 2), min_df=2, sublinear_tf=True)
    X = tfidf.fit_transform(train["teks"])
    X_val = [(tfidf.transform(v["teks"]), v["label"]) for v in val_sets]
    terbaik = None
    for alpha in ALPHA_KANDIDAT:
        nb = MultinomialNB(alpha=alpha).fit(X, train["label"])
        skor = np.mean([accuracy_score(y, nb.predict(Xv)) for Xv, y in X_val])
        if terbaik is None or skor > terbaik[0]:
            terbaik = (skor, alpha, nb)
    skor, alpha, nb = terbaik
    cetak(f"[{nama}] data latih={len(train)} fitur={len(tfidf.vocabulary_)} "
          f"alpha terpilih={alpha} akurasi validasi={skor:.4f} ({time.time() - t0:.0f} dtk)")
    return Pipeline([("tfidf", tfidf), ("clf", nb)])


def info_bahasa(teks):
    h = [deteksi_bahasa(t) for t in teks]
    return np.array([x["porsi_en_isi"] for x in h]), np.array([x["jenis"] for x in h])


def laporan(judul, y, pred):
    cetak(f"\n=== {judul} ===")
    cetak(f"Akurasi: {accuracy_score(y, pred):.4f} | F1 rata-rata (macro): {f1_score(y, pred, average='macro'):.4f}")
    cetak(classification_report(y, pred, labels=KELAS, digits=3, zero_division=0))
    cetak("Confusion matrix (baris=asli, kolom=prediksi)", KELAS)
    cetak(confusion_matrix(y, pred, labels=KELAS))


if __name__ == "__main__":
    # --- data
    id_train = muat_indo(DATA + "indo/train_preprocess.tsv")
    id_valid = muat_indo(DATA + "indo/valid_preprocess.tsv")
    en_semua = muat_inggris(DATA + "english/sentiment_data.csv")
    en_train, en_sisa = train_test_split(en_semua, test_size=0.2, random_state=42, stratify=en_semua["label"])
    en_valid, en_test = train_test_split(en_sisa, test_size=0.5, random_state=42, stratify=en_sisa["label"])
    mx_train, mx_valid, mx_test = (muat_campuran(n) for n in ("training", "validation", "test"))

    cetak("Ukuran data -> Indonesia: latih", len(id_train), "uji", len(id_valid),
          "| Inggris (setelah dibersihkan): latih", len(en_train), "valid", len(en_valid), "uji", len(en_test),
          "| Campuran: latih", len(mx_train), "valid", len(mx_valid), "uji", len(mx_test), "\n")

    # --- latih dua model
    model_id = latih(pd.concat([id_train, mx_train], ignore_index=True), [id_valid, mx_valid], "Model Indonesia (SmSA+campuran)")
    model_en = latih(en_train, [en_valid], "Model Inggris", prep=bersihkan_en)
    joblib.dump(model_id, "model_id.pkl")
    joblib.dump(model_en, "model_en.pkl")

    # --- evaluasi: tiap kelompok teks dibandingkan antara model tunggal dan gabungan
    grup = {
        "Indonesia (SmSA validasi)": id_valid,
        "Campuran ID-EN (test)": mx_test,
        "Inggris (test, sampel 3000)": en_test.sample(3000, random_state=0),
    }
    cetak("\n=== Perbandingan akurasi per kelompok teks ===")
    cetak(f"{'kelompok':<30}{'model ID saja':>15}{'model EN saja':>15}{'GABUNGAN':>12}")
    hasil = {}
    for nama, df in grup.items():
        pe, jenis = info_bahasa(df["teks"])
        pg = proba_gabungan(model_id, model_en, df["teks"], pe)
        pred = {
            "id": np.array(KELAS)[proba_kelas(model_id, df["teks"]).argmax(1)],
            "en": np.array(KELAS)[proba_kelas(model_en, df["teks"]).argmax(1)],
            "gabungan": np.array(KELAS)[pg.argmax(1)],
        }
        hasil[nama] = (df, pe, jenis, pred)
        a = {k: accuracy_score(df["label"], v) for k, v in pred.items()}
        cetak(f"{nama:<30}{a['id']:>15.3f}{a['en']:>15.3f}{a['gabungan']:>12.3f}")

    # --- laporan rinci model gabungan
    for nama, (df, pe, jenis, pred) in hasil.items():
        laporan(f"Model gabungan - {nama}", df["label"], pred["gabungan"])

    df, pe, jenis, pred = hasil["Campuran ID-EN (test)"]
    cetak("\n=== Data campuran (test) dipecah menurut bahasa yang terdeteksi ===")
    for j in ("Indonesia", "campuran", "Inggris"):
        m = jenis == j
        if m.sum():
            cetak(f"{j:<10} n={int(m.sum()):<5} akurasi gabungan={accuracy_score(df['label'][m], pred['gabungan'][m]):.3f}")

    with open("evaluasi.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(LOG))
    cetak("\nModel disimpan: model_id.pkl, model_en.pkl | ringkasan evaluasi: evaluasi.txt")
