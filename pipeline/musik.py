#!/usr/bin/env python3
"""Generate musik latar lembut sendiri memakai ffmpeg (sine murni).

Tanpa sampel, tanpa file eksternal, tanpa hak cipta pihak lain: semua nada
disintesis dari sumber `sine` ffmpeg. Progresi akor mayor yang tenang
(C - Am - F - G), pad lembut + arpeggio pelan + bass halus, cocok di bawah
narasi cerita anak.

Dipakai rakit.py sebagai modul, atau berdiri sendiri:

    python3 musik.py --durasi 60 --output musik.wav
    python3 musik.py --durasi 30 --output musik.wav --volume 0.6
"""

import argparse
import math
import os
import subprocess
import sys
import tempfile

SAMPLE_RATE = 44100

# Frekuensi nada (Hz). Progresi: C - Am - F - G, masing-masing 1 segmen.
# Tiap akor: (nada pad, nada bass, nada arpeggio)
PROGRESI = [
    ([261.63, 329.63, 392.00], 130.81, [523.25, 659.25, 783.99, 659.25]),  # C
    ([220.00, 261.63, 329.63], 110.00, [440.00, 523.25, 659.25, 523.25]),  # Am
    ([174.61, 220.00, 261.63], 87.31, [349.23, 440.00, 523.25, 440.00]),   # F
    ([196.00, 246.94, 293.66], 98.00, [392.00, 493.88, 587.33, 493.88]),   # G
]


def _jalankan(cmd):
    hasil = subprocess.run(cmd, capture_output=True, text=True)
    if hasil.returncode != 0:
        raise RuntimeError(
            "ffmpeg gagal:\n" + " ".join(cmd) + "\n" + hasil.stderr[-2000:]
        )
    return hasil


def _render_segmen_akor(akor, durasi_segmen, path_keluar):
    """Render satu segmen akor (pad + bass + arpeggio) ke file wav."""
    pad, bass, arpeggio = akor
    masukan = []      # argumen -f lavfi -i ...
    filter_bagian = []  # potongan filtergraph per nada
    label = []

    def tambah_nada(freq, durasi_nada, tunda_ms, volume, fade_in, fade_out_mulai, fade_out_dur):
        idx = len(label)
        masukan.extend([
            "-f", "lavfi",
            "-i", f"sine=frequency={freq}:sample_rate={SAMPLE_RATE}:duration={durasi_nada}",
        ])
        rantai = f"[{idx}:a]volume={volume}"
        if fade_in > 0:
            rantai += f",afade=t=in:st=0:d={fade_in}"
        if fade_out_dur > 0:
            rantai += f",afade=t=out:st={fade_out_mulai}:d={fade_out_dur}"
        if tunda_ms > 0:
            rantai += f",adelay={tunda_ms}"
        rantai += f",apad,atrim=0:{durasi_segmen}[n{idx}]"
        filter_bagian.append(rantai)
        label.append(f"[n{idx}]")

    # Pad: nada akor panjang, masuk/keluar perlahan supaya antar-akor menyatu.
    for freq in pad:
        tambah_nada(freq, durasi_segmen, 0, 0.055, 0.9,
                    max(durasi_segmen - 0.9, 0), 0.9)
    # Bass halus di akar akor.
    tambah_nada(bass, durasi_segmen, 0, 0.07, 0.4,
                max(durasi_segmen - 0.6, 0), 0.6)
    # Arpeggio pelan: satu nada per ketukan, meluruh seperti kotak musik.
    langkah = durasi_segmen / len(arpeggio)
    for i, freq in enumerate(arpeggio):
        dur_nada = min(langkah * 1.6, durasi_segmen - i * langkah)
        tambah_nada(freq, dur_nada, int(i * langkah * 1000), 0.10, 0.01,
                    0.08, max(dur_nada - 0.08, 0.05))

    filtergraph = ";".join(filter_bagian)
    filtergraph += (
        f";{''.join(label)}amix=inputs={len(label)}:normalize=0,"
        f"lowpass=f=6500,pan=stereo|c0=c0|c1=c0[aout]"
    )
    _jalankan([
        "ffmpeg", "-y", "-v", "error", *masukan,
        "-filter_complex", filtergraph,
        "-map", "[aout]", "-t", str(durasi_segmen),
        "-c:a", "pcm_s16le", path_keluar,
    ])


def buat_musik(durasi, path_keluar, volume=1.0, durasi_segmen=4.0):
    """Buat file musik latar sepanjang `durasi` detik di `path_keluar`.

    volume: pengali akhir (1.0 = level bawaan yang sudah pelan; rakit.py
    menurunkannya lagi saat dicampur di bawah narasi).
    Mengembalikan path_keluar.
    """
    if durasi <= 0:
        raise ValueError("durasi musik harus > 0")
    path_keluar = os.path.abspath(path_keluar)
    os.makedirs(os.path.dirname(path_keluar) or ".", exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="musik-purba-") as tmp:
        segmen = []
        for i, akor in enumerate(PROGRESI):
            p = os.path.join(tmp, f"akor{i}.wav")
            _render_segmen_akor(akor, durasi_segmen, p)
            segmen.append(p)

        # Satu putaran progresi, lalu diulang sampai durasi tercapai.
        daftar = os.path.join(tmp, "daftar.txt")
        putaran = math.ceil(durasi / (durasi_segmen * len(PROGRESI))) + 1
        with open(daftar, "w", encoding="utf-8") as f:
            for _ in range(putaran):
                for p in segmen:
                    f.write(f"file '{p}'\n")

        fade_out = min(1.8, durasi / 3)
        _jalankan([
            "ffmpeg", "-y", "-v", "error",
            "-f", "concat", "-safe", "0", "-i", daftar,
            "-af", (
                f"atrim=0:{durasi},asetpts=PTS-STARTPTS,"
                f"afade=t=in:st=0:d=0.8,"
                f"afade=t=out:st={max(durasi - fade_out, 0)}:d={fade_out},"
                f"volume={volume}"
            ),
            "-c:a", "pcm_s16le", path_keluar,
        ])
    return path_keluar


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Generate musik latar lembut (sine ffmpeg, bebas hak cipta)."
    )
    parser.add_argument("--durasi", type=float, required=True,
                        help="panjang musik dalam detik")
    parser.add_argument("--output", required=True, help="path file .wav keluar")
    parser.add_argument("--volume", type=float, default=1.0,
                        help="pengali volume akhir (bawaan 1.0, sudah pelan)")
    parser.add_argument("--durasi-segmen", type=float, default=4.0,
                        help="detik per akor (bawaan 4)")
    args = parser.parse_args(argv)
    try:
        buat_musik(args.durasi, args.output, volume=args.volume,
                   durasi_segmen=args.durasi_segmen)
    except (RuntimeError, ValueError) as e:
        print(f"Galat: {e}", file=sys.stderr)
        return 1
    print(f"Musik dibuat: {args.output} ({args.durasi:g} detik)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
