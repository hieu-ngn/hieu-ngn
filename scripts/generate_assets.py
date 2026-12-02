#!/usr/bin/env python3
"""
Generate bespoke bright-pink pixel-art Yu-Gi-Oh! animated SVG assets
for Nguyen Minh Hieu's (@hieu-ngn) GitHub Profile README.

All assets use crisp pixel-grid rendering (`shape-rendering="crispEdges"`),
zero external font dependencies for pixel titles (drawn via bitmap font),
and pure CSS/SVG animations supported natively on GitHub READMEs.
"""

from html import escape
from pathlib import Path
import xml.etree.ElementTree as ET

OUT_DIR = Path(__file__).resolve().parent.parent / "assets"
OUT_DIR.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------------------
# Color Palette — Sakura Duelist (Bright Pink / Pastel / Millennium Gold)
# ---------------------------------------------------------------------------
PALETTE = {
    "bg_cream": "#FFF4F9",
    "bg_blush": "#FFE0EF",
    "bg_pink": "#FFC2E2",
    "bg_rose": "#FF94C8",
    "hot_pink": "#FF3D9A",
    "deep_pink": "#D81B60",
    "berry": "#4A154B",
    "dark_berry": "#2E0C31",
    "gold_light": "#FFF59D",
    "gold": "#FFD54F",
    "gold_dark": "#F59E0B",
    "lavender": "#E9D5FF",
    "lilac": "#C084FC",
    "cyan": "#67E8F9",
    "mint": "#6EE7B7",
    "white": "#FFFFFF",
    "skin": "#FFE0CC",
    "skin_shade": "#F3BEA0",
    "hair": "#3B1E47",
    "hair_hi": "#6B3880",
}

# ---------------------------------------------------------------------------
# 5x7 Pixel Bitmap Font (for crisp pixel-art titles without external fonts)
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
    "J": ["00111", "00010", "00010", "00010", "10010", "10010", "01100"],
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
    highlight: str | None = None,
    spacing: int = 1,
    center_at: int | None = None,
) -> str:
    """Render crisp SVG <rect> bitmap text with optional drop shadow & top highlight."""
    if center_at is not None:
        w = pixel_text_width(text, px, spacing)
        x = int(center_at - w / 2)

    parts: list[str] = []
    cur_x = x
    for ch in text.upper():
        glyph = FONT_5X7.get(ch, FONT_5X7[" "])
        gw = len(glyph[0])
        for r, row in enumerate(glyph):
            for c, bit in enumerate(row):
                if bit == "1":
                    rx = cur_x + c * px
                    ry = y + r * px
                    if shadow:
                        parts.append(
                            f'<rect x="{rx + px}" y="{ry + px}" width="{px}" height="{px}" fill="{shadow}"/>'
                        )
                    parts.append(
                        f'<rect x="{rx}" y="{ry}" width="{px}" height="{px}" fill="{fill}"/>'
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
    """Render a 2D ASCII pixel-art sprite as crisp SVG rects."""
    rects = []
    for r, row in enumerate(grid):
        c = 0
        while c < len(row):
            ch = row[c]
            if ch in cmap:
                # Merge horizontal runs for smaller, cleaner SVG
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
    """Render a classic Yu-Gi-Oh! pixel level orb with golden star inside."""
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
        "O": "#6B123B",
        "R": "#FF4D8D",
        "Y": "#FFD54F",
        "W": "#FFFDE7",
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


def render_heart(x: int, y: int, px: int = 2, fill: str = "#FF3D9A") -> str:
    grid = [
        ".OO.OO.",
        "OHOOHHO",
        "OHHHHHO",
        ".OHHHO.",
        "..OHO..",
        "...O...",
    ]
    cmap = {"O": "#4A154B", "H": fill}
    return render_pixel_grid(grid, cmap, x, y, px)


def render_pixel_frame(w: int, h: int, bg_url: str, border: str = "#4A154B", inner: str = "#FF7EB6") -> str:
    """Create a stepped retro pixel-corner frame."""
    return f"""
  <!-- Outer pixel shadow & stepped corners -->
  <rect x="8" y="4" width="{w - 16}" height="{h - 8}" fill="{border}"/>
  <rect x="4" y="8" width="{w - 8}" height="{h - 16}" fill="{border}"/>
  <rect x="12" y="8" width="{w - 24}" height="{h - 16}" fill="{inner}"/>
  <rect x="8" y="12" width="{w - 16}" height="{h - 24}" fill="{inner}"/>
  <rect x="16" y="12" width="{w - 32}" height="{h - 24}" fill="url(#{bg_url})"/>
  <rect x="12" y="16" width="{w - 24}" height="{h - 32}" fill="url(#{bg_url})"/>
  <!-- Corner pixel gems -->
  <rect x="14" y="14" width="6" height="6" fill="#FFD54F"/>
  <rect x="14" y="14" width="3" height="3" fill="#FFFDE7"/>
  <rect x="{w - 20}" y="14" width="6" height="6" fill="#FFD54F"/>
  <rect x="{w - 20}" y="14" width="3" height="3" fill="#FFFDE7"/>
  <rect x="14" y="{h - 20}" width="6" height="6" fill="#FFD54F"/>
  <rect x="14" y="{h - 20}" width="3" height="3" fill="#FFFDE7"/>
  <rect x="{w - 20}" y="{h - 20}" width="6" height="6" fill="#FFD54F"/>
  <rect x="{w - 20}" y="{h - 20}" width="3" height="3" fill="#FFFDE7"/>
"""


# ---------------------------------------------------------------------------
# 1. HERO BANNER (960 x 320) — Sakura Millennium Pixel Arena
# ---------------------------------------------------------------------------
def build_hero_banner() -> None:
    w, h = 960, 320

    # Pixel Millennium Puzzle (Pink-Gold Edition, 19x19)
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
        "..OYYYOOPPPPOYYYO..",
        "...OYYOPWPPPOYYO...",
        "....OYOOPPPPOYO....",
        ".....OYYOOOYOO.....",
        "......OYYYYYO......",
        ".......OYYYO.......",
        "........OYO........",
        ".........O.........",
    ]
    puzzle_cmap = {
        "O": "#4A154B",
        "Y": "#FFD54F",
        "W": "#FFFDE7",
        "G": "#F59E0B",
        "P": "#FF3D9A",
    }

    # Floating Cute Pixel Pink Kuriboh / Winged Star Sprite (16x15)
    mascot_grid = [
        "....OO....OO....",
        "...OPOO..OOPO...",
        "..OPPPPOOPPPO...",
        "..OPWWPPPPWWPO..",
        ".OOPPPPPPPPPPOO.",
        "OYYOPPPPPPPPOYYO",
        "OYYOPPKPPKKPOYYO",
        ".O.OPPYPPYYPO.O.",
        "...OPPKPPKKPO...",
        "...OPPPWWPPPO...",
        "....OPPPPPPO....",
        "....OOOPPPPO....",
        ".....OO..OO.....",
    ]
    mascot_cmap = {
        "O": "#4A154B",
        "P": "#FF85C0",
        "W": "#FFF0F6",
        "Y": "#FFD54F",
        "K": "#2E0C31",
    }

    # Floating Mini Pixel Card (13x17)
    mini_card_grid = [
        "OOOOOOOOOOOOO",
        "OPPPPPPPPPPP0".replace("0", "O"),
        "OPYYYYYYYYYPO",
        "OPPPPPPPPPPP0".replace("0", "O"),
        "OPCCCCCCCCCP0".replace("0", "O"),
        "OPCCWWWWWCCPO",
        "OPCCWPPPWCCPO",
        "OPCCWPYPWCCPO",
        "OPCCWPPPWCCPO",
        "OPCCWWWWWCCPO",
        "OPCCCCCCCCCP0".replace("0", "O"),
        "OPPPPPPPPPPP0".replace("0", "O"),
        "OPWWWWWWWWWPO",
        "OPWPPPPPWWWP0".replace("0", "O"),
        "OPWWWWWWWWWPO",
        "OPPPPPPPPPPP0".replace("0", "O"),
        "OOOOOOOOOOOOO",
    ]
    mini_card_cmap = {
        "O": "#4A154B",
        "P": "#FF66B2",
        "Y": "#FFD54F",
        "C": "#67E8F9",
        "W": "#FFF4F9",
    }

    # Pixel Cloud
    cloud_grid = [
        "....OOOOOO......",
        "..OOWWWWWWO.....",
        ".OWWWWWWWWWO....",
        "OWWWWWWWWWWWOO..",
        "OWWWWWWWWWWWWWO.",
        "OPPPPPPPPPPPPPO.",
        ".OOOOOOOOOOOOO..",
    ]
    cloud_cmap = {"O": "#F9A8D4", "W": "#FFFFFF", "P": "#FFE4F2"}

    # Pixel Sakura Petal
    petal_grid = [
        ".PP.",
        "PWWP",
        ".PP.",
    ]
    petal_cmap = {"P": "#FF66B2", "W": "#FFD6E8"}

    # Stars row (8 Yu-Gi-Oh Level Stars)
    stars_svg = "\n".join(
        render_level_star(354 + i * 36, 152, px=2, delay=i * 0.18) for i in range(8)
    )

    # Pixel equalizer / LP gauge bars at bottom
    eq_bars = []
    heights = [8, 14, 18, 10, 22, 16, 12, 20, 14, 10, 18, 24, 16, 12, 8]
    for idx, bh in enumerate(heights):
        bx = 398 + idx * 11
        color = "#FF3D9A" if idx % 3 == 0 else ("#FF85C0" if idx % 3 == 1 else "#FFD54F")
        eq_bars.append(
            f'<rect class="eq" style="animation-delay:{idx * 0.09:.2f}s" x="{bx}" y="{274 - bh}" width="7" height="{bh}" fill="{color}"/>'
        )

    # Pixel dither checkerboard band along bottom sky
    dither_rects = []
    for col in range(16, w - 16, 12):
        dither_rects.append(f'<rect x="{col}" y="220" width="6" height="6" fill="#FF94C8" opacity="0.35"/>')
        dither_rects.append(f'<rect x="{col + 6}" y="226" width="6" height="6" fill="#FF94C8" opacity="0.45"/>')

    # Pixel title: NGUYEN MINH HIEU
    title_svg = render_pixel_text(
        "NGUYEN MINH HIEU",
        x=0,
        y=62,
        px=5,
        fill="#FF2E88",
        shadow="#4A154B",
        highlight="#FFF0F6",
        spacing=1,
        center_at=480,
    )

    # Sub-handle pill text
    handle_svg = render_pixel_text(
        "@HIEU-NGN",
        x=0,
        y=236,
        px=2,
        fill="#4A154B",
        spacing=1,
        center_at=135,
    )

    lp_svg = render_pixel_text(
        "LP 8000",
        x=0,
        y=236,
        px=2,
        fill="#D81B60",
        spacing=1,
        center_at=826,
    )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" shape-rendering="crispEdges">
  <defs>
    <linearGradient id="skyGrad" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#FFF5FA"/>
      <stop offset="52%" stop-color="#FFE0F0"/>
      <stop offset="100%" stop-color="#FFC2E2"/>
    </linearGradient>
    <linearGradient id="holoSheen" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0"/>
      <stop offset="50%" stop-color="#FFFFFF" stop-opacity="0.38"/>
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
    <!-- Subtle pixel duel grid lines -->
    <g opacity="0.22" stroke="#FF66B2" stroke-width="2">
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

    <!-- Pastel pixel clouds -->
    <g class="float2">
      {render_pixel_grid(cloud_grid, cloud_cmap, 148, 28, 3)}
      {render_pixel_grid(cloud_grid, cloud_cmap, 725, 32, 3)}
    </g>

    <!-- Pixel dither horizon -->
    {''.join(dither_rects)}
    <rect x="16" y="232" width="{w - 32}" height="72" fill="#FFD1E8" opacity="0.65"/>
    <rect x="16" y="230" width="{w - 32}" height="4" fill="#FF7EB6"/>

    <!-- Left: Floating Pink-Gold Millennium Puzzle -->
    <g class="float1">
      {render_pixel_grid(puzzle_grid, puzzle_cmap, 56, 72, 5)}
    </g>

    <!-- Right: Floating Mini Holo Card + Cute Pink Kuriboh -->
    <g class="float2">
      {render_pixel_grid(mini_card_grid, mini_card_cmap, 790, 56, 4)}
    </g>
    <g class="float1">
      {render_pixel_grid(mascot_grid, mascot_cmap, 838, 128, 4)}
    </g>

    <!-- Top Badge Pill -->
    <rect x="358" y="26" width="244" height="24" fill="#4A154B"/>
    <rect x="360" y="28" width="240" height="20" fill="#FF3D9A"/>
    <rect x="360" y="28" width="240" height="4" fill="#FF85C0"/>
    <text x="480" y="42" text-anchor="middle" font-family="'Courier New', Consolas, monospace" font-size="12" font-weight="900" letter-spacing="2" fill="#FFFDE7">★ SAKURA DUELIST PORTFOLIO ★</text>

    <!-- Main Pixel Art Name -->
    {title_svg}

    <!-- Subtitle Ribbon -->
    <rect x="210" y="108" width="540" height="26" fill="#4A154B"/>
    <rect x="212" y="110" width="536" height="22" fill="#FFF4F9"/>
    <text x="480" y="125" text-anchor="middle" font-family="'Courier New', Consolas, monospace" font-size="13.5" font-weight="800" letter-spacing="1" fill="#880E4F">IT Business Analyst  •  Data Analyst  •  Web &amp; Game Builder</text>

    <!-- 8 Twinkling Yu-Gi-Oh! Level Stars -->
    {stars_svg}

    <!-- Quote Mini Pill -->
    <rect x="242" y="176" width="476" height="28" fill="#4A154B"/>
    <rect x="244" y="178" width="472" height="24" fill="#FFECF5"/>
    <rect x="244" y="178" width="8" height="24" fill="#FF3D9A"/>
    <rect x="708" y="178" width="8" height="24" fill="#FF3D9A"/>
    <text x="480" y="194" text-anchor="middle" font-family="'Courier New', Consolas, monospace" font-size="12" font-weight="800" fill="#4A154B">「 Turning Requirements &amp; Data into Winning Combos 」</text>

    <!-- Bottom HUD Bar -->
    <!-- Left Handle Badge -->
    <rect x="44" y="226" width="182" height="36" fill="#4A154B"/>
    <rect x="46" y="228" width="178" height="32" fill="#FFF4F9"/>
    <rect x="46" y="228" width="178" height="4" fill="#FFD6E8"/>
    {handle_svg}
    {render_heart(54, 236, px=2, fill="#FF3D9A")}

    <!-- Center Pixel Equalizer & Duel Status -->
    <rect x="384" y="238" width="192" height="42" fill="#4A154B"/>
    <rect x="386" y="240" width="188" height="38" fill="#FFF4F9"/>
    {''.join(eq_bars)}

    <!-- Right LP Gauge -->
    <rect x="734" y="226" width="182" height="36" fill="#4A154B"/>
    <rect x="736" y="228" width="178" height="32" fill="#FFF4F9"/>
    {lp_svg}
    <!-- LP Green/Pink Bar -->
    <rect x="748" y="252" width="154" height="6" fill="#4A154B"/>
    <rect x="750" y="254" width="146" height="2" fill="#FF3D9A"/>
    <rect x="750" y="254" width="110" height="2" fill="#6EE7B7"/>

    <!-- Twinkling Pixel Sparkles & Sakura Petals -->
    {render_sparkle(164, 88, 3, "#FFD54F", 0.1)}
    {render_sparkle(208, 162, 2, "#FF3D9A", 0.5)}
    {render_sparkle(752, 92, 3, "#67E8F9", 0.3)}
    {render_sparkle(740, 178, 2, "#FFD54F", 0.9)}
    {render_sparkle(288, 34, 2, "#FF3D9A", 0.7)}
    {render_sparkle(660, 36, 2, "#FFD54F", 1.1)}
    {render_pixel_grid(petal_grid, petal_cmap, 260, 248, 3)}
    {render_pixel_grid(petal_grid, petal_cmap, 672, 254, 3)}
    {render_pixel_grid(petal_grid, petal_cmap, 316, 274, 2)}
    {render_pixel_grid(petal_grid, petal_cmap, 622, 242, 2)}

    <!-- Secret Rare Diagonal Holo Sheen -->
    <rect class="sheen" x="0" y="0" width="140" height="{h}" fill="url(#holoSheen)"/>
  </g>
</svg>
"""
    (OUT_DIR / "hero-banner.svg").write_text(svg, encoding="utf-8")


# ---------------------------------------------------------------------------
# 2. SLOGAN BANNER (880 x 78) — Glowing English Slogan Ribbon
# ---------------------------------------------------------------------------
def build_slogan_banner() -> None:
    w, h = 880, 78
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" shape-rendering="crispEdges">
  <defs>
    <linearGradient id="sloganBg" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#FFE0F0"/>
      <stop offset="50%" stop-color="#FFF5FA"/>
      <stop offset="100%" stop-color="#FFE0F0"/>
    </linearGradient>
  </defs>
  <style>
    @keyframes twinkle {{
      0%, 100% {{ opacity: 1; }}
      50% {{ opacity: 0.35; }}
    }}
    .sparkle {{ animation: twinkle 1.6s steps(2, end) infinite; }}
  </style>

  <!-- Pixel Ribbon Plaque -->
  <rect x="12" y="8" width="{w - 24}" height="{h - 16}" fill="#4A154B"/>
  <rect x="8" y="12" width="{w - 16}" height="{h - 24}" fill="#4A154B"/>
  <rect x="16" y="12" width="{w - 32}" height="{h - 24}" fill="#FF66B2"/>
  <rect x="12" y="16" width="{w - 24}" height="{h - 32}" fill="#FF66B2"/>
  <rect x="20" y="16" width="{w - 40}" height="{h - 32}" fill="url(#sloganBg)"/>

  <!-- Side gold accents -->
  <rect x="20" y="16" width="12" height="{h - 32}" fill="#FFD54F"/>
  <rect x="{w - 32}" y="16" width="12" height="{h - 32}" fill="#FFD54F"/>

  {render_sparkle(48, 28, 3, "#FF3D9A", 0.0)}
  {render_sparkle(w - 64, 28, 3, "#FF3D9A", 0.7)}

  <text x="440" y="36" text-anchor="middle" font-family="'Courier New', Consolas, monospace" font-size="15.5" font-weight="900" letter-spacing="1.4" fill="#C2185B">✦  WORK RELENTLESSLY UNTIL SUCCESS BECOMES INEVITABLE  ✦</text>
  <text x="440" y="54" text-anchor="middle" font-family="'Courier New', Consolas, monospace" font-size="11" font-weight="700" letter-spacing="1.2" fill="#7B1FA2">[ SPELL CARD: UNSTOPPABLE GRIND · CONTINUOUS EFFECT ]</text>
</svg>
"""
    (OUT_DIR / "slogan-banner.svg").write_text(svg, encoding="utf-8")


# ---------------------------------------------------------------------------
# 3. DUELIST MONSTER CARD (320 x 470) — Pixel Pink Yu-Gi-Oh! Card Avatar
# ---------------------------------------------------------------------------
def build_duelist_card() -> None:
    w, h = 320, 470

    # 24x24 Cute 16-bit Pixel Art Duelist Character (Hieu) with pink jacket, glasses, holding glowing card!
    duelist_grid = [
        "........................",
        "........OOOOOOOO........",
        "......OOHHHHHHHHOO......",
        ".....OHHhhHHHHHHhHO.....",
        "....OHHHHHHHHHHHHHHO....",
        "....OHHHSSSSSSSSHHHO....",
        "....OHHSSSSSSSSSSHHO....",
        "....OHSGGGGSSGGGGSHO....",
        "....OHSGWWGSSGWWGSHO....",
        "....OHSGBBGSSGBBGSHO....",
        "....OHSGGGGSSGGGGSHO....",
        "....OHSPSSSSSSSSPSHO....",
        ".....OSSSsPPssSSSSO.....",
        "......OOSSSSSSSSOO......",
        ".......OOSssssSOO.......",
        ".....OOPPPPWWPPPPOO.....",
        "....OPPPPPPWWPPPPPP0....".replace("0", "O"),
        "...OPPPYPPPWWPPPYPPPO...",
        "...OPPPPPPWWWWPPPPPPO...",
        "..OSSPPPPWWWWWWPPPPCCO..",
        "..OSSOPPPWWWWWWPPOCYYCO.",
        "...OO.OPPPPPPPPPOCYWWYCO",
        "......OPPPPPPPPPOCYPPYCO",
        "......OOOOOOOOOOO.OOOOO.",
    ]
    duelist_cmap = {
        "O": "#2E0C31",
        "H": "#3B1E47",
        "h": "#6D3B82",
        "S": "#FFE0CC",
        "s": "#F1B999",
        "G": "#4A154B",
        "W": "#FFFFFF",
        "B": "#1F122B",
        "P": "#FF5CA8",
        "Y": "#FFD54F",
        "C": "#67E8F9",
    }

    stars = "\n".join(render_level_star(90 + i * 26, 66, px=2, delay=i * 0.15) for i in range(8))

    # Attribute orb (LIGHT / STAR)
    attr_grid = [
        "..OOOO..",
        ".OYYYYO.",
        "OYYWWYYO",
        "OYWWWWYO",
        "OYWWWWYO",
        "OYYWWYYO",
        ".OYYYYO.",
        "..OOOO..",
    ]
    attr_cmap = {"O": "#4A154B", "Y": "#FFD54F", "W": "#FFFDE7"}

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" shape-rendering="crispEdges">
  <defs>
    <linearGradient id="cardFrame" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#FFB3D9"/>
      <stop offset="50%" stop-color="#FF7EB6"/>
      <stop offset="100%" stop-color="#FF5CA8"/>
    </linearGradient>
    <linearGradient id="artSky" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#FFF0F8"/>
      <stop offset="55%" stop-color="#FFD6EC"/>
      <stop offset="100%" stop-color="#F5A6D3"/>
    </linearGradient>
    <linearGradient id="cardSheen" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0"/>
      <stop offset="50%" stop-color="#FFFFFF" stop-opacity="0.35"/>
      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="artClip">
      <rect x="30" y="84" width="260" height="214"/>
    </clipPath>
  </defs>
  <style>
    @keyframes twinkle {{
      0%, 100% {{ opacity: 1; }}
      50% {{ opacity: 0.45; }}
    }}
    @keyframes bob {{
      0%, 100% {{ transform: translateY(0px); }}
      50% {{ transform: translateY(-4px); }}
    }}
    @keyframes holoSweep {{
      0% {{ transform: translateX(-340px); }}
      100% {{ transform: translateX(360px); }}
    }}
    .twinkle {{ animation: twinkle 2s steps(2, end) infinite; }}
    .sparkle {{ animation: twinkle 1.6s steps(2, end) infinite; }}
    .bob {{ animation: bob 2.8s ease-in-out infinite; }}
    .sweep {{ animation: holoSweep 4.8s linear infinite; }}
  </style>

  <!-- Outer Card Border (Classic Yu-Gi-Oh! proportions in pixel pink) -->
  <rect x="6" y="2" width="{w - 12}" height="{h - 4}" fill="#4A154B"/>
  <rect x="2" y="6" width="{w - 4}" height="{h - 12}" fill="#4A154B"/>
  <rect x="10" y="6" width="{w - 20}" height="{h - 12}" fill="#FFD54F"/>
  <rect x="6" y="10" width="{w - 12}" height="{h - 20}" fill="#FFD54F"/>
  <rect x="14" y="10" width="{w - 28}" height="{h - 20}" fill="url(#cardFrame)"/>
  <rect x="10" y="14" width="{w - 20}" height="{h - 28}" fill="url(#cardFrame)"/>

  <!-- Inner pixel texture dots on card frame -->
  <rect x="18" y="18" width="4" height="4" fill="#FFF0F6" opacity="0.6"/>
  <rect x="298" y="18" width="4" height="4" fill="#FFF0F6" opacity="0.6"/>
  <rect x="18" y="448" width="4" height="4" fill="#FFF0F6" opacity="0.6"/>
  <rect x="298" y="448" width="4" height="4" fill="#FFF0F6" opacity="0.6"/>

  <!-- Card Title Bar -->
  <rect x="22" y="22" width="276" height="32" fill="#4A154B"/>
  <rect x="24" y="24" width="272" height="28" fill="#FFF4F9"/>
  <rect x="24" y="24" width="272" height="4" fill="#FFD6E8"/>
  <text x="34" y="43" font-family="'Courier New', Consolas, monospace" font-size="16" font-weight="900" letter-spacing="0.8" fill="#4A154B">NGUYEN MINH HIEU</text>
  {render_pixel_grid(attr_grid, attr_cmap, 272, 26, 3)}

  <!-- Level Stars (Level 8!) -->
  {stars}

  <!-- Artwork Window -->
  <rect x="24" y="78" width="272" height="226" fill="#4A154B"/>
  <rect x="26" y="80" width="268" height="222" fill="#FFD54F"/>
  <rect x="30" y="84" width="260" height="214" fill="url(#artSky)"/>

  <g clip-path="url(#artClip)">
    <!-- Cyber-Sakura Pixel Grid Background inside Card Art -->
    <g opacity="0.3" stroke="#FF66B2" stroke-width="2">
      <line x1="30" y1="120" x2="290" y2="120"/>
      <line x1="30" y1="160" x2="290" y2="160"/>
      <line x1="30" y1="200" x2="290" y2="200"/>
      <line x1="30" y1="240" x2="290" y2="240"/>
      <line x1="82" y1="84" x2="82" y2="298"/>
      <line x1="134" y1="84" x2="134" y2="298"/>
      <line x1="186" y1="84" x2="186" y2="298"/>
      <line x1="238" y1="84" x2="238" y2="298"/>
    </g>

    <!-- Radiant Pixel Sun / Magic Circle behind character -->
    <rect x="96" y="106" width="128" height="128" fill="#FFFFFF" opacity="0.45"/>
    <rect x="110" y="120" width="100" height="100" fill="#FFE0F0" opacity="0.8"/>
    <rect x="108" y="118" width="104" height="4" fill="#FF66B2"/>
    <rect x="108" y="218" width="104" height="4" fill="#FF66B2"/>
    <rect x="108" y="118" width="4" height="104" fill="#FF66B2"/>
    <rect x="208" y="118" width="4" height="104" fill="#FF66B2"/>

    <!-- Character Sprite -->
    <g class="bob">
      {render_pixel_grid(duelist_grid, duelist_cmap, 64, 108, 8)}
    </g>

    <!-- Sparkles around Duelist -->
    {render_sparkle(48, 102, 3, "#FF3D9A", 0.0)}
    {render_sparkle(248, 106, 3, "#FFD54F", 0.4)}
    {render_sparkle(46, 236, 2, "#67E8F9", 0.8)}
    {render_sparkle(254, 214, 2, "#FF3D9A", 1.1)}
    {render_heart(246, 152, 2, "#FF3D9A")}

    <!-- Secret Rare Holo Sweep -->
    <rect class="sweep" x="0" y="84" width="90" height="214" fill="url(#cardSheen)"/>
  </g>

  <!-- Edition & Serial Line -->
  <text x="30" y="316" font-family="'Courier New', Consolas, monospace" font-size="9.5" font-weight="900" fill="#4A154B">1st Edition</text>
  <text x="290" y="316" text-anchor="end" font-family="'Courier New', Consolas, monospace" font-size="9.5" font-weight="900" fill="#4A154B">HIEU-VN26</text>

  <!-- Effect Description Box -->
  <rect x="22" y="322" width="276" height="122" fill="#4A154B"/>
  <rect x="24" y="324" width="272" height="118" fill="#FFF8FB"/>
  <rect x="24" y="324" width="272" height="4" fill="#FFD6E8"/>

  <text x="32" y="341" font-family="'Courier New', Consolas, monospace" font-size="11" font-weight="900" fill="#C2185B">[ DUELIST / IT BA / DA / EFFECT ]</text>
  <text x="32" y="358" font-family="'Courier New', Consolas, monospace" font-size="10.2" font-weight="700" fill="#4A154B">Transforms complex requirements &amp; raw</text>
  <text x="32" y="372" font-family="'Courier New', Consolas, monospace" font-size="10.2" font-weight="700" fill="#4A154B">data into clean systems, BI insights,</text>
  <text x="32" y="386" font-family="'Courier New', Consolas, monospace" font-size="10.2" font-weight="700" fill="#4A154B">&amp; web games. Immune to scope creep.</text>
  <text x="32" y="401" font-family="'Courier New', Consolas, monospace" font-size="9.8" font-weight="800" fill="#AD1457">★ Special Summon: @hieu-ngn</text>

  <!-- ATK / DEF Line -->
  <rect x="32" y="412" width="256" height="2" fill="#4A154B"/>
  <text x="286" y="432" text-anchor="end" font-family="'Courier New', Consolas, monospace" font-size="13" font-weight="900" fill="#4A154B">ATK/ 2800   DEF/ 2500</text>

  <!-- Bottom Copyright + Gold Eye of Anubis Stamp -->
  <text x="24" y="456" font-family="'Courier New', Consolas, monospace" font-size="8.5" font-weight="800" fill="#4A154B">264607849  ©2026 _ngn.hieuus_</text>
  <rect x="284" y="446" width="14" height="14" fill="#4A154B"/>
  <rect x="286" y="448" width="10" height="10" fill="#FFD54F"/>
  <rect x="288" y="450" width="6" height="6" fill="#FFFDE7"/>
  <rect x="290" y="452" width="2" height="2" fill="#FF3D9A"/>
</svg>
"""
    (OUT_DIR / "duelist-card.svg").write_text(svg, encoding="utf-8")


# ---------------------------------------------------------------------------
# 4. PIXEL DUEL DIVIDER (880 x 32)
# ---------------------------------------------------------------------------
def build_duel_divider() -> None:
    w, h = 880, 32
    dots = []
    for x in range(28, 396, 16):
        dots.append(f'<rect x="{x}" y="14" width="8" height="4" fill="#FF85C0"/>')
    for x in range(484, w - 28, 16):
        dots.append(f'<rect x="{x}" y="14" width="8" height="4" fill="#FF85C0"/>')

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" shape-rendering="crispEdges">
  <rect x="20" y="14" width="380" height="4" fill="#FFD6E8"/>
  <rect x="480" y="14" width="380" height="4" fill="#FFD6E8"/>
  {''.join(dots)}
  <!-- Center Pixel Diamond Emblem -->
  <rect x="434" y="4" width="12" height="24" fill="#4A154B"/>
  <rect x="428" y="10" width="24" height="12" fill="#4A154B"/>
  <rect x="436" y="6" width="8" height="20" fill="#FF3D9A"/>
  <rect x="430" y="12" width="20" height="8" fill="#FF3D9A"/>
  <rect x="436" y="12" width="8" height="8" fill="#FFD54F"/>
  <rect x="438" y="14" width="4" height="4" fill="#FFFDE7"/>
  <!-- Side Mini Stars -->
  {render_level_star(406, 16, px=1, delay=0.0)}
  {render_level_star(474, 16, px=1, delay=0.4)}
</svg>
"""
    (OUT_DIR / "duel-divider.svg").write_text(svg, encoding="utf-8")


# ---------------------------------------------------------------------------
# 5. SIGNATURE DECK — 4 PIXEL PROJECT CARDS (880 x 230)
# ---------------------------------------------------------------------------
def build_deck_cards() -> None:
    w, h = 880, 230
    cards = [
        {
            "x": 12,
            "frame": "#FF85C0",
            "type_bg": "#FF3D9A",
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
            "cmap": {"O": "#4A154B", "Y": "#FFD54F", "W": "#FFFDE7", "P": "#FF3D9A"},
        },
        {
            "x": 230,
            "frame": "#FF66B2",
            "type_bg": "#D81B60",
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
                ".OYYPYYO.",
                "..OYPYO..",
                "...OYO...",
                "....O....",
            ],
            "cmap": {"O": "#4A154B", "Y": "#FFD54F", "P": "#FF3D9A"},
        },
        {
            "x": 448,
            "frame": "#F48FB1",
            "type_bg": "#9C27B0",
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
            "cmap": {"O": "#4A154B", "Y": "#FFD54F", "P": "#FF3D9A", "C": "#67E8F9"},
        },
        {
            "x": 666,
            "frame": "#F8A5C2",
            "type_bg": "#E91E63",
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
                "O.OCCCCO.",
                "OOCCWWCCO",
                "OOCWKKWCO",
                "OOCCCCCCO",
                "O..OOOO..",
                ".........",
            ],
            "cmap": {"O": "#4A154B", "C": "#67E8F9", "W": "#FFFFFF", "K": "#2E0C31"},
        },
    ]

    card_svgs = []
    for idx, c in enumerate(cards):
        cx = c["x"]
        cw, ch = 202, 214
        icon_svg = render_pixel_grid(c["icon"], c["cmap"], cx + 74, 72, 6)
        card_svgs.append(f"""
  <g class="cardFloat" style="animation-delay:{idx * 0.25:.2f}s">
    <!-- Card outer pixel border -->
    <rect x="{cx + 2}" y="8" width="{cw - 4}" height="{ch - 4}" fill="#4A154B"/>
    <rect x="{cx}" y="10" width="{cw}" height="{ch - 8}" fill="#4A154B"/>
    <rect x="{cx + 4}" y="12" width="{cw - 8}" height="{ch - 12}" fill="#FFD54F"/>
    <rect x="{cx + 8}" y="16" width="{cw - 16}" height="{ch - 20}" fill="{c['frame']}"/>

    <!-- Header bar -->
    <rect x="{cx + 14}" y="22" width="{cw - 28}" height="20" fill="#4A154B"/>
    <rect x="{cx + 16}" y="24" width="{cw - 32}" height="16" fill="{c['type_bg']}"/>
    <text x="{cx + cw // 2}" y="35" text-anchor="middle" font-family="'Courier New', Consolas, monospace" font-size="9.5" font-weight="900" fill="#FFFDE7">{escape(c['card_type'])}</text>

    <!-- Art panel -->
    <rect x="{cx + 14}" y="48" width="{cw - 28}" height="82" fill="#4A154B"/>
    <rect x="{cx + 16}" y="50" width="{cw - 32}" height="78" fill="#FFF4F9"/>
    <rect x="{cx + 22}" y="56" width="{cw - 44}" height="66" fill="#FFE0F0"/>
    {icon_svg}

    <!-- Info box -->
    <rect x="{cx + 14}" y="136" width="{cw - 28}" height="74" fill="#4A154B"/>
    <rect x="{cx + 16}" y="138" width="{cw - 32}" height="70" fill="#FFF8FB"/>
    <text x="{cx + cw // 2}" y="153" text-anchor="middle" font-family="'Courier New', Consolas, monospace" font-size="11" font-weight="900" fill="#C2185B">{escape(c['title1'])}</text>
    <text x="{cx + cw // 2}" y="166" text-anchor="middle" font-family="'Courier New', Consolas, monospace" font-size="11" font-weight="900" fill="#C2185B">{escape(c['title2'])}</text>
    <text x="{cx + cw // 2}" y="180" text-anchor="middle" font-family="'Courier New', Consolas, monospace" font-size="9.2" font-weight="700" fill="#4A154B">{escape(c['desc1'])}</text>
    <text x="{cx + cw // 2}" y="191" text-anchor="middle" font-family="'Courier New', Consolas, monospace" font-size="9.2" font-weight="700" fill="#4A154B">{escape(c['desc2'])}</text>
    <text x="{cx + cw // 2}" y="204" text-anchor="middle" font-family="'Courier New', Consolas, monospace" font-size="9" font-weight="900" fill="#AD1457">ATK/{escape(c['atk'])}  DEF/{escape(c['def'])}</text>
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
# 6. PIXEL FOOTER BANNER (960 x 116)
# ---------------------------------------------------------------------------
def build_footer_banner() -> None:
    w, h = 960, 116
    # Stepped pixel wave across top of footer
    wave_rects = []
    step_y = [22, 16, 12, 16, 22, 28, 22, 16]
    seg_w = 24
    for i in range(w // seg_w):
        sy = step_y[i % len(step_y)]
        x = i * seg_w
        wave_rects.append(f'<rect x="{x}" y="{sy - 4}" width="{seg_w}" height="6" fill="#FF3D9A"/>')
        wave_rects.append(f'<rect x="{x}" y="{sy}" width="{seg_w}" height="{h - sy}" fill="#FFC2E2"/>')
        wave_rects.append(f'<rect x="{x}" y="{sy + 8}" width="{seg_w}" height="{h - sy - 8}" fill="#FFE0F0"/>')

    title_svg = render_pixel_text(
        "IT'S TIME TO DUEL & BUILD!",
        x=0,
        y=42,
        px=3,
        fill="#FF2E88",
        shadow="#4A154B",
        highlight="#FFF0F6",
        spacing=1,
        center_at=480,
    )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" shape-rendering="crispEdges">
  <style>
    @keyframes twinkle {{
      0%, 100% {{ opacity: 1; }}
      50% {{ opacity: 0.35; }}
    }}
    .sparkle {{ animation: twinkle 1.7s steps(2, end) infinite; }}
  </style>

  {''.join(wave_rects)}
  <rect x="0" y="{h - 6}" width="{w}" height="6" fill="#4A154B"/>

  {title_svg}

  <text x="480" y="90" text-anchor="middle" font-family="'Courier New', Consolas, monospace" font-size="12" font-weight="800" letter-spacing="1.2" fill="#4A154B">Crafted with ♥ &amp; Pink Pixel Magic by Nguyen Minh Hieu (@hieu-ngn)</text>

  {render_heart(104, 48, 3, "#FF3D9A")}
  {render_heart(834, 48, 3, "#FF3D9A")}
  {render_sparkle(154, 42, 3, "#FFD54F", 0.2)}
  {render_sparkle(786, 42, 3, "#FFD54F", 0.8)}
  {render_sparkle(210, 74, 2, "#FF3D9A", 0.5)}
  {render_sparkle(740, 74, 2, "#FF3D9A", 1.0)}
</svg>
"""
    (OUT_DIR / "footer-wave.svg").write_text(svg, encoding="utf-8")


if __name__ == "__main__":
    build_hero_banner()
    build_slogan_banner()
    build_duelist_card()
    build_duel_divider()
    build_deck_cards()
    build_footer_banner()
    for svg_file in sorted(OUT_DIR.glob("*.svg")):
        ET.parse(svg_file)
        print(f"OK (valid XML): {svg_file.name}")
    print("Generated and validated all 6 pink pixel-art Yu-Gi-Oh! SVG assets in", OUT_DIR)
