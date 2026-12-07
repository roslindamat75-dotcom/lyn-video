# Video Testimoni · Coach Lyn

- `top3-november.mp4` — Reel Top 3 Pemenang Batch November 2026 (32 saat, 9:16)
- `testimoni-21hari.mp4` — Reel testimoni 2 peserta (versi awal)

Tukar gambar dalam folder `gambar/`, kemudian render semula:

    cd testimoni
    HTML=reel-top3.html OUT=top3-november.mp4 node render.js

## Versi dengan voice over + muzik
- `top3-november-vo.mp4` — Top 3 + suara K. Lyn + muzik latar (36.5 saat)
- Muzik dijana sendiri oleh `muzik.py` (bebas hak cipta): `python3 muzik.py 36.5 8.5,14.5,18.2 18.2`

## Kisah K. Lyn (gaya scrapbook)
- `kisah-lyn.mp4` — 48.5 saat, teks + muzik
- Storyboard: `storyboard-kisah-lyn.png` · ubah ayat dalam `kisah-lyn.html` (senarai SCENES)
- Render: `HTML=kisah-lyn.html OUT=kisah-senyap.mp4 node render.js` kemudian gabung `muzik.py 48.5 23.5,42.2`
