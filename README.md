# YT Kids Purba — Pipeline Video Cerita Hewan Purbakala untuk Anak

Proyek Joe + Omega: channel YouTube Shorts dan video biasa berisi cerita
animasi hewan purbakala berbahasa Indonesia untuk anak. Hook-nya mengajak
anak belajar tentang kehidupan hewan purba sambil menonton dengan anteng.

Pipeline ini merakit video dari gambar adegan + caption + narasi TTS +
musik latar buatan sendiri, memakai ffmpeg. Tidak ada aset berhak cipta:
musik disintesis dari nada sine, visual dibuat sendiri, narasi TTS.

## Struktur folder

```
yt-kids-purba/
├── pipeline/
│   ├── rakit.py            # perakit video (CLI utama)
│   ├── musik.py            # generator musik latar sine via ffmpeg
│   └── contoh-config.json  # contoh config adegan
├── templates/
│   └── naskah.md           # template 3 format: kuis, cerita tenang, berhitung
├── assets/                 # aset bersama (gambar, dsb.)
├── produksi/               # satu folder per video: config + assets + hasil
├── RISET.md                # riset tren (diisi agen riset)
├── requirements.txt        # paket venv (edge-tts, yt-dlp)
└── .venv/                  # virtualenv proyek
```

## Workflow produksi

1. **Ide** — pilih hewan + format (kuis / cerita tenang / berhitung).
   Cek `RISET.md` untuk tren dan kata kunci.
2. **Naskah** — salin struktur dari `templates/naskah.md`. Wajib ada hook
   2 detik, fakta akurat sederhana, ajakan anteng, CTA aman anak.
3. **Visual** — siapkan gambar per adegan (PNG/JPG). Vertikal untuk
   Shorts (idealnya 1080×1920 atau lebih besar), horizontal untuk video
   biasa (1920×1080). Gambar apa pun akan di-crop menutupi layar
   (cover), jadi sisakan ruang aman di tengah-bawah untuk caption.
4. **Narasi TTS** — dua pilihan:
   - Otomatis: isi `teks_narasi` per adegan di config; `rakit.py`
     mensintesisnya via `/opt/hatch/bin/tts --language id` dan
     meng-cache hasilnya di `.cache-narasi/` di samping config.
   - Manual: buat file audio sendiri lalu isi field `narasi`.
     Cadangan TTS: `edge-tts` di venv (suara Indonesia `id-ID-GadisNeural`
     / `id-ID-ArdiNeural`), mis.
     `.venv/bin/edge-tts --voice id-ID-GadisNeural --text "..." --write-media narasi.mp3`
   Angka dan singkatan tulis sebagaimana dibaca ("tiga", bukan "3").
5. **Rakit** — tulis config JSON lalu jalankan `rakit.py` (lihat bawah).
   Hasil: mp4 H.264/AAC, Ken Burns pan/zoom, caption bakar besar dengan
   kotak semi-transparan, musik latar pelan di bawah narasi, loudnorm
   -16 LUFS.
6. **Thumbnail** — untuk video horizontal, ambil frame terbaik atau buat
   gambar khusus 1280×720 dengan teks ≤3 kata besar. Ambil frame:
   `ffmpeg -ss 5 -i hasil.mp4 -frames:v 1 thumbnail.jpg`
   (Shorts umumnya memakai frame video; tetap pilih adegan pembuka yang
   paling menarik.)
7. **Judul & deskripsi** — judul jelas untuk orang tua + anak, mis.
   "Triceratops Bertanduk Tiga | Cerita Hewan Purba untuk Anak".
   Deskripsi: ringkasan fakta yang dipelajari + ajakan menonton bersama.
   Jangan menulis janji klik/subscribe yang ditujukan ke anak.
8. **Upload manual oleh Joe** — Omega menyiapkan file + judul/deskripsi;
   Joe yang mengunggah ke YouTube Studio dan menandai
   **"Ya, video ini dibuat untuk anak-anak"** (made for kids).

## Cara pakai rakit.py

```bash
cd ~/workspace/projects/yt-kids-purba

# Rakit dari config (path di config relatif terhadap folder config)
python3 pipeline/rakit.py produksi/triceratops/config.json

# Timpa output / format dari CLI
python3 pipeline/rakit.py produksi/triceratops/config.json \
    --output produksi/triceratops/hasil.mp4 --format horizontal

# Cetak contoh config untuk memulai video baru
mkdir -p produksi/video-baru/assets
python3 pipeline/rakit.py --contoh > produksi/video-baru/config.json

# Musik latar saja (mis. untuk cek bunyinya)
python3 pipeline/musik.py --durasi 30 --output /tmp/musik.wav
```

`rakit.py` hanya butuh Python 3 stdlib + ffmpeg/ffprobe (sudah terpasang);
venv hanya untuk alat bantu (`edge-tts` cadangan TTS, `yt-dlp` riset
metadata publik).

### Format config

Lihat `pipeline/contoh-config.json`. Ringkasnya:

```jsonc
{
  "judul": "Triceratops yang Ramah",   // label saja, tidak dibakar ke video
  "format": "vertikal",                // "vertikal" 1080x1920 | "horizontal" 1920x1080
  "output": "hasil/video.mp4",         // relatif terhadap folder config
  "fps": 30,
  "musik": { "aktif": true, "volume": 0.12 },  // volume di bawah narasi
  "normalisasi": true,                 // loudnorm -16 LUFS
  "adegan": [
    {
      "gambar": "assets/adegan-01.png",       // wajib
      "caption": "Halo! Ini Triceratops!",    // teks bakar bawah (opsional)
      "teks_besar": "1",                      // teks raksasa tengah (opsional, berhitung)
      "teks_narasi": "Halo teman-teman!",     // disintesis TTS otomatis, ATAU
      "narasi": "assets/narasi-01.mp3",       // file audio jadi, ATAU
      "durasi": 3.0,                          // tanpa narasi: durasi tetap
      "gerak": "zoom_masuk",  // zoom_masuk|zoom_keluar|pan_kanan|pan_kiri|pan_atas|pan_bawah|diam
      "jeda_setelah": 0.45,   // jeda napas setelah narasi (detik)
      "kecepatan_narasi": 95  // kecepatan TTS 1-200 (cerita tenang: 88-92)
    }
  ]
}
```

Aturan durasi adegan: bila ada narasi, durasi = panjang narasi +
`jeda_setelah` (atau `durasi` bila lebih panjang). Tanpa narasi memakai
`durasi` (bawaan 3 detik).

## Catatan made-for-kids & keamanan anak

- Tandai **made for kids** saat upload: komentar, notifikasi, dan iklan
  personalisasi dimatikan YouTube; jangan mengandalkan/menjanjikan
  fitur-fitur itu di dalam video.
- CTA tidak boleh menyuruh anak klik/subscribe/komentar/berbagi. CTA aman:
  mengajak penasaran dan menonton lagi ("besok hewan apa lagi ya?").
- Tanpa kekerasan grafis/menakutkan, tanpa suara kaget, tanpa ajakan
  meniru perilaku berbahaya. Hewan pemangsa dibahas dari ciri tubuh dan
  kebiasaannya, bukan adegan memangsa.
- Fakta harus akurat dan sederhana; perbandingan ukuran yang masuk akal.
- Semua aset buatan sendiri / bebas hak cipta (visual, musik sine,
  narasi TTS) — jangan memakai musik/gambar dari internet tanpa lisensi
  yang jelas.
- Upload selalu manual oleh Joe; pipeline ini tidak mengunggah apa pun.

---

## Snapshot source code (2026-12-18)

Repo privat ini berisi source code saja, di-push oleh Omega atas permintaan Joe. Token, keystore, database, `node_modules`/`.venv`, hasil render, dan media besar sengaja tidak disertakan. File biner kecil disimpan sebagai `.b64` (base64) karena konektor GitHub hanya menerima teks; decode dengan `base64 -d file.b64 > file`.

