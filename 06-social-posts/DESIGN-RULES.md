# Optix poster design rules (from Dec 19, 2026)

Goal: every post looks new, so followers never get used to one fixed look, but each one is still clearly Optix.

## 1. A new composition for every post
- No `layout` may repeat within the last 4 posts, and no `inspiration` pin may be reused ever.
  Check the `layout` and `inspiration` fields in the last two weeks of `posts.json` before designing.
- Built-in layout families in `engine/render.py`: `stack`, `bands`, `giant`, `split`, `versus`, `chat`, `note`.
- When a reference needs something the engine doesn't have, build it with the `html` field
  (extra absolute-positioned elements) or add a new layout family to the engine. Aim for at least
  one composition per week that has never been used before.
- Also rotate the hero: no cutout used twice in the same week. Add new cutouts to `engine/assets/heroes/`
  (Canva generate-image, background removed, greens shifted to #00bf63, black-and-white or black-and-green only).

## 2. Weekly reference research (Pinterest first)
1. Search Pinterest for **"social media post designs"** (plus variations such as "instagram post design",
   "creative social media poster"). Use the built-in browser on Ahmad's computer when it is signed in;
   otherwise find pin URLs with web search (`site:pinterest.com social media post designs`) and open single pins.
   If Pinterest is unreachable, use Behance, Figma Community or Canva templates instead.
2. Pick one strong poster per post whose layout fits that post's idea.
3. Analyze it before building: what grabs the eye first, the grid and scale contrast, how text and image
   interact, the font character, and the reading path. Write this in one line in the post's `notes`.
4. Copy only the composition and the visual trick (grid, scale contrast, split, cards, chat, cut-out, etc.).
   Never copy the pin's photos, illustrations, logos, brand names or exact artwork.
5. Record the pin URL in the post's `inspiration` field and in the sheet notes.

## 3. Always Optix
- Colors: #00bf63, #0a0a0a, #ffffff and their opacity tints, plus Optix navy #1d2588 (`theme: "navy"`)
  to break the pattern now and then (about one post a week). Green text never sits on white
  (on white, green is a fill under black text). On navy, text is white and the accent is green.
- Break the rhythm (Ahmad, 24 Dec 2026): regularly use blue or one loud, striking color (yellow, red, orange...; never pink) as the
  background so the post stops the scroll. One loud color per post, different from the posts next to it. Keep the logo
  one-color on these backgrounds (all black or all white), and keep Optix green somewhere in the scene.
- Fonts: Tajawal (Arabic) and Poppins (numbers and Latin) by default. To break the pattern you may use the
  reference's own font (Ahmad, 19 Dec 2026), or the closest free one (Google Fonts, OFL) when it is paid or
  unknown. Put the .ttf and its license in `engine/assets/fonts/` and set `font_head` / `font_latin` in
  posts.json. Arabic text needs a font with Arabic glyphs (e.g. Lalezar). Max one extra font per post.
- Logo top-left at 64px high.
- One accent word per post, one eye-hook (an odd-one-out element), clear reading path:
  kicker → headline → visual → CTA.

- For a one-off visual metaphor, build a 3D scene: see `engine/scene3d/`.

## 4. Tied to the positioning
- Reader: an Egyptian small-business or startup owner, written in Egyptian Arabic, frank and light.
- The enemy is "the post that's posted and forgotten"; the owner is the hero; Optix is the guide.
- Pick the visual from the idea: numbers → `giant`; before/after or do/don't → `versus`;
  customer messages or comments → `chat`; steps or checklists → `note`; a turn or contrast → `split`.
- CTAs ask for a send, a save, or "اكتب صفحتي في الكومنتات".

## 5. What matters most (Ahmad)
Every post must be: **strong** (stops the scroll), **on-brand** (clearly Optix), **delivers one clear message**,
and **purposeful** (useful to a business owner, with a CTA that fits). If a reference looks great but
can't carry the message, pick another one.

## 6. Before pushing
Open every PNG and check: no cut or overlapping text, logo visible, 1080×1350, layout not repeated, pin recorded.
