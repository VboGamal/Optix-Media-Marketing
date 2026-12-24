import sys,subprocess,tempfile
# shot.py in.html out.png w h [transparent]
i,o,w,h=sys.argv[1:5]
with tempfile.TemporaryDirectory() as p:
    a=["/opt/pw-browsers/chromium","--headless=new","--no-sandbox","--disable-gpu","--allow-file-access-from-files","--hide-scrollbars",f"--user-data-dir={p}","--force-device-scale-factor=1",f"--window-size={w},{h}","--virtual-time-budget=4000",f"--screenshot={o}"]
    if len(sys.argv)>5:a.append("--default-background-color=00000000")
    subprocess.run(a+["file://"+i],check=True,capture_output=True)
