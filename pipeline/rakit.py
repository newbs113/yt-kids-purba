#!/usr/bin/env python3
"""Rakit video cerita hewan purbakala untuk anak dari daftar adegan.

Masukan: file config JSON berisi daftar adegan (gambar + caption + narasi
atau durasi). Keluaran: mp4 H.264/AAC vertikal 1080x1920 (Shorts) atau
horizontal 1920x1080, dengan gerak Ken Burns, caption bakar teks besar
ramah anak, narasi TTS, dan musik latar lembut buatan sendiri (musik.py).

Hanya butuh Python 3 stdlib + ffmpeg/ffprobe. Narasi bisa berupa:
  - "narasi": path file audio yang sudah jadi, atau
  - "teks_narasi": teks yang disintesis otomatis via /opt/hatch/bin/tts
    (--language id), di-cache supaya render ulang tidak mensintesis lagi.

Contoh pakai:
    python3 pipeline/rakit.py produksi/triseratops/config.json
    python3 pipeline/rakit.py config.json --output hasil.mp4 --format vertikal
    python3 pipeline/rakit.py --contoh > config.json   # cetak contoh config

Format config lengkap: lihat pipeline/contoh-config.json dan README.md.
Path di dalam config relatif terhadap folder file config itu.
"""

import argparse
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import textwrap

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import musik as modul_musik  # noqa: E402

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
TTS_BIN = "/opt/hatch/bin/tts"
FORMAT_UKURAN = {
    "vertikal": (1080, 1920),    # YouTube Shorts 9:16
    "horizontal": (1920, 1080),  # video biasa 16:9
}
GERAK_VALID = {"zoom_masuk", "zoom_keluar", "pan_kanan", "pan_kiri",
               "pan_atas", "pan_bawah", "diam"}

CONTOH_CONFIG = {
    "judul": "Triceratops yang Ramah",
    "format": "vertikal",
    "output": "hasil/triceratops-ramah.mp4",
    "fps": 30,
    "musik": {"aktif": True, "volume": 0.12},
    "normalisasi": True,
    "adegan": [
        {
            "gambar": "assets/adegan-01.png",
            "caption": "Halo! Ini Triceratops!",
            "teks_narasi": "Halo teman-teman! Kenalan yuk, ini Triceratops!",
            "gerak": "zoom_masuk",
        },
        {
            "gambar": "assets/adegan-02.png",
            "caption": "Tanduknya ada tiga",
            "narasi": "assets/narasi-02.mp3",
            "gerak": "pan_kanan",
            "jeda_setelah": 0.5,
        },
        {
            "gambar": "assets/adegan-03.png",
            "caption": "Sampai jumpa!",
            "durasi": 3.0,
            "gerak": "diam",
        },
    ],
}


def jalankan(cmd, stdin_teks=None):
    hasil = subprocess.run(cmd, capture_output=True, text=True, input=stdin_teks)
    if hasil.returncode != 0:
        raise RuntimeError(
            "Perintah gagal:\n" + " ".join(cmd) + "\n" + hasil.stderr[-3000:]
        )
    return hasil


def durasi_media(path):
    hasil = jalankan([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "json", path,
    ])
    return float(json.loads(hasil.stdout)["format"]["duration"])


def sintesis_narasi(teks, folder_cache, bahasa="id", kecepatan=95):
    """Sintesis teks jadi mp3 via TTS utama; hasil di-cache per isi teks."""
    kunci = hashlib.sha256(f"{bahasa}|{kecepatan}|{teks}".encode()).hexdigest()[:16]
    path = os.path.join(folder_cache, f"narasi-{kunci}.mp3")
    if os.path.exists(path) and os.path.getsize(path) > 0:
        return path
    os.makedirs(folder_cache, exist_ok=True)
    jalankan(
        [TTS_BIN, "speak", "--language", bahasa, "--speed", str(kecepatan),
         "--output", path, "--text-stdin"],
        stdin_teks=teks,
    )
    if not os.path.exists(path):
        raise RuntimeError(f"TTS tidak menghasilkan file untuk teks: {teks!r}")
    return path


def bungkus_caption(teks, lebar, ukuran_font):
    """Bungkus caption jadi baris-baris pendek yang muat di layar."""
    maks_karakter = max(int((lebar * 0.84) / (ukuran_font * 0.60)), 8)
    baris = []
    for paragraf in teks.split("\n"):
        baris += textwrap.wrap(paragraf, width=maks_karakter) or [""]
    return "\n".join(baris[:3])  # caption anak: maksimal 3 baris


def filter_gerak(gerak, lebar, tinggi, fps, durasi):
    """Filter video Ken Burns: skala-tutup 2x lalu zoompan (anti-jitter)."""
    total_frame = max(int(round(durasi * fps)), 2)
    if gerak == "diam":
        return (f"scale={lebar}:{tinggi}:force_original_aspect_ratio=increase,"
                f"crop={lebar}:{tinggi},fps={fps},setsar=1")
    skala = (f"scale={lebar * 2}:{tinggi * 2}:force_original_aspect_ratio=increase,"
             f"crop={lebar * 2}:{tinggi * 2}")
    n = total_frame - 1
    tengah_x = "iw/2-(iw/zoom/2)"
    tengah_y = "ih/2-(ih/zoom/2)"
    if gerak == "zoom_masuk":
        z, x, y = f"min(1+0.12*on/{n},1.12)", tengah_x, tengah_y
    elif gerak == "zoom_keluar":
        z, x, y = f"max(1.12-0.12*on/{n},1.0)", tengah_x, tengah_y
    elif gerak == "pan_kanan":
        z, x, y = "1.15", f"(iw-iw/zoom)*on/{n}", tengah_y
    elif gerak == "pan_kiri":
        z, x, y = "1.15", f"(iw-iw/zoom)*(1-on/{n})", tengah_y
    elif gerak == "pan_bawah":
        z, x, y = "1.15", tengah_x, f"(ih-ih/zoom)*on/{n}"
    elif gerak == "pan_atas":
        z, x, y = "1.15", tengah_x, f"(ih-ih/zoom)*(1-on/{n})"
    else:
        raise ValueError(f"gerak tidak dikenal: {gerak!r} "
                         f"(pilihan: {', '.join(sorted(GERAK_VALID))})")
    return (f"{skala},zoompan=z='{z}':x='{x}':y='{y}':d=1:"
            f"s={lebar}x{tinggi}:fps={fps},setsar=1")


def filter_teks(adegan, lebar, tinggi, format_video, folder_tmp, indeks):
    """drawtext untuk caption bawah dan/atau teks_besar di tengah."""
    bagian = []
    caption = (adegan.get("caption") or "").strip()
    if caption:
        ukuran = 58 if format_video == "vertikal" else 52
        margin_bawah = 230 if format_video == "vertikal" else 64
        path_teks = os.path.join(folder_tmp, f"caption-{indeks}.txt")
        with open(path_teks, "w", encoding="utf-8") as f:
            f.write(bungkus_caption(caption, lebar, ukuran))
        bagian.append(
            f"drawtext=fontfile={FONT}:textfile={path_teks}:expansion=none:"
            f"fontsize={ukuran}:fontcolor=white:borderw=2:bordercolor=black@0.35:"
            f"box=1:boxcolor=black@0.45:boxborderw=26:line_spacing=10:"
            f"x=(w-text_w)/2:y=h-text_h-{margin_bawah}"
        )
    teks_besar = str(adegan.get("teks_besar") or "").strip()
    if teks_besar:
        ukuran = 300 if format_video == "vertikal" else 260
        path_teks = os.path.join(folder_tmp, f"besar-{indeks}.txt")
        with open(path_teks, "w", encoding="utf-8") as f:
            f.write(teks_besar)
        bagian.append(
            f"drawtext=fontfile={FONT}:textfile={path_teks}:expansion=none:"
            f"fontsize={ukuran}:fontcolor=white:borderw=6:bordercolor=black@0.45:"
            f"box=1:boxcolor=black@0.35:boxborderw=36:"
            f"x=(w-text_w)/2:y=(h-text_h)/2"
        )
    return bagian


def siapkan_adegan(adegan, indeks, folder_config, folder_cache):
    """Validasi satu adegan; kembalikan dict siap render."""
    gambar = adegan.get("gambar")
    if not gambar:
        raise ValueError(f"Adegan {indeks + 1}: field 'gambar' wajib ada.")
    path_gambar = os.path.join(folder_config, gambar)
    if not os.path.exists(path_gambar):
        raise FileNotFoundError(f"Adegan {indeks + 1}: gambar tidak ditemukan: {path_gambar}")

    gerak = adegan.get("gerak", "zoom_masuk")
    if gerak not in GERAK_VALID:
        raise ValueError(f"Adegan {indeks + 1}: gerak {gerak!r} tidak dikenal "
                         f"(pilihan: {', '.join(sorted(GERAK_VALID))}).")

    path_narasi = None
    if adegan.get("narasi"):
        path_narasi = os.path.join(folder_config, adegan["narasi"])
        if not os.path.exists(path_narasi):
            raise FileNotFoundError(
                f"Adegan {indeks + 1}: file narasi tidak ditemukan: {path_narasi}")
    elif adegan.get("teks_narasi"):
        path_narasi = sintesis_narasi(
            adegan["teks_narasi"], folder_cache,
            bahasa=adegan.get("bahasa", "id"),
            kecepatan=int(adegan.get("kecepatan_narasi", 95)),
        )

    jeda = float(adegan.get("jeda_setelah", 0.45))
    durasi = float(adegan.get("durasi", 0) or 0)
    if path_narasi:
        perlu = durasi_media(path_narasi) + jeda
        if durasi and durasi < perlu:
            print(f"  Adegan {indeks + 1}: durasi {durasi:g}s lebih pendek dari "
                  f"narasi+jeda {perlu:.2f}s, memakai {perlu:.2f}s.")
        durasi = max(durasi, perlu)
    elif not durasi:
        durasi = 3.0

    return {"gambar": path_gambar, "narasi": path_narasi, "durasi": durasi,
            "gerak": gerak, "mentah": adegan}


def render_segmen(adegan, indeks, lebar, tinggi, format_video, fps, folder_tmp):
    path_keluar = os.path.join(folder_tmp, f"segmen-{indeks:03d}.mp4")
    durasi = adegan["durasi"]
    filter_video = [filter_gerak(adegan["gerak"], lebar, tinggi, fps, durasi)]
    filter_video += filter_teks(adegan["mentah"], lebar, tinggi,
                                format_video, folder_tmp, indeks)
    filter_video.append("format=yuv420p")

    masukan = ["-loop", "1", "-framerate", str(fps), "-i", adegan["gambar"]]
    if adegan["narasi"]:
        masukan += ["-i", adegan["narasi"]]
        filter_audio = (f"[1:a]aresample=44100,aformat=channel_layouts=stereo,"
                        f"apad,atrim=0:{durasi},asetpts=PTS-STARTPTS[aout]")
    else:
        masukan += ["-f", "lavfi", "-i",
                    "anullsrc=channel_layout=stereo:sample_rate=44100"]
        filter_audio = f"[1:a]atrim=0:{durasi},asetpts=PTS-STARTPTS[aout]"

    filtergraph = f"[0:v]{','.join(filter_video)}[vout];{filter_audio}"
    jalankan([
        "ffmpeg", "-y", "-v", "error", *masukan,
        "-filter_complex", filtergraph,
        "-map", "[vout]", "-map", "[aout]",
        "-t", f"{durasi:.3f}", "-r", str(fps),
        "-c:v", "libx264", "-preset", "fast", "-crf", "17",
        "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-ac", "2",
        path_keluar,
    ])
    return path_keluar


def rakit(config, folder_config, path_output=None, format_override=None):
    format_video = format_override or config.get("format", "vertikal")
    if format_video not in FORMAT_UKURAN:
        raise ValueError(f"format {format_video!r} tidak dikenal "
                         f"(pilihan: {', '.join(FORMAT_UKURAN)}).")
    lebar, tinggi = FORMAT_UKURAN[format_video]
    fps = int(config.get("fps", 30))
    daftar_adegan = config.get("adegan") or []
    if not daftar_adegan:
        raise ValueError("Config tidak punya 'adegan'.")

    if not path_output:
        path_output = config.get("output") or "hasil.mp4"
    if not os.path.isabs(path_output):
        path_output = os.path.join(folder_config, path_output)
    os.makedirs(os.path.dirname(path_output) or ".", exist_ok=True)

    folder_cache = os.path.join(folder_config, ".cache-narasi")
    print(f"Menyiapkan {len(daftar_adegan)} adegan "
          f"({format_video} {lebar}x{tinggi} @ {fps}fps)...")
    adegan_siap = [
        siapkan_adegan(a, i, folder_config, folder_cache)
        for i, a in enumerate(daftar_adegan)
    ]
    total_durasi = sum(a["durasi"] for a in adegan_siap)
    print(f"Total durasi: {total_durasi:.1f} detik")

    with tempfile.TemporaryDirectory(prefix="rakit-purba-") as tmp:
        segmen = []
        for i, adegan in enumerate(adegan_siap):
            print(f"  Merender adegan {i + 1}/{len(adegan_siap)} "
                  f"({adegan['durasi']:.1f}s, {adegan['gerak']})...")
            segmen.append(render_segmen(adegan, i, lebar, tinggi,
                                        format_video, fps, tmp))

        daftar = os.path.join(tmp, "daftar.txt")
        with open(daftar, "w", encoding="utf-8") as f:
            for p in segmen:
                f.write(f"file '{p}'\n")
        gabungan = os.path.join(tmp, "gabungan.mp4")
        jalankan(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
                  "-i", daftar, "-c", "copy", gabungan])

        cfg_musik = config.get("musik") or {}
        pakai_musik = cfg_musik.get("aktif", True)
        normalisasi = config.get("normalisasi", True)
        if not pakai_musik and not normalisasi:
            jalankan(["ffmpeg", "-y", "-v", "error", "-i", gabungan,
                      "-c", "copy", "-movflags", "+faststart", path_output])
        else:
            masukan = ["-i", gabungan]
            rantai_audio = "[0:a]aresample=44100"
            if pakai_musik:
                volume_musik = float(cfg_musik.get("volume", 0.12))
                path_musik = os.path.join(tmp, "musik.wav")
                print("  Membuat musik latar...")
                modul_musik.buat_musik(total_durasi, path_musik)
                masukan += ["-i", path_musik]
                rantai_audio += (
                    f"[narasi];[1:a]aresample=44100,volume={volume_musik}[musik];"
                    f"[narasi][musik]amix=inputs=2:duration=first:normalize=0"
                )
            if normalisasi:
                rantai_audio += ",loudnorm=I=-16:TP=-1.5:LRA=11,aresample=44100"
            rantai_audio += "[aout]"
            jalankan([
                "ffmpeg", "-y", "-v", "error", *masukan,
                "-filter_complex", rantai_audio,
                "-map", "0:v", "-map", "[aout]",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
                "-ar", "44100", "-ac", "2", "-movflags", "+faststart",
                path_output,
            ])

    print(f"Selesai: {path_output} ({total_durasi:.1f} detik, "
          f"{lebar}x{tinggi})")
    return path_output


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Rakit video cerita hewan purbakala untuk anak "
                    "dari config JSON (lihat --contoh).")
    parser.add_argument("config", nargs="?", help="path file config JSON")
    parser.add_argument("--output", help="path mp4 keluar (menimpa config)")
    parser.add_argument("--format", choices=sorted(FORMAT_UKURAN),
                        help="menimpa format di config")
    parser.add_argument("--contoh", action="store_true",
                        help="cetak contoh config JSON lalu keluar")
    args = parser.parse_args(argv)

    if args.contoh:
        print(json.dumps(CONTOH_CONFIG, indent=2, ensure_ascii=False))
        return 0
    if not args.config:
        parser.error("butuh path config JSON (atau pakai --contoh)")

    path_config = os.path.abspath(args.config)
    with open(path_config, encoding="utf-8") as f:
        config = json.load(f)
    try:
        rakit(config, os.path.dirname(path_config),
              path_output=args.output, format_override=args.format)
    except (ValueError, FileNotFoundError, RuntimeError) as e:
        print(f"Galat: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
