"""Deteksi bahasa per kata (Indonesia / Inggris) memakai frekuensi kata dari wordfreq.

Kenapa per kata? Pada teks campuran (code-mixing), detektor tingkat kalimat hanya
memberi SATU bahasa. Dengan memberi label tiap kata, kita bisa menghitung porsi
masing-masing bahasa.
"""

import re

from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS
from wordfreq import zipf_frequency

AMBANG = (
    0.5  # selisih skor frekuensi minimum agar kata dianggap jelas milik satu bahasa
)
AMBANG_CAMPURAN = 25  # bahasa kedua >= 25% -> teks dianggap campuran


def tag_kata(kata: str) -> str:
    """Kembalikan 'en', 'id', 'ambigu' (mirip di kedua bahasa), atau 'lain' (tidak dikenal)."""
    en, idn = zipf_frequency(kata, "en"), zipf_frequency(kata, "id")
    if en == 0 and idn == 0:
        return "lain"
    if en - idn > AMBANG:
        return "en"
    if idn - en > AMBANG:
        return "id"
    return "ambigu"


def deteksi_bahasa(teks: str) -> dict:
    kata = re.findall(r"[a-z]+(?:'[a-z]+)?", str(teks).lower())
    tags = [(k, tag_kata(k)) for k in kata]
    n_en = sum(1 for _, t in tags if t == "en")
    n_id = sum(1 for _, t in tags if t == "id")
    total = n_en + n_id
    if total == 0:
        return {
            "jenis": "tidak diketahui",
            "persen": {"Inggris": 0.0, "Indonesia": 0.0},
            "porsi_en": 0.0,
            "porsi_en_isi": 0.0,
            "kata": tags,
        }
    p_en, p_id = 100 * n_en / total, 100 * n_id / total
    if min(p_en, p_id) >= AMBANG_CAMPURAN:
        jenis = "campuran"
    else:
        jenis = "Inggris" if p_en > p_id else "Indonesia"

    # Porsi untuk BOBOT MODEL: kata sambung Inggris (the, is, ...) tidak dihitung,
    # karena model Inggris memang tidak memakainya sebagai bukti.
    n_en_isi = sum(1 for k, t in tags if t == "en" and k not in ENGLISH_STOP_WORDS)
    isi = n_en_isi + n_id
    porsi_en_isi = n_en_isi / isi if isi else 0.0

    return {
        "jenis": jenis,
        "persen": {"Inggris": round(p_en, 1), "Indonesia": round(p_id, 1)},
        "porsi_en": p_en / 100,
        "porsi_en_isi": porsi_en_isi,
        "kata": tags,
    }
