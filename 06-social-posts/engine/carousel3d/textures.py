"""Arabic lettering used on the 3D objects. WORK=.work python3 textures.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from page import ASSETS, WORK, shoot
os.makedirs(WORK, exist_ok=True)
CSS = f"""@font-face{{font-family:H;src:url({ASSETS}/fonts/Alexandria-Black.ttf)}}
*{{margin:0}}body{{font-family:H;display:flex;align-items:center;justify-content:center;height:100vh;overflow:hidden;color:#0a0a0a;direction:rtl;line-height:1.25;text-align:center;white-space:nowrap}}"""
T = {
    "q1": ("اسمك؟", 480, 300, 112), "q2": ("عنوانك؟", 480, 300, 98), "q3": ("موبايلك؟", 480, 300, 88),
    "ship": ("+ الشحن", 700, 300, 150),
}
for k, (t, w, h, fs) in T.items():
    shoot(f"<style>{CSS}</style><div style='font-size:{fs}px'>{t}</div>", f"{WORK}/{k}.png", w, h, True)
# the X of the Optix logo, for the shopping bag
shoot(f"<style>{CSS}</style><div style='width:260px;height:300px;overflow:hidden;position:relative'><img src='{ASSETS}/logo-black.png' style='position:absolute;height:420px;right:-6px;top:-10px'></div>", f"{WORK}/x.png", 300, 300, True)
