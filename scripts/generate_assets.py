#!/usr/bin/env python3
"""
Generate bright, vibrant multi-color (Sakura Pink + Sky Cyan + Mint + Sunny Gold + Lavender)
pixel-art Yu-Gi-Oh! animated SVG assets for Nguyen Minh Hieu's (@hieu-ngn) GitHub Profile README,
including a real 16-bit pixelated version of his GitHub avatar inside the Duelist Monster Card.
"""

import base64
from html import escape
from io import BytesIO
from pathlib import Path
import xml.etree.ElementTree as ET

from PIL import Image, ImageEnhance

OUT_DIR = Path(__file__).resolve().parent.parent / "assets"
OUT_DIR.mkdir(parents=True, exist_ok=True)
AVATAR_SRC = OUT_DIR / "avatar-source.jpg"

# ---------------------------------------------------------------------------
# 5x7 Pixel Bitmap Font (crisp pixel-art lettering with zero external fonts)
# ---------------------------------------------------------------------------
FONT_5X7 = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "C": ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    "D": ["11100", "10010", "10001", "10001", "10001", "10010", "11100"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "G": ["01110", "10001", "10000", "10111", "10001", "10001", "01111"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    "J": ["00111", "00010", "00010", "00010", "00010", "10010", "01100"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "Q": ["01110", "10001", "10001", "10001", "10101", "10010", "01101"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    "W": ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    "X": ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "Z": ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    "0": ["01110", "10011", "10101", "10101", "11001", "10001", "01110"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00001", "00110", "01000", "10000", "11111"],
    "3": ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
    "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    "5": ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    "6": ["01110", "10000", "11110", "10001", "10001", "10001", "01110"],
    "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    "9": ["01110", "10001", "10001", "01111", "00001", "00001", "01110"],
    "!": ["00100", "00100", "00100", "00100", "00100", "00000", "00100"],
    ".": ["00000", "00000", "00000", "00000", "00000", "01100", "01100"],
    "-": ["00000", "00000", "00000", "11111", "00000", "00000", "00000"],
    "/": ["00001", "00010", "00010", "00100", "01000", "01000", "10000"],
    "&": ["01100", "10010", "01100", "01010", "10001", "10010", "01101"],
    "@": ["01110", "10001", "10111", "10101", "10110", "10000", "01110"],
    "_": ["00000", "00000", "00000", "00000", "00000", "00000", "11111"],
    "'": ["00100", "00100", "01000", "00000", "00000", "00000", "00000"],
    ":": ["00000", "00100", "00100", "00000", "00100", "00100", "00000"],
    " ": ["000", "000", "000", "000", "000", "000", "000"],
}


def pixel_text_width(text: str, px: int, spacing: int = 1) -> int:
    cols = 0
    for idx, ch in enumerate(text.upper()):
        glyph = FONT_5X7.get(ch, FONT_5X7[" "])
        cols += len(glyph[0])
        if idx < len(text) - 1:
            cols += spacing
    return cols * px


def render_pixel_text(
    text: str,
    x: int,
    y: int,
    px: int,
    fill: str,
    shadow: str | None = None,
    glow_shadow: str | None = None,
    highlight: str | None = None,
    spacing: int = 1,
    center_at: int | None = None,
    letter_colors: list[str] | None = None,
) -> str:
    """Render crisp SVG <rect> bitmap text with optional colorful shadow & highlight."""
    if center_at is not None:
        w = pixel_text_width(text, px, spacing)
        x = int(center_at - w / 2)

    parts: list[str] = []
    cur_x = x
    color_idx = 0
    for ch in text.upper():
        glyph = FONT_5X7.get(ch, FONT_5X7[" "])
        gw = len(glyph[0])
        ch_fill = fill
        if letter_colors and ch != " ":
            ch_fill = letter_colors[color_idx % len(letter_colors)]
            color_idx += 1
        for r, row in enumerate(glyph):
            for c, bit in enumerate(row):
                if bit == "1":
                    rx = cur_x + c * px
                    ry = y + r * px
                    if glow_shadow:
                        parts.append(
                            f'<rect x="{rx + px * 2}" y="{ry + px * 2}" width="{px}" height="{px}" fill="{glow_shadow}" opacity="0.6"/>'
                        )
                    if shadow:
                        parts.append(
                            f'<rect x="{rx + px}" y="{ry + px}" width="{px}" height="{px}" fill="{shadow}"/>'
                        )
                    parts.append(
                        f'<rect x="{rx}" y="{ry}" width="{px}" height="{px}" fill="{ch_fill}"/>'
                    )
                    if highlight and r <= 1:
                        parts.append(
                            f'<rect x="{rx}" y="{ry}" width="{px}" height="{max(1, px // 2)}" fill="{highlight}" opacity="0.55"/>'
                        )
        cur_x += (gw + spacing) * px
    return "\n".join(parts)


def render_pixel_grid(
    grid: list[str],
    cmap: dict[str, str],
    x: int,
    y: int,
    px: int,
    cls: str = "",
) -> str:
    """Render a 2D ASCII pixel-art sprite as crisp horizontal-run SVG rects."""
    rects = []
    for r, row in enumerate(grid):
        c = 0
        while c < len(row):
            ch = row[c]
            if ch in cmap:
                start = c
                while c < len(row) and row[c] == ch:
                    c += 1
                w = (c - start) * px
                rects.append(
                    f'<rect x="{x + start * px}" y="{y + r * px}" width="{w}" height="{px}" fill="{cmap[ch]}"/>'
                )
            else:
                c += 1
    if cls:
        return f'<g class="{cls}">\n' + "\n".join(rects) + "\n</g>"
    return "<g>\n" + "\n".join(rects) + "\n</g>"


def render_level_star(cx: int, cy: int, px: int = 2, delay: float = 0.0) -> str:
    """Render a classic vibrant Yu-Gi-Oh! pixel level orb with golden star inside."""
    grid = [
        "..OOOO..",
        ".ORRRRO.",
        "ORRYRYRO",
        "ORYYYYRO",
        "ORYWWYRO",
        "ORRYRYRO",
        ".ORRRRO.",
        "..OOOO..",
    ]
    cmap = {
        "O": "#2D1B4E",
        "R": "#FF5E7E",
        "Y": "#FFE047",
        "W": "#FFFDF2",
    }
    x = cx - 4 * px
    y = cy - 4 * px
    inner = render_pixel_grid(grid, cmap, x, y, px)
    return f'<g class="twinkle" style="animation-delay:{delay:.2f}s">{inner}</g>'


def render_sparkle(x: int, y: int, px: int = 2, color: str = "#FFFFFF", delay: float = 0.0) -> str:
    grid = [
        "..C..",
        "..C..",
        "CCWCC",
        "..C..",
        "..C..",
    ]
    cmap = {"C": color, "W": "#FFFFFF"}
    inner = render_pixel_grid(grid, cmap, x, y, px)
    return f'<g class="sparkle" style="animation-delay:{delay:.2f}s">{inner}</g>'


def render_heart(x: int, y: int, px: int = 2, fill: str = "#FF4D94") -> str:
    grid = [
        ".OO.OO.",
        "OHOOHHO",
        "OHHHHHO",
        ".OHHHO.",
        "..OHO..",
        "...O...",
    ]
    cmap = {"O": "#2D1B4E", "H": fill}
    return render_pixel_grid(grid, cmap, x, y, px)


def render_pixel_frame(
    w: int,
    h: int,
    bg_url: str,
    border: str = "#2D1B4E",
    inner: str = "url(#frameGrad)",
) -> str:
    """Create a stepped retro pixel-corner frame with bright multi-color corner gems."""
    return f"""
  <!-- Outer pixel stepped frame -->
  <rect x="8" y="4" width="{w - 16}" height="{h - 8}" fill="{border}"/>
  <rect x="4" y="8" width="{w - 8}" height="{h - 16}" fill="{border}"/>
  <rect x="12" y="8" width="{w - 24}" height="{h - 16}" fill="{inner}"/>
  <rect x="8" y="12" width="{w - 16}" height="{h - 24}" fill="{inner}"/>
  <rect x="16" y="12" width="{w - 32}" height="{h - 24}" fill="url(#{bg_url})"/>
  <rect x="12" y="16" width="{w - 24}" height="{h - 32}" fill="url(#{bg_url})"/>
  <!-- Corner pixel gems (Cyan, Gold, Mint, Pink) -->
  <rect x="14" y="14" width="7" height="7" fill="#38BDF8"/>
  <rect x="14" y="14" width="3" height="3" fill="#E0F2FE"/>
  <rect x="{w - 21}" y="14" width="7" height="7" fill="#FFD54F"/>
  <rect x="{w - 21}" y="14" width="3" height="3" fill="#FFFDE7"/>
  <rect x="14" y="{h - 21}" width="7" height="7" fill="#34D399"/>
  <rect x="14" y="{h - 21}" width="3" height="3" fill="#D1FAE5"/>
  <rect x="{w - 21}" y="{h - 21}" width="7" height="7" fill="#FF4D94"/>
  <rect x="{w - 21}" y="{h - 21}" width="3" height="3" fill="#FFE4F2"/>
"""


# ---------------------------------------------------------------------------
# Pixelate User's Real GitHub Avatar -> Crisp 16-bit Pixel Art Base64 PNG
# ---------------------------------------------------------------------------
def build_pixelated_avatar_b64(target_w: int = 260, target_h: int = 216, pixel_size: int = 4) -> str:
    """
    Convert the user's real GitHub avatar into vibrant, crisp 16-bit pixel art:
    - Crops neatly around the face/shoulders to fit the Yu-Gi-Oh! card art window
    - Brightens & lifts deep maroon backdrop slightly into a vibrant berry-indigo aura
    - Quantizes into 26 clean retro colors without noisy dithering
    - Upscales with NEAREST so every pixel block is razor sharp on GitHub
    """
    img = Image.open(AVATAR_SRC).convert("RGB")
    sw, sh = img.size

    # Crop slightly top-biased to highlight face & upper suit in 260x216 ratio
    target_ratio = target_w / target_h
    crop_w = sw
    crop_h = int(sw / target_ratio)
    if crop_h > sh:
        crop_h = sh
        crop_w = int(sh * target_ratio)
    left = (sw - crop_w) // 2
    top = max(0, int((sh - crop_h) * 0.22))
    img = img.crop((left, top, left + crop_w, top + crop_h))

    # Gentle brightness/contrast lift (keep skin natural warm golden-peach, not oversaturated)
    img = ImageEnhance.Brightness(img).enhance(1.16)
    img = ImageEnhance.Contrast(img).enhance(1.08)
    img = ImageEnhance.Color(img).enhance(0.92)

    # Downsample to true pixel-art grid
    grid_w = target_w // pixel_size  # 65 px wide
    grid_h = target_h // pixel_size  # 54 px tall
    small = img.resize((grid_w, grid_h), Image.Resampling.LANCZOS)

    # Flood-fill ONLY the connected outer maroon background from the top/side edges
    # so zero background pixels ever leak onto his face, forehead, hair, or suit!
    px_data = small.load()
    visited = [[False] * grid_w for _ in range(grid_h)]
    bg_mask = [[False] * grid_w for _ in range(grid_h)]

    bg_r0, bg_g0, bg_b0 = px_data[1, 1]

    def is_outer_bg(x: int, y: int) -> bool:
        r, g, b = px_data[x, y]
        return (
            abs(r - bg_r0) <= 38
            and abs(g - bg_g0) <= 26
            and abs(b - bg_b0) <= 26
            and (r - g) >= 12
            and r >= 20
        )

    from collections import deque
    q: deque[tuple[int, int]] = deque()
    for x in range(grid_w):
        if is_outer_bg(x, 0):
            visited[0][x] = True
            q.append((x, 0))
    for y in range(grid_h):
        for x in (0, grid_w - 1):
            if not visited[y][x] and is_outer_bg(x, y):
                visited[y][x] = True
                q.append((x, y))

    while q:
        cx, cy = q.popleft()
        bg_mask[cy][cx] = True
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = cx + dx, cy + dy
            if 0 <= nx < grid_w and 0 <= ny < grid_h and not visited[ny][nx]:
                if is_outer_bg(nx, ny):
                    visited[ny][nx] = True
                    q.append((nx, ny))

    # Quantize ONLY the subject portrait into its own clean 20-color warm retro palette
    # so face highlights stay pure golden-peach (never colliding with sky cyan/pink!)
    subj_img = small.copy()
    subj_px = subj_img.load()
    for y in range(grid_h):
        for x in range(grid_w):
            if bg_mask[y][x]:
                subj_px[x, y] = (38, 24, 58)
            else:
                r, g, b = subj_px[x, y]
                if r < 34 and g < 26 and b < 28:
                    subj_px[x, y] = (38, 24, 58)

    subj_quant = subj_img.quantize(
        colors=20, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE
    ).convert("RGB")
    sq_px = subj_quant.load()

    # Composite crisp quantized portrait onto bright pastel Sky-Cyan -> Lavender -> Sakura-Pink sky
    final_small = Image.new("RGB", (grid_w, grid_h))
    out_px = final_small.load()
    for y in range(grid_h):
        for x in range(grid_w):
            if bg_mask[y][x]:
                t = y / max(1, grid_h - 1)
                if t < 0.45:
                    k = t / 0.45
                    br = int(135 + (222 - 135) * k)
                    bg = int(222 + (170 - 222) * k)
                    bb = int(252 + (252 - 252) * k)
                elif t < 0.82:
                    k = (t - 0.45) / 0.37
                    br = int(222 + (255 - 222) * k)
                    bg = int(170 + (158 - 170) * k)
                    bb = int(252 + (212 - 252) * k)
                else:
                    k = (t - 0.82) / 0.18
                    br = 255
                    bg = int(158 + (228 - 158) * k)
                    bb = int(212 + (165 - 212) * k)
                if (x + y) % 2 == 0:
                    br = min(255, br + 6)
                    bg = min(255, bg + 6)
                    bb = min(255, bb + 6)
                out_px[x, y] = (br, bg, bb)
            else:
                out_px[x, y] = sq_px[x, y]

    # Upscale back with NEAREST for razor-sharp square pixel blocks
    pixel_art = final_small.resize((target_w, target_h), Image.Resampling.NEAREST)
    pixel_art.save(OUT_DIR / "avatar-pixel.png", format="PNG", optimize=True)

    buf = BytesIO()
    pixel_art.save(buf, format="PNG", optimize=True)
    return base64.b64encode(buf.getvalue()).decode("ascii")


# ---------------------------------------------------------------------------
# 1. HERO BANNER (960 x 320) — Candy Starlight Pink/Cyan/Gold/Mint Arena
# ---------------------------------------------------------------------------
def build_hero_banner() -> None:
    w, h = 960, 320

    # Pixel Millennium Puzzle (Gold + Aqua Jewel + Pink Eye)
    puzzle_grid = [
        "........OOO........",
        ".......OYYYO.......",
        "......OYYWYYO......",
        ".......OYYYO.......",
        "........OOO........",
        ".OOOOOOOOOOOOOOOOO.",
        "OYYYYYYYWWWYYYYYYYO",
        "OYYGYYYYYYYYYYGYYYO",
        ".OYYGYYOOOOOYYGYYO.",
        "..OYYYOOCPPCOYYYO..",
        "...OYYOPWPPPOYYO...",
        "....OYOOCPPCOYO....",
        ".....OYYOOOYOO.....",
        "......OYYYYYO......",
        ".......OYYYO.......",
        "........OYO........",
        ".........O.........",
    ]
    puzzle_cmap = {
        "O": "#2D1B4E",
        "Y": "#FFD54F",
        "W": "#FFFDE7",
        "G": "#F59E0B",
        "P": "#FF4D94",
        "C": "#38BDF8",
    }

    # Cute Winged Pastel Lavender-Pink Kuriboh with Sky-Blue Wings
    mascot_grid = [
        "....OO....OO....",
        "...OLOO..OOLO...",
        "..OLLLLOLLLLO...",
        "..OLWWLLLLWWLO..",
        ".OOLLLLLLLLLLOO.",
        "OCCOLLLLLLLLOCCO",
        "OCCOLLKLLKKLOCCO",
        ".O.OLLYLLYYLO.O.",
        "...OLLKPPKKLO...",
        "...OLLLWWLLLO...",
        "....OLLLLLLO....",
        "....OOOLLLLO....",
        ".....OO..OO.....",
    ]
    mascot_cmap = {
        "O": "#2D1B4E",
        "L": "#D8B4FE",
        "P": "#FF66B2",
        "W": "#FFF5FA",
        "Y": "#FFD54F",
        "C": "#67E8F9",
        "K": "#2D1B4E",
    }

    # Floating Mini Holo Card (Mint-Cyan + Gold + Pink)
    mini_card_grid = [
        "OOOOOOOOOOOOO",
        "OCCCCCCCCCCCO",
        "OCYYYYYYYYYCO",
        "OCCCCCCCCCCCO",
        "OCMMMMMMMMMCO",
        "OCMMWWWWWMMCO",
        "OCMMWPPPWMMCO",
        "OCMMWPYPWMMCO",
        "OCMMWPPPWMMCO",
        "OCMMWWWWWMMCO",
        "OCMMMMMMMMMCO",
        "OCCCCCCCCCCCO",
        "OCWWWWWWWWWCO",
        "OCWPPPPPWWWCO",
        "OCWWWWWWWWWCO",
        "OCCCCCCCCCCCO",
        "OOOOOOOOOOOOO",
    ]
    mini_card_cmap = {
        "O": "#2D1B4E",
        "C": "#38BDF8",
        "M": "#6EE7B7",
        "P": "#FF4D94",
        "Y": "#FFD54F",
        "W": "#FFFDF7",
    }

    # Fluffy Pixel Cloud
    cloud_grid = [
        "....OOOOOO......",
        "..OOWWWWWWO.....",
        ".OWWWWWWWWWO....",
        "OWWWWWWWWWWWOO..",
        "OWWWWWWWWWWWWWO.",
        "OCCCCCCCCCCCCCO.",
        ".OOOOOOOOOOOOO..",
    ]
    cloud_cmap = {"O": "#93C5FD", "W": "#FFFFFF", "C": "#E0F2FE"}

    # Pixel Stars/Petals
    petal_grid = [".PP.", "PWWP", ".PP."]
    petal_pink = {"P": "#FF66B2", "W": "#FFE4F2"}
    petal_mint = {"P": "#34D399", "W": "#D1FAE5"}
    petal_cyan = {"P": "#38BDF8", "W": "#E0F2FE"}

    stars_svg = "\n".join(
        render_level_star(354 + i * 36, 152, px=2, delay=i * 0.16) for i in range(8)
    )

    # Bright Candy-Rainbow Equalizer Bars
    eq_colors = ["#FF4D94", "#FB7185", "#FBBF24", "#34D399", "#38BDF8", "#A855F7"]
    heights = [8, 14, 18, 10, 22, 16, 12, 20, 14, 10, 18, 24, 16, 12, 8]
    eq_bars = []
    for idx, bh in enumerate(heights):
        bx = 398 + idx * 11
        color = eq_colors[idx % len(eq_colors)]
        eq_bars.append(
            f'<rect class="eq" style="animation-delay:{idx * 0.09:.2f}s" x="{bx}" y="{274 - bh}" width="7" height="{bh}" fill="{color}"/>'
        )

    # Colorful pixel dither horizon
    dither_rects = []
    dither_colors = ["#FF85C0", "#7DD3FC", "#C4B5FD", "#6EE7B7", "#FDE047"]
    for idx, col in enumerate(range(16, w - 16, 12)):
        dc = dither_colors[idx % len(dither_colors)]
        dither_rects.append(f'<rect x="{col}" y="220" width="6" height="6" fill="{dc}" opacity="0.5"/>')
        dither_rects.append(f'<rect x="{col + 6}" y="226" width="6" height="6" fill="{dc}" opacity="0.55"/>')

    # Main Pixel Art Title: vibrant pink + electric sky-cyan arcade pop!
    title_svg = render_pixel_text(
        "NGUYEN MINH HIEU",
        x=0,
        y=60,
        px=5,
        fill="#FF2E88",
        shadow="#2D1B4E",
        glow_shadow="#38BDF8",
        highlight="#FFFDF7",
        spacing=1,
        center_at=480,
    )

    handle_svg = render_pixel_text(
        "@HIEU-NGN",
        x=0,
        y=236,
        px=2,
        fill="#2D1B4E",
        spacing=1,
        center_at=142,
    )

    lp_svg = render_pixel_text(
        "LP 8000",
        x=0,
        y=236,
        px=2,
        fill="#0284C7",
        spacing=1,
        center_at=826,
    )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" shape-rendering="crispEdges">
  <defs>
    <linearGradient id="skyGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#DDF6FF"/>
      <stop offset="35%" stop-color="#F6E0FF"/>
      <stop offset="70%" stop-color="#FFD4EB"/>
      <stop offset="100%" stop-color="#FFF5C8"/>
    </linearGradient>
    <linearGradient id="frameGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#38BDF8"/>
      <stop offset="35%" stop-color="#C084FC"/>
      <stop offset="70%" stop-color="#FF5CA8"/>
      <stop offset="100%" stop-color="#FBBF24"/>
    </linearGradient>
    <linearGradient id="holoSheen" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0"/>
      <stop offset="50%" stop-color="#FFFFFF" stop-opacity="0.42"/>
      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="innerClip">
      <rect x="16" y="16" width="{w - 32}" height="{h - 32}"/>
    </clipPath>
  </defs>
  <style>
    @keyframes floatY {{
      0%, 100% {{ transform: translateY(0px); }}
      50% {{ transform: translateY(-7px); }}
    }}
    @keyframes floatSlow {{
      0%, 100% {{ transform: translateY(0px); }}
      50% {{ transform: translateY(-5px); }}
    }}
    @keyframes twinkle {{
      0%, 100% {{ opacity: 1; }}
      50% {{ opacity: 0.45; }}
    }}
    @keyframes sparklePop {{
      0%, 100% {{ opacity: 0.25; }}
      50% {{ opacity: 1; }}
    }}
    @keyframes sheenMove {{
      0% {{ transform: translateX(-300px) skewX(-24deg); }}
      100% {{ transform: translateX(1300px) skewX(-24deg); }}
    }}
    @keyframes eqBounce {{
      0%, 100% {{ opacity: 0.65; }}
      50% {{ opacity: 1; }}
    }}
    .float1 {{ animation: floatY 3.2s ease-in-out infinite; }}
    .float2 {{ animation: floatSlow 3.8s ease-in-out infinite; }}
    .twinkle {{ animation: twinkle 2.2s steps(2, end) infinite; }}
    .sparkle {{ animation: sparklePop 1.8s steps(2, end) infinite; }}
    .sheen {{ animation: sheenMove 5.5s linear infinite; }}
    .eq {{ animation: eqBounce 1.2s steps(2, end) infinite; }}
  </style>

  {render_pixel_frame(w, h, "skyGrad")}

  <g clip-path="url(#innerClip)">
    <!-- Soft pastel duel grid -->
    <g opacity="0.22" stroke="#A855F7" stroke-width="2">
      <line x1="16" y1="64" x2="{w - 16}" y2="64"/>
      <line x1="16" y1="128" x2="{w - 16}" y2="128"/>
      <line x1="16" y1="192" x2="{w - 16}" y2="192"/>
      <line x1="16" y1="256" x2="{w - 16}" y2="256"/>
      <line x1="160" y1="16" x2="160" y2="{h - 16}"/>
      <line x1="320" y1="16" x2="320" y2="{h - 16}"/>
      <line x1="480" y1="16" x2="480" y2="{h - 16}"/>
      <line x1="640" y1="16" x2="640" y2="{h - 16}"/>
      <line x1="800" y1="16" x2="800" y2="{h - 16}"/>
    </g>

    <!-- Fluffy Sky Pixel Clouds -->
    <g class="float2">
      {render_pixel_grid(cloud_grid, cloud_cmap, 146, 26, 3)}
      {render_pixel_grid(cloud_grid, cloud_cmap, 720, 30, 3)}
    </g>

    <!-- Multi-color dither horizon -->
    {''.join(dither_rects)}
    <rect x="16" y="232" width="{w - 32}" height="72" fill="#FFFFFF" opacity="0.52"/>
    <rect x="16" y="230" width="{w - 32}" height="4" fill="url(#frameGrad)"/>

    <!-- Left: Floating Gold-Cyan-Pink Millennium Puzzle -->
    <g class="float1">
      {render_pixel_grid(puzzle_grid, puzzle_cmap, 56, 72, 5)}
    </g>

    <!-- Right: Floating Mint-Cyan Holo Card + Lavender-Blue Kuriboh -->
    <g class="float2">
      {render_pixel_grid(mini_card_grid, mini_card_cmap, 790, 54, 4)}
    </g>
    <g class="float1">
      {render_pixel_grid(mascot_grid, mascot_cmap, 838, 128, 4)}
    </g>

    <!-- Top Multi-Color Badge Pill -->
    <rect x="348" y="24" width="264" height="24" fill="#2D1B4E"/>
    <rect x="350" y="26" width="260" height="20" fill="url(#frameGrad)"/>
    <text x="480" y="40" text-anchor="middle" font-family="'Courier New', Consolas, monospace" font-size="12" font-weight="900" letter-spacing="2" fill="#FFFDF7">★ STARLIGHT DUELIST ★</text>

    <!-- Main Pixel Art Name -->
    {title_svg}

    <!-- Subtitle Ribbon -->
    <rect x="206" y="108" width="548" height="26" fill="#2D1B4E"/>
    <rect x="208" y="110" width="544" height="22" fill="#FFFDF9"/>
    <rect x="208" y="110" width="8" height="22" fill="#38BDF8"/>
    <rect x="744" y="110" width="8" height="22" fill="#FFD54F"/>
    <text x="480" y="125" text-anchor="middle" font-family="'Courier New', Consolas, monospace" font-size="13.5" font-weight="800" letter-spacing="0.8" fill="#2D1B4E">IT Business Analyst  •  Data Analyst  •  Web &amp; Game Builder</text>

    <!-- 8 Twinkling Yu-Gi-Oh! Level Stars -->
    {stars_svg}

    <!-- Quote Mini Pill -->
    <rect x="238" y="176" width="484" height="28" fill="#2D1B4E"/>
    <rect x="240" y="178" width="480" height="24" fill="#FFFDF9"/>
    <rect x="240" y="178" width="10" height="24" fill="#FF4D94"/>
    <rect x="250" y="178" width="6" height="24" fill="#34D399"/>
    <rect x="710" y="178" width="10" height="24" fill="#FF4D94"/>
    <rect x="704" y="178" width="6" height="24" fill="#38BDF8"/>
    <text x="480" y="194" text-anchor="middle" font-family="'Courier New', Consolas, monospace" font-size="12" font-weight="800" fill="#2D1B4E">「 Turning Requirements &amp; Data into Winning Combos 」</text>

    <!-- Bottom HUD Bar -->
    <!-- Left Handle Badge -->
    <rect x="44" y="226" width="188" height="36" fill="#2D1B4E"/>
    <rect x="46" y="228" width="184" height="32" fill="#FFFDF9"/>
    <rect x="46" y="228" width="184" height="4" fill="#7DD3FC"/>
    {handle_svg}
    {render_heart(54, 236, px=2, fill="#FF4D94")}

    <!-- Center Candy-Rainbow Pixel Equalizer -->
    <rect x="384" y="238" width="192" height="42" fill="#2D1B4E"/>
    <rect x="386" y="240" width="188" height="38" fill="#FFFDF9"/>
    {''.join(eq_bars)}

    <!-- Right LP Gauge -->
    <rect x="734" y="226" width="182" height="36" fill="#2D1B4E"/>
    <rect x="736" y="228" width="178" height="32" fill="#FFFDF9"/>
    <rect x="736" y="228" width="178" height="4" fill="#FFD54F"/>
    {lp_svg}
    <!-- Bright Mint + Cyan + Pink LP Bar -->
    <rect x="748" y="252" width="154" height="6" fill="#2D1B4E"/>
    <rect x="750" y="254" width="150" height="2" fill="#FF4D94"/>
    <rect x="750" y="254" width="118" height="2" fill="#38BDF8"/>
    <rect x="750" y="254" width="84" height="2" fill="#34D399"/>

    <!-- Twinkling Multi-Color Sparkles & Pixel Confetti -->
    {render_sparkle(164, 88, 3, "#FFD54F", 0.1)}
    {render_sparkle(208, 162, 2, "#38BDF8", 0.5)}
    {render_sparkle(752, 92, 3, "#34D399", 0.3)}
    {render_sparkle(740, 178, 2, "#FF4D94", 0.9)}
    {render_sparkle(288, 34, 2, "#FF4D94", 0.7)}
    {render_sparkle(660, 36, 2, "#38BDF8", 1.1)}
    {render_pixel_grid(petal_grid, petal_pink, 260, 248, 3)}
    {render_pixel_grid(petal_grid, petal_cyan, 316, 272, 2)}
    {render_pixel_grid(petal_grid, petal_mint, 672, 254, 3)}
    {render_pixel_grid(petal_grid, petal_pink, 622, 242, 2)}

    <!-- Secret Rare Diagonal Holo Sheen -->
    <rect class="sheen" x="0" y="0" width="140" height="{h}" fill="url(#holoSheen)"/>
  </g>
</svg>
"""
    (OUT_DIR / "hero-banner.svg").write_text(svg, encoding="utf-8")


# ---------------------------------------------------------------------------
# 2. SLOGAN BANNER (880 x 78) — Multi-Color Pastel Prism Ribbon
# ---------------------------------------------------------------------------
def build_slogan_banner() -> None:
    w, h = 880, 78
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" shape-rendering="crispEdges">
  <defs>
    <linearGradient id="sloganBg" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#DFF7FF"/>
      <stop offset="35%" stop-color="#FFE4F4"/>
      <stop offset="68%" stop-color="#FFF7CE"/>
      <stop offset="100%" stop-color="#D7FBE8"/>
    </linearGradient>
    <linearGradient id="sloganBorder" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#38BDF8"/>
      <stop offset="35%" stop-color="#FF5CA8"/>
      <stop offset="70%" stop-color="#FBBF24"/>
      <stop offset="100%" stop-color="#34D399"/>
    </linearGradient>
  </defs>
  <style>
    @keyframes twinkle {{
      0%, 100% {{ opacity: 1; }}
      50% {{ opacity: 0.35; }}
    }}
    .sparkle {{ animation: twinkle 1.6s steps(2, end) infinite; }}
  </style>

  <!-- Stepped Pixel Ribbon Plaque -->
  <rect x="12" y="8" width="{w - 24}" height="{h - 16}" fill="#2D1B4E"/>
  <rect x="8" y="12" width="{w - 16}" height="{h - 24}" fill="#2D1B4E"/>
  <rect x="16" y="12" width="{w - 32}" height="{h - 24}" fill="url(#sloganBorder)"/>
  <rect x="12" y="16" width="{w - 24}" height="{h - 32}" fill="url(#sloganBorder)"/>
  <rect x="20" y="16" width="{w - 40}" height="{h - 32}" fill="url(#sloganBg)"/>

  <!-- Vibrant Dual Side Bars -->
  <rect x="20" y="16" width="10" height="{h - 32}" fill="#FF4D94"/>
  <rect x="30" y="16" width="6" height="{h - 32}" fill="#38BDF8"/>
  <rect x="{w - 30}" y="16" width="10" height="{h - 32}" fill="#34D399"/>
  <rect x="{w - 36}" y="16" width="6" height="{h - 32}" fill="#FFD54F"/>

  {render_sparkle(50, 28, 3, "#FF4D94", 0.0)}
  {render_sparkle(w - 66, 28, 3, "#0EA5E9", 0.7)}

  <text x="440" y="36" text-anchor="middle" font-family="'Courier New', Consolas, monospace" font-size="15.5" font-weight="900" letter-spacing="1.4" fill="#2D1B4E">✦  WORK RELENTLESSLY UNTIL SUCCESS BECOMES INEVITABLE  ✦</text>
  <text x="440" y="54" text-anchor="middle" font-family="'Courier New', Consolas, monospace" font-size="11" font-weight="800" letter-spacing="1.2" fill="#D81B60">[ SPELL CARD: UNSTOPPABLE GRIND · CONTINUOUS EFFECT ]</text>
</svg>
"""
    (OUT_DIR / "slogan-banner.svg").write_text(svg, encoding="utf-8")


# ---------------------------------------------------------------------------
# 3. DUELIST MONSTER CARD (320 x 470) — Real GitHub Avatar in 16-bit Pixel Art
# ---------------------------------------------------------------------------
def build_duelist_card(avatar_b64: str) -> None:
    w, h = 320, 470

    stars = "\n".join(render_level_star(88 + i * 26, 66, px=2, delay=i * 0.15) for i in range(8))

    # Attribute orb (LIGHT / STAR in Gold-Cyan)
    attr_grid = [
        "..OOOO..",
        ".OYYYYO.",
        "OYCWWCYO",
        "OYWWWWYO",
        "OYWWWWYO",
        "OYCWWCYO",
        ".OYYYYO.",
        "..OOOO..",
    ]
    attr_cmap = {"O": "#2D1B4E", "Y": "#FFD54F", "W": "#FFFDE7", "C": "#67E8F9"}

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" shape-rendering="crispEdges">
  <defs>
    <linearGradient id="cardFrame" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#FF85C0"/>
      <stop offset="35%" stop-color="#D8B4FE"/>
      <stop offset="70%" stop-color="#7DD3FC"/>
      <stop offset="100%" stop-color="#6EE7B7"/>
    </linearGradient>
    <linearGradient id="cardSheen" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0"/>
      <stop offset="50%" stop-color="#FFFFFF" stop-opacity="0.34"/>
      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="artClip">
      <rect x="30" y="84" width="260" height="216"/>
    </clipPath>
  </defs>
  <style>
    @keyframes twinkle {{
      0%, 100% {{ opacity: 1; }}
      50% {{ opacity: 0.45; }}
    }}
    @keyframes holoSweep {{
      0% {{ transform: translateX(-340px); }}
      100% {{ transform: translateX(360px); }}
    }}
    .twinkle {{ animation: twinkle 2s steps(2, end) infinite; }}
    .sparkle {{ animation: twinkle 1.6s steps(2, end) infinite; }}
    .sweep {{ animation: holoSweep 4.8s linear infinite; }}
  </style>

  <!-- Outer Card Border (Iridescent Pink + Lavender + Sky Cyan + Mint with Gold Trim) -->
  <rect x="6" y="2" width="{w - 12}" height="{h - 4}" fill="#2D1B4E"/>
  <rect x="2" y="6" width="{w - 4}" height="{h - 12}" fill="#2D1B4E"/>
  <rect x="10" y="6" width="{w - 20}" height="{h - 12}" fill="#FFD54F"/>
  <rect x="6" y="10" width="{w - 12}" height="{h - 20}" fill="#FFD54F"/>
  <rect x="14" y="10" width="{w - 28}" height="{h - 20}" fill="url(#cardFrame)"/>
  <rect x="10" y="14" width="{w - 20}" height="{h - 28}" fill="url(#cardFrame)"/>

  <!-- Corner pixel glints -->
  <rect x="16" y="16" width="5" height="5" fill="#FFFDF7"/>
  <rect x="299" y="16" width="5" height="5" fill="#FFFDF7"/>
  <rect x="16" y="449" width="5" height="5" fill="#FFFDF7"/>
  <rect x="299" y="449" width="5" height="5" fill="#FFFDF7"/>

  <!-- Card Title Bar -->
  <rect x="22" y="22" width="276" height="32" fill="#2D1B4E"/>
  <rect x="24" y="24" width="272" height="28" fill="#FFFDF9"/>
  <rect x="24" y="24" width="272" height="4" fill="#FFD6EC"/>
  <text x="34" y="43" font-family="'Courier New', Consolas, monospace" font-size="16" font-weight="900" letter-spacing="0.8" fill="#2D1B4E">NGUYEN MINH HIEU</text>
  {render_pixel_grid(attr_grid, attr_cmap, 272, 26, 3)}

  <!-- Level Stars (Level 8) -->
  {stars}

  <!-- Artwork Window (Real GitHub Avatar Converted to Crisp Pixel Art!) -->
  <rect x="24" y="78" width="272" height="228" fill="#2D1B4E"/>
  <rect x="26" y="80" width="268" height="224" fill="#FFD54F"/>
  <rect x="30" y="84" width="260" height="216" fill="#2D1B4E"/>

  <g clip-path="url(#artClip)">
    <image href="data:image/png;base64,{avatar_b64}" x="30" y="84" width="260" height="216" preserveAspectRatio="xMidYMid slice" image-rendering="pixelated"/>

    <!-- Subtle Pixel Frame Corner Accents & Sparkles over Portrait -->
    <rect x="34" y="88" width="12" height="4" fill="#FFD54F"/>
    <rect x="34" y="88" width="4" height="12" fill="#FFD54F"/>
    <rect x="274" y="88" width="12" height="4" fill="#67E8F9"/>
    <rect x="282" y="88" width="4" height="12" fill="#67E8F9"/>
    <rect x="34" y="292" width="12" height="4" fill="#6EE7B7"/>
    <rect x="34" y="284" width="4" height="12" fill="#6EE7B7"/>
    <rect x="274" y="292" width="12" height="4" fill="#FF66B2"/>
    <rect x="282" y="284" width="4" height="12" fill="#FF66B2"/>

    {render_sparkle(46, 102, 3, "#FFD54F", 0.0)}
    {render_sparkle(256, 104, 3, "#67E8F9", 0.45)}
    {render_sparkle(44, 248, 2, "#FF66B2", 0.85)}
    {render_sparkle(258, 232, 2, "#6EE7B7", 1.2)}

    <!-- Secret Rare Holographic Sweep -->
    <rect class="sweep" x="0" y="84" width="88" height="216" fill="url(#cardSheen)"/>
  </g>

  <!-- Edition & Serial Line -->
  <text x="30" y="317" font-family="'Courier New', Consolas, monospace" font-size="9.5" font-weight="900" fill="#2D1B4E">1st Edition</text>
  <text x="290" y="317" text-anchor="end" font-family="'Courier New', Consolas, monospace" font-size="9.5" font-weight="900" fill="#2D1B4E">HIEU-VN26</text>

  <!-- Effect Description Box -->
  <rect x="22" y="323" width="276" height="121" fill="#2D1B4E"/>
  <rect x="24" y="325" width="272" height="117" fill="#FFFDF9"/>
  <rect x="24" y="325" width="272" height="4" fill="#7DD3FC"/>

  <text x="32" y="342" font-family="'Courier New', Consolas, monospace" font-size="11" font-weight="900" fill="#D81B60">[ DUELIST / IT BA / DA / EFFECT ]</text>
  <text x="32" y="358" font-family="'Courier New', Consolas, monospace" font-size="10.2" font-weight="700" fill="#2D1B4E">Transforms complex requirements &amp; raw</text>
  <text x="32" y="372" font-family="'Courier New', Consolas, monospace" font-size="10.2" font-weight="700" fill="#2D1B4E">data into clean systems, BI insights,</text>
  <text x="32" y="386" font-family="'Courier New', Consolas, monospace" font-size="10.2" font-weight="700" fill="#2D1B4E">&amp; web games. Immune to scope creep.</text>
  <text x="32" y="401" font-family="'Courier New', Consolas, monospace" font-size="9.8" font-weight="800" fill="#0284C7">★ Special Summon: @hieu-ngn</text>

  <!-- ATK / DEF Line -->
  <rect x="32" y="412" width="256" height="2" fill="#2D1B4E"/>
  <text x="286" y="432" text-anchor="end" font-family="'Courier New', Consolas, monospace" font-size="13" font-weight="900" fill="#2D1B4E">ATK/ 2800   DEF/ 2500</text>

  <!-- Bottom Copyright + Gold Eye of Anubis Stamp -->
  <text x="24" y="456" font-family="'Courier New', Consolas, monospace" font-size="8.5" font-weight="800" fill="#2D1B4E">264607849  ©2026 _ngn.hieuus_</text>
  <rect x="284" y="446" width="14" height="14" fill="#2D1B4E"/>
  <rect x="286" y="448" width="10" height="10" fill="#FFD54F"/>
  <rect x="288" y="450" width="6" height="6" fill="#67E8F9"/>
  <rect x="290" y="452" width="2" height="2" fill="#FF4D94"/>
</svg>
"""
    (OUT_DIR / "duelist-card.svg").write_text(svg, encoding="utf-8")


# ---------------------------------------------------------------------------
# 4. PIXEL DUEL DIVIDER (880 x 32) — Bright Rainbow-Pink Prism Line
# ---------------------------------------------------------------------------
def build_duel_divider() -> None:
    w, h = 880, 32
    palette = ["#38BDF8", "#C084FC", "#FF5CA8", "#FBBF24", "#34D399"]
    dots = []
    for idx, x in enumerate(range(28, 396, 16)):
        dots.append(f'<rect x="{x}" y="14" width="8" height="4" fill="{palette[idx % len(palette)]}"/>')
    for idx, x in enumerate(range(484, w - 28, 16)):
        dots.append(f'<rect x="{x}" y="14" width="8" height="4" fill="{palette[idx % len(palette)]}"/>')

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" shape-rendering="crispEdges">
  <rect x="20" y="14" width="380" height="4" fill="#E9D5FF"/>
  <rect x="480" y="14" width="380" height="4" fill="#E9D5FF"/>
  {''.join(dots)}
  <!-- Center Pixel Prism Emblem -->
  <rect x="434" y="4" width="12" height="24" fill="#2D1B4E"/>
  <rect x="428" y="10" width="24" height="12" fill="#2D1B4E"/>
  <rect x="436" y="6" width="8" height="20" fill="#FF4D94"/>
  <rect x="430" y="12" width="20" height="8" fill="#38BDF8"/>
  <rect x="436" y="12" width="8" height="8" fill="#FFD54F"/>
  <rect x="438" y="14" width="4" height="4" fill="#FFFDF7"/>
  {render_level_star(406, 16, px=1, delay=0.0)}
  {render_level_star(474, 16, px=1, delay=0.4)}
</svg>
"""
    (OUT_DIR / "duel-divider.svg").write_text(svg, encoding="utf-8")


# ---------------------------------------------------------------------------
# 5. SIGNATURE DECK — 4 VIBRANT MULTI-COLOR PIXEL PROJECT CARDS (880 x 230)
# ---------------------------------------------------------------------------
def build_deck_cards() -> None:
    w, h = 880, 230
    cards = [
        {
            "x": 12,
            "frame": "#FF9EC7",       # Bright Sakura Pink
            "art_bg": "#FFF0F7",
            "type_bg": "#FF3D8A",
            "title_col": "#C2185B",
            "card_type": "EFFECT · IT BA",
            "title1": "GAME TRUST &",
            "title2": "DISPUTE HUB",
            "desc1": "BABOK v3 · BPMN 2.0",
            "desc2": "UML · ERD · OpenAPI",
            "atk": "3000",
            "def": "2800",
            "icon": [
                "..OOOOO..",
                ".OYYYYYO.",
                "OYWWWWWYO",
                "OYWPPPWYO",
                "OYWPPPWYO",
                ".OYWYWYO.",
                "..OYWYO..",
                "...OOO...",
            ],
            "cmap": {"O": "#2D1B4E", "Y": "#FFD54F", "W": "#FFFDE7", "P": "#FF4D94"},
        },
        {
            "x": 230,
            "frame": "#C4B5FD",       # Bright Pastel Lavender
            "art_bg": "#F5F0FF",
            "type_bg": "#9333EA",
            "title_col": "#7E22CE",
            "card_type": "BOSS · WEB GAME",
            "title1": "YU-GI-OH!",
            "title2": "MILLENNIUM",
            "desc1": "React · TypeScript",
            "desc2": "Duel Arena & Packs",
            "atk": "2900",
            "def": "2500",
            "icon": [
                "...OOO...",
                "..OYYYO..",
                "OOOOOOOOO",
                "OYYYYYYYO",
                ".OYCPCYO.",
                "..OYPYO..",
                "...OYO...",
                "....O....",
            ],
            "cmap": {"O": "#2D1B4E", "Y": "#FFD54F", "P": "#FF4D94", "C": "#38BDF8"},
        },
        {
            "x": 448,
            "frame": "#6EE7B7",       # Fresh Bright Mint (Classic Spell Card feel!)
            "art_bg": "#ECFDF5",
            "type_bg": "#059669",
            "title_col": "#047857",
            "card_type": "SPELL · DATA",
            "title1": "RESTAURANT",
            "title2": "REVENUE DA",
            "desc1": "Python · Power BI",
            "desc2": "Jupyter · ML KPIs",
            "atk": "2700",
            "def": "2400",
            "icon": [
                "O......OO",
                "O.....OCC",
                "O..OO.OCC",
                "O..PP.OCC",
                "O.OPP.OCC",
                "OYYPP.OCC",
                "OYYPP.OCC",
                "OOOOOOOOO",
            ],
            "cmap": {"O": "#2D1B4E", "Y": "#FBBF24", "P": "#FF4D94", "C": "#38BDF8"},
        },
        {
            "x": 666,
            "frame": "#7DD3FC",       # Bright Sky Aqua (Fusion/Ritual feel!)
            "art_bg": "#F0F9FF",
            "type_bg": "#0284C7",
            "title_col": "#0369A1",
            "card_type": "FUSION · FULLSTACK",
            "title1": "AQUALIFE",
            "title2": "E-COMMERCE",
            "desc1": "Python · SQL · BI",
            "desc2": "Shop & Revenue App",
            "atk": "2600",
            "def": "2300",
            "icon": [
                ".........",
                "...OOOO..",
                "P.OCCCCO.",
                "POCCWWCCO",
                "POCWKKWCO",
                "POCCCCCCO",
                "P..OOOO..",
                ".........",
            ],
            "cmap": {"O": "#2D1B4E", "C": "#38BDF8", "P": "#FF66B2", "W": "#FFFFFF", "K": "#2D1B4E"},
        },
    ]

    card_svgs = []
    for idx, c in enumerate(cards):
        cx = c["x"]
        cw, ch = 202, 214
        icon_svg = render_pixel_grid(c["icon"], c["cmap"], cx + 74, 72, 6)
        card_svgs.append(f"""
  <g class="cardFloat" style="animation-delay:{idx * 0.25:.2f}s">
    <rect x="{cx + 2}" y="8" width="{cw - 4}" height="{ch - 4}" fill="#2D1B4E"/>
    <rect x="{cx}" y="10" width="{cw}" height="{ch - 8}" fill="#2D1B4E"/>
    <rect x="{cx + 4}" y="12" width="{cw - 8}" height="{ch - 12}" fill="#FFD54F"/>
    <rect x="{cx + 8}" y="16" width="{cw - 16}" height="{ch - 20}" fill="{c['frame']}"/>

    <!-- Header bar -->
    <rect x="{cx + 14}" y="22" width="{cw - 28}" height="20" fill="#2D1B4E"/>
    <rect x="{cx + 16}" y="24" width="{cw - 32}" height="16" fill="{c['type_bg']}"/>
    <text x="{cx + cw // 2}" y="35" text-anchor="middle" font-family="'Courier New', Consolas, monospace" font-size="9.5" font-weight="900" fill="#FFFDF7">{escape(c['card_type'])}</text>

    <!-- Art panel -->
    <rect x="{cx + 14}" y="48" width="{cw - 28}" height="82" fill="#2D1B4E"/>
    <rect x="{cx + 16}" y="50" width="{cw - 32}" height="78" fill="#FFFFFF"/>
    <rect x="{cx + 22}" y="56" width="{cw - 44}" height="66" fill="{c['art_bg']}"/>
    {icon_svg}

    <!-- Info box -->
    <rect x="{cx + 14}" y="136" width="{cw - 28}" height="74" fill="#2D1B4E"/>
    <rect x="{cx + 16}" y="138" width="{cw - 32}" height="70" fill="#FFFDF9"/>
    <text x="{cx + cw // 2}" y="153" text-anchor="middle" font-family="'Courier New', Consolas, monospace" font-size="11" font-weight="900" fill="{c['title_col']}">{escape(c['title1'])}</text>
    <text x="{cx + cw // 2}" y="166" text-anchor="middle" font-family="'Courier New', Consolas, monospace" font-size="11" font-weight="900" fill="{c['title_col']}">{escape(c['title2'])}</text>
    <text x="{cx + cw // 2}" y="180" text-anchor="middle" font-family="'Courier New', Consolas, monospace" font-size="9.2" font-weight="700" fill="#2D1B4E">{escape(c['desc1'])}</text>
    <text x="{cx + cw // 2}" y="191" text-anchor="middle" font-family="'Courier New', Consolas, monospace" font-size="9.2" font-weight="700" fill="#2D1B4E">{escape(c['desc2'])}</text>
    <text x="{cx + cw // 2}" y="204" text-anchor="middle" font-family="'Courier New', Consolas, monospace" font-size="9" font-weight="900" fill="{c['type_bg']}">ATK/{escape(c['atk'])}  DEF/{escape(c['def'])}</text>
  </g>""")

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" shape-rendering="crispEdges">
  <style>
    @keyframes floatCard {{
      0%, 100% {{ transform: translateY(0px); }}
      50% {{ transform: translateY(-4px); }}
    }}
    .cardFloat {{ animation: floatCard 3.2s ease-in-out infinite; }}
  </style>
  {''.join(card_svgs)}
</svg>
"""
    (OUT_DIR / "deck-cards.svg").write_text(svg, encoding="utf-8")


# ---------------------------------------------------------------------------
# 6. PIXEL FOOTER WAVE (960 x 116) — Candy Rainbow Pixel Wave
# ---------------------------------------------------------------------------
def build_footer_banner() -> None:
    w, h = 960, 116
    top_colors = ["#38BDF8", "#A855F7", "#FF4D94", "#FBBF24", "#34D399"]
    step_y = [22, 16, 12, 16, 22, 28, 22, 16]
    seg_w = 24
    wave_rects = []
    for i in range(w // seg_w):
        sy = step_y[i % len(step_y)]
        x = i * seg_w
        c_top = top_colors[i % len(top_colors)]
        wave_rects.append(f'<rect x="{x}" y="{sy - 4}" width="{seg_w}" height="6" fill="{c_top}"/>')
        wave_rects.append(f'<rect x="{x}" y="{sy}" width="{seg_w}" height="{h - sy}" fill="url(#footGrad)"/>')

    title_svg = render_pixel_text(
        "IT'S TIME TO DUEL & BUILD!",
        x=0,
        y=40,
        px=3,
        fill="#FF2E88",
        shadow="#2D1B4E",
        glow_shadow="#38BDF8",
        highlight="#FFFDF7",
        spacing=1,
        center_at=480,
    )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" shape-rendering="crispEdges">
  <defs>
    <linearGradient id="footGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#DDF6FF"/>
      <stop offset="35%" stop-color="#FFE0F2"/>
      <stop offset="70%" stop-color="#FFF5C8"/>
      <stop offset="100%" stop-color="#D7FBE8"/>
    </linearGradient>
  </defs>
  <style>
    @keyframes twinkle {{
      0%, 100% {{ opacity: 1; }}
      50% {{ opacity: 0.35; }}
    }}
    .sparkle {{ animation: twinkle 1.7s steps(2, end) infinite; }}
  </style>

  {''.join(wave_rects)}
  <rect x="0" y="{h - 6}" width="{w}" height="6" fill="#2D1B4E"/>

  {title_svg}

  <text x="480" y="90" text-anchor="middle" font-family="'Courier New', Consolas, monospace" font-size="12" font-weight="800" letter-spacing="1.2" fill="#2D1B4E">Crafted with ♥ &amp; Starlight Pixel Magic by Nguyen Minh Hieu (@hieu-ngn)</text>

  {render_heart(104, 48, 3, "#FF4D94")}
  {render_heart(834, 48, 3, "#38BDF8")}
  {render_sparkle(154, 42, 3, "#FBBF24", 0.2)}
  {render_sparkle(786, 42, 3, "#34D399", 0.8)}
  {render_sparkle(210, 74, 2, "#A855F7", 0.5)}
  {render_sparkle(740, 74, 2, "#FF4D94", 1.0)}
</svg>
"""
    (OUT_DIR / "footer-wave.svg").write_text(svg, encoding="utf-8")


if __name__ == "__main__":
    avatar_b64 = build_pixelated_avatar_b64()
    build_hero_banner()
    build_slogan_banner()
    build_duelist_card(avatar_b64)
    build_duel_divider()
    build_deck_cards()
    build_footer_banner()
    for svg_file in sorted(OUT_DIR.glob("*.svg")):
        ET.parse(svg_file)
        print(f"OK (valid XML): {svg_file.name} ({svg_file.stat().st_size:,} bytes)")
    print("Generated all bright multi-color pixel-art Yu-Gi-Oh! assets in", OUT_DIR)
