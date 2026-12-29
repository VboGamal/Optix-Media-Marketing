# Collage carousels (paper receipt, Ramadan night strip)

    WORK=/tmp/work python3 returns.py ../../2027-01-08_carousels/returns-2026.json OUT_DIR
    WORK=/tmp/work python3 ramadan.py ../../2027-01-08_carousels/ramadan-month.json OUT_DIR

Text lives in the JSON files. Each run writes `ig/` (1080x1350) and `tiktok/` (1080x1920, bottom 440 and right 150 px kept clear).
Needs Pillow, numpy and Chromium (`CHROME` overrides the path). Cutouts are in `assets/heroes/`; the white sticker edge is added at render time.
Delete the WORK folder after changing a moon phase or a cutout, because those images are cached there.
