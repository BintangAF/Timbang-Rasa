const $ = (id) => document.getElementById(id);
const teks = $("teks"), hasil = $("hasil"), tombol = $("analisis");
const MAKS = Number(document.body.dataset.maks);

teks.addEventListener("input", () => { $("hitung").textContent = `${teks.value.length} / ${MAKS} karakter`; });
$("hapus").addEventListener("click", () => {
  teks.value = ""; teks.dispatchEvent(new Event("input"));
  tampilKosong(); teks.focus();
});
document.querySelectorAll("[data-t]").forEach((b) => b.addEventListener("click", () => {
  teks.value = b.dataset.t; teks.dispatchEvent(new Event("input")); kirim();
}));
tombol.addEventListener("click", kirim);
teks.addEventListener("keydown", (e) => { if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) kirim(); });

async function kirim(){
  tombol.disabled = true; tombol.textContent = "Menganalisis…";
  tampilMemuat();
  try{
    const r = await fetch("/api/analisis", {method:"POST", headers:{"Content-Type":"application/json"},
      body: JSON.stringify({teks: teks.value})});
    const d = await r.json();
    if(!r.ok){ tampilGalat(d.error || "Terjadi kesalahan."); return; }
    tampil(d);
  }catch(e){
    tampilGalat("Server tidak dapat dihubungi. Pastikan aplikasi sedang berjalan, lalu coba lagi.");
  }finally{ tombol.disabled = false; tombol.textContent = "Analisis sentimen"; }
}

tampilKosong();
if (window.Anim) Anim.masuk();
