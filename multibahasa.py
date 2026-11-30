"""Menggabungkan dua model sentimen (Indonesia & Inggris) menurut porsi bahasa teks.

Ide: teks 70% Inggris -> suara model Inggris bobotnya 0,7 dan model Indonesia 0,3.
Porsi bahasa dihitung per kata oleh bahasa.py (kata sambung Inggris tidak dihitung
untuk bobot, karena model Inggris tidak memakainya).
"""
import joblib
import numpy as np

import preprocess  # noqa: F401  (diperlukan agar model .pkl bisa dimuat)
from bahasa import deteksi_bahasa
from preprocess import bersihkan

KELAS = ["negative", "neutral", "positive"]
NAMA = {"positive": "Positif", "neutral": "Netral", "negative": "Negatif"}


def proba_kelas(model, teks):
    """Probabilitas dengan urutan kolom tetap (KELAS), apa pun urutan di dalam model."""
    p = model.predict_proba(list(teks))
    urut = [list(model.classes_).index(k) for k in KELAS]
    return p[:, urut]


def proba_gabungan(model_id, model_en, teks, porsi_en):
    pe = np.asarray(porsi_en, dtype=float)[:, None]
    return (1 - pe) * proba_kelas(model_id, teks) + pe * proba_kelas(model_en, teks)


class Penganalisis:
    def __init__(self, path_id="model_id.pkl", path_en="model_en.pkl"):
        try:
            self.model_id = joblib.load(path_id)
            self.model_en = joblib.load(path_en)
        except FileNotFoundError as e:
            raise RuntimeError(
                "File model tidak ditemukan. Jalankan dulu: python train.py"
            ) from e
        # nama fitur disimpan sekali saja (mahal bila dihitung di tiap permintaan)
        self._fitur = {
            id(m): np.array(m.named_steps["tfidf"].get_feature_names_out())
            for m in (self.model_id, self.model_en)
        }

    def _skor_kata(self, model, teks, label):
        """Skor tiap kata dalam teks untuk mendukung label (Naive Bayes: selisih log-probabilitas)."""
        tfidf, clf = model.named_steps["tfidf"], model.named_steps["clf"]
        vektor = tfidf.transform([teks])
        idx = vektor.nonzero()[1]
        if len(idx) == 0:
            return {}
        logp = clf.feature_log_prob_
        k = list(clf.classes_).index(label)
        selisih = logp[k] - np.delete(logp, k, axis=0).mean(axis=0)
        bobot = selisih[idx] * vektor[0, idx].toarray().ravel()
        nama = self._fitur[id(model)]
        return {nama[i]: float(b) for i, b in zip(idx, bobot) if b > 0}

    def analisis(self, teks, n_kata=5):
        if not bersihkan(teks):
            raise ValueError("Teks tidak mengandung huruf yang bisa dianalisis.")
        dikenal = [
            m.named_steps["tfidf"].transform([teks]).nnz
            for m in (self.model_id, self.model_en)
        ]
        if sum(dikenal) == 0:
            raise ValueError("Kata-kata pada teks ini tidak dikenali oleh model.")

        bhs = deteksi_bahasa(teks)
        if bhs["jenis"] == "Inggris" and bhs["porsi_en_isi"] == 0:
            raise ValueError("Teks hanya berisi kata sambung, tidak ada kata yang bermakna.")
        pe = bhs["porsi_en_isi"]
        p = proba_gabungan(self.model_id, self.model_en, [teks], [pe])[0]
        label = KELAS[int(np.argmax(p))]

        gabung = {}
        for model, w in ((self.model_id, 1 - pe), (self.model_en, pe)):
            if w == 0:
                continue
            for kata, s in self._skor_kata(model, teks, label).items():
                gabung[kata] = gabung.get(kata, 0.0) + w * s
        kata = [k for k, _ in sorted(gabung.items(), key=lambda x: -x[1])[:n_kata]]

        return {
            "label": label,
            "nama": NAMA[label],
            "keyakinan": round(float(p.max()) * 100, 1),
            "skor": {NAMA[k]: round(float(v) * 100, 1) for k, v in zip(KELAS, p)},
            "kata": kata,
            "bobot_model": {"Indonesia": round((1 - pe) * 100, 1), "Inggris": round(pe * 100, 1)},
            "bahasa": {
                "jenis": bhs["jenis"],
                "persen": bhs["persen"],
                "kata": [{"k": k, "t": t} for k, t in bhs["kata"][:80]],
            },
        }
