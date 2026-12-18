# Template Naskah — Cerita Hewan Purbakala untuk Anak

Bahasa Indonesia sederhana, kalimat pendek, satu ide per adegan.
Setiap naskah punya 4 unsur wajib:

1. **Hook 2 detik** — pertanyaan atau sapaan yang bikin anak penasaran.
2. **Fakta** — fakta hewan purbakala yang akurat tapi disederhanakan.
3. **Ajakan anteng** — ajak anak duduk tenang, bernapas, mengamati
   ("duduk yang nyaman ya… kita lihat sama-sama").
4. **CTA aman anak** — ajakan menonton lagi / belajar hewan lain.
   TIDAK boleh meminta anak klik, subscribe, komentar, atau membagikan
   (konten made-for-kids: fitur interaktif dimatikan YouTube, dan meminta
   anak melakukan tindakan di platform tidak pantas). CTA diarahkan ke
   rasa penasaran: "besok kita kenalan dengan hewan apa lagi ya?"

Aturan isi (selalu):

- Tanpa kekerasan grafis/menakutkan: hewan pemangsa diceritakan dari sisi
  ukuran, gigi, atau kebiasaannya — bukan adegan memangsa, darah, atau
  hewan lain ketakutan/mati.
- Fakta akurat dan sederhana: cek nama, makanan (herbivora/karnivora),
  ukuran perbandingan yang masuk akal ("sepanjang bus"), zaman hidup.
  Kalau tidak yakin, sederhanakan atau jangan klaim.
- Nada hangat dan tenang; tidak ada suara kaget, teriakan, atau musik
  menghentak. Target anak menonton dengan anteng sambil belajar.
- Caption per adegan pendek (maks ±6 kata), huruf besar terbaca;
  narasi boleh sedikit lebih panjang dari caption.

---

## Format 1 — Shorts Kuis (vertikal 1080×1920, ±30–45 detik)

Struktur: hook pertanyaan → pilihan jawaban → jeda berpikir → jawaban +
fakta → ajakan anteng/penutup.

| Adegan | Visual | Caption | Narasi |
|---|---|---|---|
| 1 (hook) | Hewan dari jauh / siluet ramah | "Hewan apa ini?" | "Halo teman-teman! Hewan purba apa ini ya?" |
| 2 | Dekat: ciri khas (tanduk/sirip/ekor) | "Petunjuk: tanduknya tiga" | "Petunjuknya: tanduknya ada tiga. Duduk yang nyaman, pikir dulu ya…" |
| 3 | Hewan utuh, tersenyum | "Triceratops!" | "Betul! Ini Triceratops! Namanya artinya wajah bertanduk tiga." |
| 4 | Hewan makan daun | "Suka makan daun" | "Triceratops suka makan daun dan tanaman. Perutnya besar sekali!" |
| 5 (penutup) | Hewan melambai / matahari terbenam | "Sampai jumpa!" | "Hebat, kamu sudah belajar hari ini. Besok kita kenalan dengan hewan apa lagi ya?" |

Catatan: jeda berpikir = adegan dengan `jeda_setelah` lebih panjang
(1,5–2 detik) atau adegan `durasi` tanpa narasi, musik tetap jalan.

## Format 2 — Cerita Tenang (horizontal 1920×1080, ±3–6 menit)

Struktur: sapaan + ajakan anteng → perkenalan tokoh → 3–5 kejadian
lembut (bangun, makan, berjalan, bertemu teman, istirahat) diselingi
fakta → penutup menenangkan. Cocok untuk ditonton sebelum tidur/santai.

| Bagian | Isi | Contoh narasi |
|---|---|---|
| Pembuka | Sapaan + ajakan anteng | "Halo teman-teman. Duduk yang nyaman ya, kita dengarkan cerita pelan-pelan." |
| Tokoh | Nama + hewan + satu fakta | "Ini Tino, Triceratops kecil. Tanduk Tino ada tiga, tapi masih pendek." |
| Kejadian 1 | Aktivitas pagi + fakta makanan | "Pagi ini Tino makan daun yang hijau dan segar. Triceratops hanya makan tanaman." |
| Kejadian 2 | Berjalan/bermain + fakta ukuran/lingkungan | "Tino berjalan pelan di dekat sungai. Badannya sebesar mobil kecil, lho." |
| Kejadian 3 | Bertemu teman (hewan purba lain) + fakta | "Tino bertemu Stego, Stegosaurus dengan lempeng di punggungnya." |
| Penenang | Bernapas / melihat langit | "Tarik napas pelan… hembuskan. Langitnya cantik ya." |
| Penutup | Ringkasan fakta + CTA aman | "Hari ini kita belajar: Triceratops bertanduk tiga dan makan daun. Besok cerita apa lagi ya? Sampai jumpa!" |

Catatan: tempo narasi lebih lambat (`kecepatan_narasi: 88–92`),
`jeda_setelah` 0,6–1 detik, gerak kamera pelan (`zoom_masuk`/`pan_*`).

## Format 3 — Shorts Berhitung (vertikal 1080×1920, ±30–50 detik)

Struktur: hook → hitung 1–5 (satu adegan per angka, pakai `teks_besar`)
→ jumlah total + fakta → penutup.

| Adegan | Visual | Caption | teks_besar | Narasi |
|---|---|---|---|---|
| 1 (hook) | Sekelompok hewan kecil | "Ayo berhitung!" | — | "Ayo berhitung sama-sama! Ada berapa bayi Triceratops ya?" |
| 2 | 1 hewan disorot | "Satu" | `1` | "Satu…" |
| 3 | 2 hewan disorot | "Dua" | `2` | "Dua…" |
| 4 | 3 hewan | "Tiga" | `3` | "Tiga…" |
| 5 | 4 hewan | "Empat" | `4` | "Empat…" |
| 6 | 5 hewan semua terlihat | "Lima!" | `5` | "Lima! Ada lima bayi Triceratops. Mereka suka berkumpul dekat ibunya." |
| 7 (penutup) | Semua hewan + induk | "Kamu hebat!" | — | "Kamu hebat sudah berhitung sampai lima. Duduk anteng, kita jumpa lagi besok ya!" |

Catatan: angka di caption/narasi ditulis sebagai kata ("satu", "dua")
supaya TTS membacanya benar; angka besar di layar lewat `teks_besar`.
Variasikan yang dihitung: tanduk, telur, lempeng punggung, kaki, daun.
