const fmt = (n) =>
  Number(n).toLocaleString("id-ID", { minimumFractionDigits: 1, maximumFractionDigits: 1 });

function esc(s){ const d = document.createElement("div"); d.textContent = s; return d.innerHTML; }

function hentikanGerak(){ if (window.Anim) Anim.stop(); }

function timbangHTML(pos, aria){
  return `
    <div class="timbang" role="img" aria-label="${esc(aria)}">
      <div class="timbang-label"><span>Negatif</span><span>Netral</span><span>Positif</span></div>
      <div class="timbang-garis"><span class="tengah"></span><i class="jarum" data-pos="${pos}" style="left:${pos}%"></i></div>
    </div>`;
}

function tampilKosong(){
  hentikanGerak();
  hasil.innerHTML = `
    <div class="kosong-wadah">
      ${timbangHTML(50, "Timbangan menunggu teks, jarum di tengah")}
      <p class="kosong">Hasil analisis akan muncul di sini setelah teks dikirim.</p>
    </div>`;
}

function tampilMemuat(){
  hentikanGerak();
  hasil.innerHTML = `
    <div class="kosong-wadah">
      ${timbangHTML(50, "Timbangan sedang bekerja")}
      <p class="memuat">Menimbang teks…</p>
    </div>`;
  if (window.Anim) Anim.memuat(hasil);
}

function tampilGalat(pesan){
  hentikanGerak();
  hasil.innerHTML = `<p class="galat" role="alert">${esc(pesan)}</p>`;
}

function tampil(d){
  hentikanGerak();
  const urut = ["Positif","Netral","Negatif"];
  const baris = urut.map(n => `
    <div class="baris"><span>${n}</span>
      <div class="trek"><div class="isi ${n}" data-w="${d.skor[n]}" style="width:${d.skor[n]}%"></div></div>
      <span class="nilai" data-v="${d.skor[n]}">${fmt(d.skor[n])}%</span></div>`).join("");
  const kata = d.kata.length
    ? `<div class="kata">Kata yang paling memengaruhi: ${d.kata.map(k=>`<b>${esc(k)}</b>`).join("")}</div>` : "";

  const selisih = d.skor.Positif - d.skor.Negatif;
  const pos = Math.max(0, Math.min(100, 50 + selisih / 2));
  const tanda = selisih > 0 ? "+" : "";
  const timbang = timbangHTML(pos.toFixed(2), `Jarum timbangan, selisih Positif dikurangi Negatif ${tanda}${fmt(selisih)} poin`);

  const b = d.bahasa, pEn = b.persen.Inggris, pId = b.persen.Indonesia;
  const judulJenis = {Indonesia:"Bahasa Indonesia", Inggris:"Bahasa Inggris", campuran:"Campuran Indonesia–Inggris", "tidak diketahui":"Bahasa tidak dapat ditentukan"}[b.jenis] || b.jenis;
  const tok = b.kata.map(w => `<span class="tok ${w.t === "en" || w.t === "id" ? w.t : ""}">${esc(w.k)}</span>`).join("");
  const blokBahasa = `
    <div class="bahasa">
      <div class="beam" aria-hidden="true"></div>
      <h2>Bahasa terdeteksi</h2>
      <p class="jenis">${judulJenis}</p>
      <div class="trek-bhs" role="img" aria-label="Inggris ${fmt(pEn)}%, Indonesia ${fmt(pId)}%">
        <div class="seg-id" data-w="${pId}" style="width:${pId}%"></div><div class="seg-en" data-w="${pEn}" style="width:${pEn}%"></div></div>
      <div class="legenda"><span><i class="seg-id"></i>Indonesia ${fmt(pId)}%</span><span><i class="seg-en"></i>Inggris ${fmt(pEn)}%</span></div>
      <p class="catatan">Suara model dalam keputusan: Indonesia ${fmt(d.bobot_model.Indonesia)}% · Inggris ${fmt(d.bobot_model.Inggris)}% (dihitung dari kata isi, tanpa kata sambung Inggris).</p>
      <div class="tok-wadah">${tok}</div>
      <p class="catatan">Garis penuh menandai kata Indonesia, garis putus dan miring menandai kata Inggris. Kata tanpa tanda tidak dikenali atau mirip di kedua bahasa, sehingga tidak dihitung.</p>
    </div>`;
  hasil.innerHTML = `
    <p class="vonis ${d.nama}">${d.nama}<small>Keyakinan model ${fmt(d.keyakinan)}%</small></p>
    ${timbang}
    <div class="skor">${baris}</div>${kata}${blokBahasa}`;
  if (window.Anim) Anim.hasil(hasil, fmt);
}
