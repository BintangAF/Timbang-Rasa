"""Pembersihan teks untuk bahasa Indonesia + Inggris. Dipakai saat training dan prediksi."""
import re

from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS


def bersihkan(teks: str) -> str:
    teks = str(teks).lower().replace("’", "'")                 # apostrof melengkung -> lurus
    teks = re.sub(r"https?://\S+|www\.\S+", " ", teks)         # hapus URL
    teks = re.sub(r":[a-z0-9_\-]+:", " ", teks)                # hapus kode emoji, mis. :loudly_crying_face:
    teks = re.sub(r"@\w+|#\w+", " ", teks)                     # hapus mention/hashtag
    teks = re.sub(r"(?<=[a-z])'(?=[a-z])", "", teks)           # don't -> dont (sama dengan data latih Inggris)
    teks = re.sub(r"(.)\1{2,}", r"\1\1", teks)                 # bagus bangeeet -> bagus bangeet
    teks = re.sub(r"[^a-z\s]", " ", teks)                      # sisakan huruf saja (emoji unicode ikut terhapus)
    return re.sub(r"\s+", " ", teks).strip()


def bersihkan_en(teks: str) -> str:
    """Untuk model Inggris: bersihkan_en = bersihkan + buang stopword Inggris.

    Dataset Inggris yang dipakai sudah dibuang kata sambungnya (the, is, was, ...),
    jadi teks baru harus diperlakukan sama agar cocok dengan data latih.
    """
    return " ".join(k for k in bersihkan(teks).split() if k not in ENGLISH_STOP_WORDS)
