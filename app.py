"""Backend Flask: memuat dua model (Indonesia & Inggris) dan menyediakan API analisis sentimen."""

from flask import Flask, jsonify, render_template, request

from multibahasa import Penganalisis

app = Flask(__name__)
penganalisis = Penganalisis()

MAKS_KARAKTER = 2000


@app.get("/")
def beranda():
    return render_template("index.html", maks=MAKS_KARAKTER)


@app.post("/api/analisis")
def analisis():
    data = request.get_json(silent=True) or {}
    teks = (data.get("teks") or "").strip()
    if not teks:
        return jsonify(
            error="Teks masih kosong. Tempel ulasan atau komentar terlebih dahulu."
        ), 400
    if len(teks) > MAKS_KARAKTER:
        return jsonify(
            error=f"Teks terlalu panjang (maksimal {MAKS_KARAKTER} karakter)."
        ), 400

    try:
        hasil = penganalisis.analisis(teks)
    except ValueError as e:      # teks tanpa huruf / kata tidak dikenali model
        return jsonify(error=str(e)), 400
    return jsonify(hasil)


if __name__ == "__main__":
    app.run(debug=True)
