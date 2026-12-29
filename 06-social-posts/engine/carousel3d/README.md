# 3D carousels

Two seven-slide carousels for 1 and 2 January 2027, built as Blender scenes with the text added on top.
Every slide comes in two sizes: `ig/` (1080×1350) and `tiktok/` (1080×1920, with TikTok's caption and buttons kept clear).

| File | Carousel | Idea |
| :-- | :-- | :-- |
| `bumps.py` | 5 مطبات قبل الأوردر | A ball (the customer) on a track, one obstacle per slide. The track joins up when you swipe |
| `mug.py` | صوّر منتجك بموبايلك | One mug shot badly and well, one change per slide |

`lib.py` holds the shared Blender helpers, `page.py` the Chromium screenshot, `compose.py` the text and layouts.
Copy, captions and Pinterest references are in the carousel's JSON file.

```bash
pip install bpy pillow
export WORK=/tmp/optix-carousels
python3 textures.py
for i in 1 2 3 4 5 6 7; do python3 bumps.py $i 100 32; done     # "40 12" gives a quick preview
for s in good flash window messy plain high level detail use; do python3 mug.py $s 100 40; done
python3 -c "import compose; compose.photos()"                   # the «before» photos and the phone screen
python3 mug.py cover 100 40
for c in ../../2027-01-01_carousels/*.json; do python3 compose.py $c ../../2027-01-01_carousels; done
```

`page.py` uses the Chromium at `/opt/pw-browsers/chromium`; set `CHROME` to use another one.
