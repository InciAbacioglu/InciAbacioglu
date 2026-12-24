"""Turn an image into ASCII art. Run by hand when the avatar changes (needs Pillow):
    python3 scripts/make_ascii.py avatar.png > assets/avatar.txt
"""
import sys
from PIL import Image, ImageOps

COLS, ROWS = 88, 52
CROP = (50, 0, 358, 400)  # left, top, right, bottom: the monitor and part of the keyboard
RAMP = " .:-=+*#%@"

img = ImageOps.autocontrast(Image.open(sys.argv[1]).convert("L").crop(CROP), cutoff=1)
img = img.resize((COLS, ROWS), Image.LANCZOS)
for y in range(ROWS):
    print("".join(RAMP[min(9, int(img.getpixel((x, y)) / 255 * 11))] for x in range(COLS)).rstrip())
