"""Generated cover image: solid background, inset border, centered title."""
from io import BytesIO

from PIL import Image, ImageDraw, ImageFont

W, H = 1600, 2560
FONT_DIR = "C:/Windows/Fonts/"
REGULAR, BOLD = FONT_DIR + "georgia.ttf", FONT_DIR + "georgiab.ttf"

# Hard-coded per label_style: (background, accent text)
STYLES = {
    "range": ("#1b2a49", "#e8d9a8"),   # navy: six-month plan
    "list": ("#1f4a3a", "#e8d9a8"),    # green: Navigators
}


def _font(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size)  # raises OSError if Georgia is missing


def _wrap(draw: ImageDraw.ImageDraw, text: str, font, max_width: int) -> list[str]:
    lines, line = [], ""
    for word in text.split():
        trial = f"{line} {word}".strip()
        if line and draw.textlength(trial, font=font) > max_width:
            lines.append(line)
            line = word
        else:
            line = trial
    return [*lines, line]


def _centered(draw, lines, font, y, fill, spacing) -> int:
    for line in lines:
        draw.text((W / 2, y), line, font=font, fill=fill, anchor="ma")
        y += font.size + spacing
    return y


def make_cover(title: str, subtitle: str, style: str) -> bytes:
    bg, fg = STYLES[style]
    img = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(img)
    d.rectangle((80, 80, W - 80, H - 80), outline=fg, width=6)
    d.rectangle((110, 110, W - 110, H - 110), outline=fg, width=2)

    title_font = _font(BOLD, 190)
    lines = _wrap(d, title, title_font, W - 440)
    y = 640
    y = _centered(d, lines, title_font, y, fg, 30)

    y += 70
    d.line((W / 2 - 220, y, W / 2 + 220, y), fill=fg, width=4)
    y += 90
    y = _centered(d, ["World English Bible"], _font(REGULAR, 90), y, fg, 20)
    _centered(d, [subtitle], _font(REGULAR, 70), y + 30, fg, 20)

    buf = BytesIO()
    img.save(buf, "JPEG", quality=90)
    return buf.getvalue()
