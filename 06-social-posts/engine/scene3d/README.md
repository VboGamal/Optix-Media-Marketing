# 3D scene posters

Used for five posts between 27 December 2026 and 5 January 2027: one visual metaphor per post, built as a 3D scene and rendered with Blender, with the text added on top.

| Scene | Post | Idea |
| :-- | :-- | :-- |
| `s1` | clean-page | An eraser clears the old offers and dead links off the page |
| `s2` | wrong-post | A folded strip where each fold is a carousel slide |
| `s3` | bad-comment | An emergency box with a ready reply behind the glass |
| `s4` | missing-pin | A map where every shop has a pin except yours |
| `s5` | big-shadow | A small kiosk with a tower's shadow |

```bash
pip install bpy            # Blender as a Python module (matches your Python version, about 430 MB)
export WORK=/tmp/optix3d
python3 textures.py                                        # Arabic lettering and scribbles
for s in s1 s2 s3 s4 s5; do python3 scenes.py $s 100 48; done   # use "40 16" for a quick preview
python3 compose.py ../../2027-01-03_week                   # headline, logo and call to action
```

`shot.py` uses the Chromium at `/opt/pw-browsers/chromium`; change the path there if yours is elsewhere.
