"""Backup logo, drawn in code, for when the assets folder has no picture."""
from functools import lru_cache

from PIL import Image, ImageDraw, ImageFilter

S = 1024


def gradient(top, bottom):
    """A color blend from top to bottom."""
    mask = Image.linear_gradient("L").resize((S, S))
    return Image.composite(Image.new("RGBA", (S, S), bottom), Image.new("RGBA", (S, S), top), mask)


def layer(mask, fill):
    out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    out.paste(fill if isinstance(fill, Image.Image) else Image.new("RGBA", (S, S), fill), (0, 0), mask)
    return out


def key_face(width, radius, cy):
    """A rounded square lying flat, seen at an angle."""
    flat = Image.new("L", (S, S), 0)
    a = (S - width) // 2
    ImageDraw.Draw(flat).rounded_rectangle((a, a, S - a, S - a), radius, fill=255)
    flat = flat.rotate(45, Image.BICUBIC).resize((S, int(S * 0.56)), Image.LANCZOS)
    mask = Image.new("L", (S, S), 0)
    mask.paste(flat, (0, cy - flat.height // 2))
    return mask


def star(cx, cy, r, waist=0.17):
    """A four-pointed sparkle with curved sides."""
    points = []
    tips = [(0, -1), (1, 0), (0, 1), (-1, 0)]
    for i, (x0, y0) in enumerate(tips):
        x1, y1 = tips[(i + 1) % 4]
        mx, my = (x0 + x1) * waist / 2, (y0 + y1) * waist / 2
        for step in range(24):
            t = step / 24
            x = (1 - t) ** 2 * x0 + 2 * t * (1 - t) * mx + t * t * x1
            y = (1 - t) ** 2 * y0 + 2 * t * (1 - t) * my + t * t * y1
            points.append((cx + x * r, cy + y * r * 1.15))
    mask = Image.new("L", (S, S), 0)
    ImageDraw.Draw(mask).polygon(points, fill=255)
    return mask


@lru_cache
def draw():
    tile = Image.new("L", (S, S), 0)
    ImageDraw.Draw(tile).rounded_rectangle((24, 24, S - 24, S - 24), 230, fill=255)
    img = layer(tile, gradient("#123F5C", "#061420"))

    top_y, depth = 660, 120
    side = key_face(560, 110, top_y)
    for dy in range(depth, 0, -4):                       # sides of the key
        img.alpha_composite(layer(side, "#0A5F73" if dy > 14 else "#0E8296"), (0, dy))
    img.alpha_composite(layer(side, gradient("#5FF0E0", "#12A5B5")))
    img.alpha_composite(layer(key_face(430, 90, top_y - 6), gradient("#1BB9C4", "#3FE0D6")))

    sparks = [star(512, 405, 260), star(795, 225, 95), star(230, 285, 65)]
    for blur, strength in ((90, 0.75), (35, 0.6)):       # glow
        for s in sparks[:1]:
            glow = s.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: min(255, int(v * 1.6 * strength)))
            img.alpha_composite(layer(glow, "#FFB52E"))
    for s in sparks:
        img.alpha_composite(layer(s, gradient("#FFF6CF", "#FFB31F")))

    out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    out.paste(img, (0, 0), Image.composite(img.getchannel("A"), Image.new("L", (S, S), 0), tile))
    return out
