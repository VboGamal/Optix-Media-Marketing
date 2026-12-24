# Social posts (automated weekly pipeline)

Each week Claude researches what changed on social media and what small businesses and startups in Egypt care about, writes the ideas and Arabic captions, designs the posts in Optix identity, and drops them here.

| Step | Who | Where |
| :-- | :-- | :-- |
| Research, captions, poster design | Claude (weekly scheduled task) | this folder |
| Queue with status | Claude writes rows | Google Sheet "Optix Content Queue" |
| Approve or edit | Ahmad | the sheet, `status` column |
| Publish at 8 PM Cairo, Sun to Thu | Meta Muse (daily recurring task) | Facebook and Instagram |

## Folder layout

```
06-social-posts/
  engine/            renderer (HTML template, Tajawal font, logos)
  YYYY-MM-DD_week/   one folder per week (Sunday date)
    posts.json       ideas, poster text and captions
    *.png            1080 x 1350 posters, linked from the sheet
```

## Render posters locally

```bash
python3 engine/render.py 2026-12-20_week/posts.json 2026-12-20_week
```

Themes rotate between `dark`, `green` and `light`. In poster text, `**word**` highlights a word in the brand style.

Posters use the collage template (since Dec 19, 2026): stacked bold headline (`lines`, one accent word), one big cutout hero from `engine/assets/heroes/` (`hero`, optional `hero_h`, `hero_bleed`, `sticker`), torn paper, tape and doodles, in Optix colors only. Pick the hero that fits the idea; if none fits, add a new black-and-white or black-and-green cutout (transparent PNG) to `engine/assets/heroes/` in the same style. All fields are documented at the top of `engine/render.py`.

Every poster gets a new composition (since Dec 19, 2026): see `DESIGN-RULES.md`. Layout families in the engine: `stack`, `bands`, `giant`, `split`, `versus`, `chat`, `note`, plus an `html` field for one-off designs. Each post records its `layout` and the Pinterest pin it was inspired by in `inspiration`.

## Carousels (Instagram + TikTok)

```bash
python3 engine/carousel.py 2026-12-27_week/carousels/2026-12-28-bekam.json 2026-12-27_week/carousels
```

One JSON per carousel (slide types `cover`, `step`, `cta`; fields documented at the top of `engine/carousel.py`).
Every slide is rendered twice: `ig/` at 1080×1350 and `tiktok/` at 1080×1920 (photo mode, with the caption and
button areas kept clear). Captions for both platforms live in the JSON and in `CAPTIONS.md` next to it.

In the content sheet a carousel is one row: column I holds all the `ig/` links, one per line in slide order, and Muse
publishes them as one post (rule 5 in the `Muse Rules` tab). TikTok is posted by hand from `tiktok/`.
