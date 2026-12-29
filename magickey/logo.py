"""The logo: cuts the banner and the icon out of the large picture in the assets folder.
Running python -m magickey.logo creates icon.ico"""
import sys
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

from . import drawn_logo

ASSETS = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent)) / "assets"
WIDTH = 2576                                             # the boxes below are for a picture this wide
BANNER, ICON = (740, 170, 1836, 1000), (1030, 390, 1555, 915)


@lru_cache
def picture():
    """The first picture in the folder that is wide enough. Its name does not matter."""
    for path in sorted(ASSETS.glob("*")):
        if path.suffix.lower() in (".jpg", ".jpeg", ".png"):
            try:
                img = Image.open(path)
                if img.width >= 1000 and 1.7 < img.width / img.height < 1.85:
                    return img.convert("RGB")
            except OSError:                              # damaged file
                pass
    return None


def cut(box):
    scale = picture().width / WIDTH
    return picture().crop([round(v * scale) for v in box])


def rounded(img, box, radius, blur=0):
    """Rounded corners. With blur, the edges fade into the background."""
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle(box, radius, fill=255)
    img.putalpha(mask.filter(ImageFilter.GaussianBlur(blur)) if blur else mask)
    return img


def make_banner(width):
    """The large picture at the top of the window."""
    if not picture():
        return make_logo(width // 2)
    img = cut(BANNER).resize((1096, 830), Image.LANCZOS)
    img = rounded(img, (70, 60, 1026, 780), 150, blur=34)
    return img.resize((width, round(width * 830 / 1096)), Image.LANCZOS)


@lru_cache
def icon():
    if not picture():
        return drawn_logo.draw()
    return rounded(cut(ICON).resize((1024, 1024), Image.LANCZOS), (0, 0, 1023, 1023), 210)


def make_logo(size=256, active=True):
    """The square icon."""
    img = icon().resize((size, size), Image.LANCZOS)
    if not active:                                       # gray while the program is paused
        gray = img.convert("L").convert("RGBA")
        gray.putalpha(img.getchannel("A"))
        img = gray
    return img


if __name__ == "__main__":
    make_logo().save("icon.ico", sizes=[(s, s) for s in (16, 32, 48, 64, 128, 256)])
