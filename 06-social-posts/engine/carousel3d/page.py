import os, subprocess, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(os.path.dirname(HERE), "assets")
WORK = os.path.abspath(os.environ.get("WORK", ".work"))
CHROME = os.environ.get("CHROME", "/opt/pw-browsers/chromium")


def shoot(body, out, w, h, transparent=False):
    """Screenshot an HTML fragment to a w x h PNG."""
    with tempfile.TemporaryDirectory() as p:
        f = os.path.join(p, "p.html")
        open(f, "w", encoding="utf-8").write('<!DOCTYPE html><html lang="ar" dir="rtl"><meta charset="utf-8">' + body)
        a = [CHROME, "--headless=new", "--no-sandbox", "--disable-gpu", "--allow-file-access-from-files", "--hide-scrollbars",
             f"--user-data-dir={p}/u", "--force-device-scale-factor=1", f"--window-size={w},{h}", "--virtual-time-budget=4000", f"--screenshot={out}"]
        if transparent:
            a.append("--default-background-color=00000000")
        subprocess.run(a + ["file://" + f], check=True, capture_output=True)
