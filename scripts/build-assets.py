#!/usr/bin/env python3
"""Generate all K-OS visual branding assets from a single geometric spec.

Color system (clean solid Dracula Purple & Green, no banding):
  - K monogram / K glyph: Dracula Green (#50fa7b)
  - -OS suffix / outer cyber frame: Dracula Purple (#bd93f9)
  - Surfaces: Dracula dark (#282a36 / #21222c)

Outputs:
  assets/logo.svg                - Dracula Green+Purple K-OS wordmark (810x190)
  assets/logo-mono.svg           - Monochrome K-OS wordmark (810x190)
  assets/icon.svg                - Dracula Purple-frame / Green-K emblem (512x512)
  assets/k-os.png                - 300x300 system distributor icon (RGBA)
  assets/k-os-icon.svg.tpl       - Themeable Arcade-style icon template
  assets/k-os-preview.gif        - Unified animated desktop & K-OS About preview GIF
  splash/Logo.qml                - Quickshell Dracula boot/login/startup logo
  branding/screensaver.txt       - Terminal block-art K-OS wordmark
  branding/about.txt             - Terminal 54x26 cyber K emblem (sheen-compatible)
  plymouth/logo.png              - 800x188 boot/fallback Plymouth logo (RGBA)
  plymouth/shutdown.png          - 3840x2160 fallback Plymouth shutdown splash (RGB)
  fonts/omarchy.ttf              - Patched icon font replacing U+E900 with K emblem
"""

from __future__ import annotations

import math
import struct
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

DRACULA_PURPLE = "#bd93f9"
DRACULA_GREEN = "#50fa7b"
DRACULA_DARK_BG = "#21222c"

Point = tuple[float, float]
Polygon = list[Point]


def fmt_num(v: float) -> str:
    r = round(v, 2)
    if abs(r - round(r)) < 1e-6:
        return str(int(round(r)))
    return f"{r:.2f}".rstrip("0").rstrip(".")


def poly_to_svg_d(polys: list[Polygon]) -> str:
    parts: list[str] = []
    for pts in polys:
        if not pts:
            continue
        x0, y0 = pts[0]
        segs = [f"M{fmt_num(x0)} {fmt_num(y0)}"]
        for x, y in pts[1:]:
            segs.append(f"L{fmt_num(x)} {fmt_num(y)}")
        segs.append("Z")
        parts.append("".join(segs))
    return " ".join(parts)


def signed_area(pts: Polygon) -> float:
    a = 0.0
    n = len(pts)
    for i in range(n):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % n]
        a += x1 * y2 - x2 * y1
    return 0.5 * a


def point_in_polys_evenodd(px: float, py: float, polys: list[Polygon]) -> bool:
    inside = False
    for pts in polys:
        n = len(pts)
        for i in range(n):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % n]
            if (y1 > py) != (y2 > py):
                x_int = x1 + (py - y1) * (x2 - x1) / (y2 - y1)
                if px < x_int:
                    inside = not inside
    return inside


# ---------------------------------------------------------------------------
# 1. Sharp Minimal Monospace / Cyber Wordmark: "K-OS" on 810 x 190 grid
# ---------------------------------------------------------------------------
def build_wordmark_parts() -> tuple[list[Polygon], list[Polygon]]:
    """Return (k_polys, os_polys) so K is Dracula Green and -OS is Dracula Purple."""
    y0 = 12.0
    h = 166.0
    y1 = y0 + h
    ym = y0 + h / 2.0
    st = 34.0
    bevel_delta = st * (math.sqrt(2.0) - 1.0)

    # Letter K (x = 54 .. 222)
    kx = 54.0
    k_stem: Polygon = [
        (kx + 24.0, y0),
        (kx + st, y0),
        (kx + st, y1),
        (kx, y1),
        (kx, y0 + 24.0),
    ]
    ax = kx + st + 12.0
    rx = kx + 168.0
    k_chevron: Polygon = [
        (rx - 44.0, y0),
        (rx, y0),
        (ax + 44.0, ym),
        (rx, y1),
        (rx - 44.0, y1),
        (ax, ym + 14.0),
        (ax, ym - 14.0),
    ]
    k_polys = [k_stem, k_chevron]

    # Cyber Dash "-" (x = 248 .. 338)
    dx0, dx1 = 248.0, 338.0
    dh = 28.0
    dy0, dy1 = ym - dh / 2.0, ym + dh / 2.0
    slant = 14.0
    dash: Polygon = [
        (dx0 + slant, dy0),
        (dx1, dy0),
        (dx1 - slant, dy1),
        (dx0, dy1),
    ]

    # Letter O (x = 382 .. 550)
    ox0, ox1 = 382.0, 550.0
    oc = 28.0
    ic = oc - bevel_delta
    o_outer: Polygon = [
        (ox0 + oc, y0),
        (ox1 - oc, y0),
        (ox1, y0 + oc),
        (ox1, y1 - oc),
        (ox1 - oc, y1),
        (ox0 + oc, y1),
        (ox0, y1 - oc),
        (ox0, y0 + oc),
    ]
    ix0, ix1 = ox0 + st, ox1 - st
    iy0, iy1 = y0 + st, y1 - st
    o_inner: Polygon = [
        (ix0 + ic, iy0),
        (ix0, iy0 + ic),
        (ix0, iy1 - ic),
        (ix0 + ic, iy1),
        (ix1 - ic, iy1),
        (ix1, iy1 - ic),
        (ix1, iy0 + ic),
        (ix1 - ic, iy0),
    ]

    # Letter S (x = 592 .. 760)
    sx0, sx1 = 592.0, 760.0
    sc_out = 28.0
    sc_mid = 24.0
    sc_in_out = sc_out - bevel_delta
    sc_in_mid = sc_mid - bevel_delta
    mid_top = ym - st / 2.0
    mid_bot = ym + st / 2.0
    s_poly: Polygon = [
        (sx0 + sc_out, y0),
        (sx1, y0),
        (sx1, y0 + st),
        (sx0 + st + sc_in_out, y0 + st),
        (sx0 + st, y0 + st + sc_in_out),
        (sx0 + st, mid_top - sc_in_mid),
        (sx0 + st + sc_in_mid, mid_top),
        (sx1 - sc_mid, mid_top),
        (sx1, mid_top + sc_mid),
        (sx1, y1 - sc_out),
        (sx1 - sc_out, y1),
        (sx0, y1),
        (sx0, y1 - st),
        (sx1 - st - sc_in_out, y1 - st),
        (sx1 - st, y1 - st - sc_in_out),
        (sx1 - st, mid_bot + sc_in_mid),
        (sx1 - st - sc_in_mid, mid_bot),
        (sx0 + sc_mid, mid_bot),
        (sx0, mid_bot - sc_mid),
        (sx0, y0 + sc_out),
    ]
    os_polys = [dash, o_outer, o_inner, s_poly]
    return k_polys, os_polys


# ---------------------------------------------------------------------------
# 2. Sharp Minimal Cyber Emblem: Geometric "K" in chamfered frame (512 x 512)
# ---------------------------------------------------------------------------
def build_emblem_parts() -> tuple[list[Polygon], list[Polygon]]:
    """Return (frame_polys, k_polys) so frame is Dracula Purple and K is Dracula Green."""
    m = 32.0
    s = 480.0
    bw = 36.0
    bevel_delta = bw * (math.sqrt(2.0) - 1.0)
    c_big = 72.0
    c_sm = 22.0
    ic_big = c_big - bevel_delta
    ic_sm = c_sm - bevel_delta

    frame_outer: Polygon = [
        (m + c_big, m),
        (s - c_sm, m),
        (s, m + c_sm),
        (s, s - c_big),
        (s - c_big, s),
        (m + c_sm, s),
        (m, s - c_sm),
        (m, m + c_big),
    ]
    im = m + bw
    is_ = s - bw
    frame_inner: Polygon = [
        (im + ic_big, im),
        (im, im + ic_big),
        (im, is_ - ic_sm),
        (im + ic_sm, is_),
        (is_ - ic_big, is_),
        (is_, is_ - ic_big),
        (is_, im + ic_sm),
        (is_ - ic_sm, im),
    ]

    ky0, ky1, kym = 132.0, 380.0, 256.0
    kx0, kst = 136.0, 54.0
    k_stem: Polygon = [
        (kx0 + 26.0, ky0),
        (kx0 + kst, ky0),
        (kx0 + kst, ky1),
        (kx0, ky1),
        (kx0, ky0 + 26.0),
    ]
    kax = kx0 + kst + 18.0
    krx = 382.0
    k_arm: Polygon = [
        (krx - 66.0, ky0),
        (krx, ky0),
        (kax + 64.0, kym),
        (krx, ky1),
        (krx - 66.0, ky1),
        (kax, kym + 20.0),
        (kax, kym - 20.0),
    ]
    return [frame_outer, frame_inner], [k_stem, k_arm]


# ---------------------------------------------------------------------------
# Write clean solid SVGs (no horizontal stripes)
# ---------------------------------------------------------------------------
def write_svgs(
    wm_k: list[Polygon],
    wm_os: list[Polygon],
    em_frame: list[Polygon],
    em_k: list[Polygon],
) -> None:
    assets_dir = ROOT / "assets"
    assets_dir.mkdir(parents=True, exist_ok=True)

    wm_k_d = poly_to_svg_d(wm_k)
    wm_os_d = poly_to_svg_d(wm_os)
    wm_all_d = poly_to_svg_d(wm_k + wm_os)

    em_frame_d = poly_to_svg_d(em_frame)
    em_k_d = poly_to_svg_d(em_k)
    em_all_d = poly_to_svg_d(em_frame + em_k)

    logo_svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="810" height="190" viewBox="0 0 810 190">\n'
        "  <title>K-OS</title>\n"
        f'  <path d="{wm_k_d}" fill="{DRACULA_GREEN}" fill-rule="evenodd"/>\n'
        f'  <path d="{wm_os_d}" fill="{DRACULA_PURPLE}" fill-rule="evenodd"/>\n'
        "</svg>\n"
    )
    (assets_dir / "logo.svg").write_text(logo_svg, encoding="utf-8")

    logo_mono_svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="810" height="190" viewBox="0 0 810 190">\n'
        "  <title>K-OS</title>\n"
        f'  <path d="{wm_all_d}" fill="#ffffff" fill-rule="evenodd"/>\n'
        "</svg>\n"
    )
    (assets_dir / "logo-mono.svg").write_text(logo_mono_svg, encoding="utf-8")

    icon_svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">\n'
        "  <title>K-OS</title>\n"
        f'  <path d="{em_frame_d}" fill="{DRACULA_PURPLE}" fill-rule="evenodd"/>\n'
        f'  <path d="{em_k_d}" fill="{DRACULA_GREEN}" fill-rule="evenodd"/>\n'
        "</svg>\n"
    )
    (assets_dir / "icon.svg").write_text(icon_svg, encoding="utf-8")

    icon_tpl = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">\n'
        "  <title>K-OS</title>\n"
        "  <desc>K-OS angular cyber emblem, in the active theme main color.</desc>\n"
        f'  <path fill="{{{{ icon_main }}}}" fill-rule="evenodd" d="{em_all_d}"/>\n'
        "</svg>\n"
    )
    (assets_dir / "k-os-icon.svg.tpl").write_text(icon_tpl, encoding="utf-8")


# ---------------------------------------------------------------------------
# Write splash/Logo.qml (boot splash, LUKS unlock, login screen, startup cover)
# ---------------------------------------------------------------------------
def write_logo_qml(wm_k: list[Polygon], wm_os: list[Polygon]) -> None:
    splash_dir = ROOT / "splash"
    splash_dir.mkdir(parents=True, exist_ok=True)
    k_d = poly_to_svg_d(wm_k)
    os_d = poly_to_svg_d(wm_os)

    qml = f"""import QtQuick
import QtQuick.Shapes

// K-OS angular monospace/cyber wordmark in solid Dracula Green & Purple:
//   K   -> Dracula Green (#50fa7b)
//   -OS -> Dracula Purple (#bd93f9)
// Keeps Omarchy's 810x190 (81:19) geometry for boot splash, LUKS unlock,
// login screen, and desktop startup cover.
Item {{
  id: logo

  // Accepted for API compatibility with Splash.qml and startup-cover.qml.
  property color color: "#bd93f9"

  width: 810
  height: 190

  readonly property string kPath: "{k_d}"
  readonly property string osPath: "{os_d}"

  Shape {{
    anchors.fill: parent

    ShapePath {{
      fillColor: "{DRACULA_GREEN}"
      strokeColor: "transparent"
      fillRule: ShapePath.OddEvenFill
      scale: Qt.size(logo.width / 810, logo.height / 190)

      PathSvg {{
        path: logo.kPath
      }}
    }}

    ShapePath {{
      fillColor: "{DRACULA_PURPLE}"
      strokeColor: "transparent"
      fillRule: ShapePath.OddEvenFill
      scale: Qt.size(logo.width / 810, logo.height / 190)

      PathSvg {{
        path: logo.osPath
      }}
    }}
  }}
}}
"""
    (splash_dir / "Logo.qml").write_text(qml, encoding="utf-8")


# ---------------------------------------------------------------------------
# Render PNGs via rsvg-convert / ImageMagick
# ---------------------------------------------------------------------------
def write_png_assets() -> None:
    assets_dir = ROOT / "assets"
    plymouth_dir = ROOT / "plymouth"
    plymouth_dir.mkdir(parents=True, exist_ok=True)

    subprocess.run(
        [
            "rsvg-convert",
            "-w", "300",
            "-h", "300",
            "-o", str(assets_dir / "k-os.png"),
            str(assets_dir / "icon.svg"),
        ],
        check=True,
    )

    subprocess.run(
        [
            "rsvg-convert",
            "-w", "800",
            "-h", "188",
            "-o", str(plymouth_dir / "logo.png"),
            str(assets_dir / "logo.svg"),
        ],
        check=True,
    )

    tmp_icon_180 = assets_dir / ".shutdown-180.png"
    subprocess.run(
        [
            "rsvg-convert",
            "-w", "180",
            "-h", "180",
            "-o", str(tmp_icon_180),
            str(assets_dir / "icon.svg"),
        ],
        check=True,
    )
    subprocess.run(
        [
            "magick",
            "-size", "3840x2160",
            "xc:#000000",
            str(tmp_icon_180),
            "-gravity", "center",
            "-composite",
            "-type", "TrueColor",
            "PNG24:" + str(plymouth_dir / "shutdown.png"),
        ],
        check=True,
    )
    tmp_icon_180.unlink(missing_ok=True)

    # Unified animated desktop + K-OS About sheen preview GIF for README
    bg_src = ROOT / "theme/k-os-dracula/backgrounds/1-aurora-peak.jpg"
    if bg_src.exists():
        write_hero_preview_gif(bg_src, assets_dir / "k-os-preview.gif")


def write_hero_preview_gif(bg_src: Path, out_gif: Path) -> None:
    """Render a unified 1120x630 animated desktop preview GIF for README:
    shows the K-OS Dracula theme (21:9 aurora wallpaper, transparent top bar,
    near-solid frosted windows, purple-to-green 45-deg active border, palette
    swatches) with the live Omarchy About-style diagonal sheen sweeping across
    the exact branding/about.txt block-art K-OS emblem inside the terminal."""
    about_path = ROOT / "branding/about.txt"
    if not about_path.exists():
        return
    about_lines = about_path.read_text(encoding="utf-8").splitlines()
    a_rows = len(about_lines)
    a_cols = max(len(ln) for ln in about_lines)

    w_img, h_img = 1120, 630
    # Emblem placement inside the active left terminal (exact 5px x 10px cells -> 270x260)
    cell_w, cell_h = 5, 10
    em_w, em_h = a_cols * cell_w, a_rows * cell_h  # 270 x 260
    em_x, em_y = 66, 114

    def is_k_cell(r: int, c: int) -> bool:
        return 6 <= r <= 19 and 10 <= c <= 43

    cells: list[tuple[int, int, int, int, int, bool]] = []
    for r, line in enumerate(about_lines):
        for c, ch in enumerate(line):
            if ch == " ":
                continue
            x = c * cell_w
            y = r * cell_h
            diag = c + r * 2
            k = is_k_cell(r, c)
            if ch == "█":
                cells.append((x, y, cell_w, cell_h, diag, k))
            elif ch == "▀":
                cells.append((x, y, cell_w, cell_h // 2, diag, k))
            elif ch == "▄":
                cells.append((x, y + cell_h // 2, cell_w, cell_h // 2, diag, k))

    tmp_dir = ROOT / "assets/.hero-tmp"
    tmp_dir.mkdir(parents=True, exist_ok=True)
    cleanup: list[Path] = []

    try:
        bg_1120 = tmp_dir / "bg.png"
        bg_blur = tmp_dir / "bg_blur.png"
        frosted = tmp_dir / "frosted.png"
        ov_svg = tmp_dir / "overlay.svg"
        ov_png = tmp_dir / "overlay.png"
        base_png = tmp_dir / "base.png"
        cleanup.extend([bg_1120, bg_blur, frosted, ov_svg, ov_png, base_png])

        subprocess.run(
            [
                "magick", str(bg_src),
                "-resize", f"{w_img}x{h_img}^", "-gravity", "center", "-extent", f"{w_img}x{h_img}",
                str(bg_1120),
            ],
            check=True,
        )
        subprocess.run(
            ["magick", str(bg_1120), "-blur", "0x9", "-modulate", "82,115,100", str(bg_blur)],
            check=True,
        )
        # Left active window: (36, 48, 690x548); Right inactive window: (744, 48, 340x548)
        subprocess.run(
            [
                "magick", str(bg_1120),
                "(", str(bg_blur), "-crop", "690x548+36+48", "+repage", ")", "-geometry", "+36+48", "-composite",
                "(", str(bg_blur), "-crop", "340x548+744+48", "+repage", ")", "-geometry", "+744+48", "-composite",
                str(frosted),
            ],
            check=True,
        )

        # Static desktop overlay (explicit x coords per column for crisp alignment)
        ov_svg.write_text(
            """<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="630" viewBox="0 0 1120 630">
  <defs>
    <linearGradient id="activeBorder" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#bd93f9" stop-opacity="0.95"/>
      <stop offset="100%" stop-color="#50fa7b" stop-opacity="0.95"/>
    </linearGradient>
    <style>
      .mono { font-family: 'JetBrainsMono Nerd Font', 'JetBrains Mono', monospace; }
    </style>
  </defs>

  <!-- Completely transparent Top Bar (0.0 alpha) -->
  <rect x="12" y="5" width="20" height="18" rx="2" fill="#bd93f9"/>
  <text x="22" y="18.5" class="mono" font-size="12" font-weight="700" fill="#21222c" text-anchor="middle">1</text>
  <text x="46" y="18.5" class="mono" font-size="12" fill="#f8f8f2" text-anchor="middle">2</text>
  <text x="68" y="18.5" class="mono" font-size="12" fill="#f8f8f2" text-anchor="middle">3</text>
  <text x="90" y="18.5" class="mono" font-size="12" fill="#7884b4" text-anchor="middle">4</text>
  <text x="112" y="18.5" class="mono" font-size="12" fill="#7884b4" text-anchor="middle">5</text>

  <text x="560" y="18.5" class="mono" font-size="12" fill="#f8f8f2" text-anchor="middle">Thursday 04:15</text>

  <circle cx="888" cy="14" r="3.5" fill="#50fa7b"/>
  <text x="899" y="18.5" class="mono" font-size="11.5" fill="#f8f8f2">K-OS</text>
  <text x="944" y="18.5" class="mono" font-size="11.5" fill="#bd93f9">NET</text>
  <text x="982" y="18.5" class="mono" font-size="11.5" fill="#f8f8f2">VOL 72%</text>
  <text x="1048" y="18.5" class="mono" font-size="11.5" fill="#50fa7b">BAT 100%</text>

  <!-- Active Left Window (Terminal: About + Fastfetch + Palette, 0.95 opacity) -->
  <rect x="36" y="48" width="690" height="548" fill="#282a36" fill-opacity="0.95" stroke="url(#activeBorder)" stroke-width="2.2"/>

  <!-- Prompt header -->
  <text x="66"  y="88" class="mono" font-size="14" font-weight="700" fill="#bd93f9">~/Projects/dotfiles/k-os</text>
  <text x="276" y="88" class="mono" font-size="14" font-weight="700" fill="#50fa7b">❯</text>
  <text x="294" y="88" class="mono" font-size="14" fill="#f8f8f2">omarchy launch about</text>

  <!-- Right-side Fastfetch / About cards beside the animated K-OS emblem (x=364..698) -->
  <text x="364" y="128" class="mono" font-size="12.5" fill="#7884b4">┌─────────────── Software ───────────────┐</text>
  <text x="364" y="152" class="mono" font-size="13" fill="#bd93f9">OS</text>
  <text x="458" y="152" class="mono" font-size="13" fill="#f8f8f2">K-OS (Arch / Omarchy)</text>

  <text x="364" y="176" class="mono" font-size="13" fill="#bd93f9">Boot</text>
  <text x="458" y="176" class="mono" font-size="13" fill="#f8f8f2">K-OS Bootloader (Limine)</text>

  <text x="364" y="200" class="mono" font-size="13" fill="#bd93f9">Splash</text>
  <text x="458" y="200" class="mono" font-size="13" fill="#8be9fd">k-os-splash + Plymouth</text>

  <text x="364" y="224" class="mono" font-size="13" fill="#bd93f9">WM</text>
  <text x="458" y="224" class="mono" font-size="13" fill="#f8f8f2">Hyprland (Wayland)</text>

  <text x="364" y="248" class="mono" font-size="13" fill="#bd93f9">Theme</text>
  <text x="458" y="248" class="mono" font-size="13" fill="#50fa7b">K-OS Dracula</text>
  <text x="364" y="272" class="mono" font-size="12.5" fill="#7884b4">└────────────────────────────────────────┘</text>

  <text x="364" y="302" class="mono" font-size="12.5" fill="#7884b4">┌─────────────── Surfaces ───────────────┐</text>
  <text x="364" y="326" class="mono" font-size="13" fill="#50fa7b">[OK]</text>
  <text x="408" y="326" class="mono" font-size="13" fill="#f8f8f2">Initramfs LUKS + Greeter + Cover</text>
  <text x="364" y="350" class="mono" font-size="13" fill="#50fa7b">[OK]</text>
  <text x="408" y="350" class="mono" font-size="13" fill="#f8f8f2">Screensaver + About + Icon Font</text>
  <text x="364" y="374" class="mono" font-size="12.5" fill="#7884b4">└────────────────────────────────────────┘</text>

  <!-- Selection highlight bar -->
  <rect x="66" y="404" width="630" height="26" rx="2" fill="#44475a"/>
  <text x="78" y="421.5" class="mono" font-size="13" fill="#f8f8f2">selected text on Dracula selection (#44475a)</text>

  <!-- Dracula ANSI Palette Swatches (6 cols x 2 rows) -->
  <rect x="66"  y="450" width="94" height="30" rx="2" fill="#ff5555"/>
  <rect x="173" y="450" width="94" height="30" rx="2" fill="#f1fa8c"/>
  <rect x="280" y="450" width="94" height="30" rx="2" fill="#50fa7b"/>
  <rect x="387" y="450" width="94" height="30" rx="2" fill="#8be9fd"/>
  <rect x="494" y="450" width="94" height="30" rx="2" fill="#bd93f9"/>
  <rect x="601" y="450" width="95" height="30" rx="2" fill="#ff79c6"/>

  <rect x="66"  y="488" width="94" height="30" rx="2" fill="#ff6e6e"/>
  <rect x="173" y="488" width="94" height="30" rx="2" fill="#ffffa5"/>
  <rect x="280" y="488" width="94" height="30" rx="2" fill="#69ff94"/>
  <rect x="387" y="488" width="94" height="30" rx="2" fill="#a4ffff"/>
  <rect x="494" y="488" width="94" height="30" rx="2" fill="#d6acff"/>
  <rect x="601" y="488" width="95" height="30" rx="2" fill="#ff92df"/>

  <!-- Token legend -->
  <text x="66"  y="560" class="mono" font-size="13" fill="#bd93f9">accent</text>
  <rect x="124" y="544" width="76" height="22" rx="2" fill="#bd93f9"/>
  <text x="224" y="560" class="mono" font-size="13" fill="#50fa7b">green</text>
  <rect x="274" y="544" width="76" height="22" rx="2" fill="#50fa7b"/>
  <text x="374" y="560" class="mono" font-size="13" fill="#7884b4">surface</text>
  <rect x="440" y="544" width="76" height="22" rx="2" fill="#343746" stroke="#44475a" stroke-width="1"/>

  <!-- Inactive Right Window (0.93 opacity, subtle #44475a border) -->
  <rect x="744" y="48" width="340" height="548" fill="#282a36" fill-opacity="0.93" stroke="#44475a" stroke-width="1.8"/>

  <text x="770" y="88"  class="mono" font-size="12.5" fill="#7884b4">unfocused window (0.93 opacity)</text>
  <text x="770" y="114" class="mono" font-size="13.5" fill="#7884b4">muted / comment text</text>
  <text x="770" y="140" class="mono" font-size="13.5" fill="#f8f8f2">foreground text (#f8f8f2)</text>
  <text x="770" y="166" class="mono" font-size="13.5" fill="#e6e6de">light foreground (#e6e6de)</text>

  <line x1="770" y1="190" x2="1058" y2="190" stroke="#44475a" stroke-width="1"/>

  <text x="770" y="220" class="mono" font-size="13" fill="#bd93f9">theme/k-os-dracula/colors.toml</text>
  <text x="770" y="248" class="mono" font-size="12.5" fill="#7884b4">mode</text>
  <text x="858" y="248" class="mono" font-size="12.5" fill="#7884b4">=</text>
  <text x="876" y="248" class="mono" font-size="12.5" fill="#f1fa8c">"dark"</text>

  <text x="770" y="272" class="mono" font-size="12.5" fill="#7884b4">accent</text>
  <text x="858" y="272" class="mono" font-size="12.5" fill="#7884b4">=</text>
  <text x="876" y="272" class="mono" font-size="12.5" fill="#bd93f9">"#bd93f9"</text>

  <text x="770" y="296" class="mono" font-size="12.5" fill="#7884b4">green</text>
  <text x="858" y="296" class="mono" font-size="12.5" fill="#7884b4">=</text>
  <text x="876" y="296" class="mono" font-size="12.5" fill="#50fa7b">"#50fa7b"</text>

  <text x="770" y="320" class="mono" font-size="12.5" fill="#7884b4">background</text>
  <text x="858" y="320" class="mono" font-size="12.5" fill="#7884b4">=</text>
  <text x="876" y="320" class="mono" font-size="12.5" fill="#f8f8f2">"#282a36"</text>

  <text x="770" y="344" class="mono" font-size="12.5" fill="#7884b4">foreground</text>
  <text x="858" y="344" class="mono" font-size="12.5" fill="#7884b4">=</text>
  <text x="876" y="344" class="mono" font-size="12.5" fill="#f8f8f2">"#f8f8f2"</text>

  <line x1="770" y1="372" x2="1058" y2="372" stroke="#44475a" stroke-width="1"/>

  <text x="770" y="402" class="mono" font-size="13" fill="#50fa7b">transparency &amp; blur</text>
  <text x="770" y="430" class="mono" font-size="12.5" fill="#7884b4">top bar</text>
  <text x="858" y="430" class="mono" font-size="12.5" fill="#7884b4">:</text>
  <text x="876" y="430" class="mono" font-size="12.5" fill="#f8f8f2">0.00 transparent</text>

  <text x="770" y="454" class="mono" font-size="12.5" fill="#7884b4">windows</text>
  <text x="858" y="454" class="mono" font-size="12.5" fill="#7884b4">:</text>
  <text x="876" y="454" class="mono" font-size="12.5" fill="#f8f8f2">0.96 / 0.93 opacity</text>

  <text x="770" y="478" class="mono" font-size="12.5" fill="#7884b4">terminals</text>
  <text x="858" y="478" class="mono" font-size="12.5" fill="#7884b4">:</text>
  <text x="876" y="478" class="mono" font-size="12.5" fill="#f8f8f2">0.95 / 0.91 opacity</text>

  <text x="770" y="502" class="mono" font-size="12.5" fill="#7884b4">browsers</text>
  <text x="858" y="502" class="mono" font-size="12.5" fill="#7884b4">:</text>
  <text x="876" y="502" class="mono" font-size="12.5" fill="#f8f8f2">1.00 solid opaque</text>

  <text x="770" y="544" class="mono" font-size="12" fill="#7884b4">wallpapers: 4x native 21:9 (3.4K-6.7K)</text>
</svg>
""",
            encoding="utf-8",
        )
        subprocess.run(
            ["rsvg-convert", "-w", str(w_img), "-h", str(h_img), "-o", str(ov_png), str(ov_svg)],
            check=True,
        )
        subprocess.run(["magick", str(frosted), str(ov_png), "-composite", str(base_png)], check=True)

        # Render transparent 270x260 emblem frames (only the block cells!)
        def render_emblem_patch(path_png: Path, center: int | None) -> None:
            elems = [
                f'<svg xmlns="http://www.w3.org/2000/svg" width="{em_w}" height="{em_h}" viewBox="0 0 {em_w} {em_h}" shape-rendering="crispEdges">',
            ]
            for x, y, w, h, diag, k in cells:
                if center is not None and abs(diag - center) <= 2:
                    color = "#ffffff"
                else:
                    color = "#50fa7b" if k else "#bd93f9"
                elems.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}"/>')
            elems.append("</svg>")
            sp = path_png.with_suffix(".svg")
            sp.write_text("\n".join(elems), encoding="utf-8")
            cleanup.append(sp)
            subprocess.run(
                ["rsvg-convert", "-w", str(em_w), "-h", str(em_h), "-o", str(path_png), str(sp)],
                check=True,
            )

        # Frame 0: base desktop + resting emblem
        p0_em = tmp_dir / "em_000.png"
        frame0 = tmp_dir / "frame_000.png"
        cleanup.extend([p0_em, frame0])
        render_emblem_patch(p0_em, None)
        subprocess.run(
            ["magick", str(base_png), str(p0_em), "-geometry", f"+{em_x}+{em_y}", "-composite", str(frame0)],
            check=True,
        )

        # Sub-frames 1..N: ONLY the 270x260 transparent emblem patch placed at +em_x+em_y!
        # Since -dispose None keeps frame 0's full aurora desktop untouched and each patch
        # only draws opaque pixels over the exact same emblem coordinates, there is ZERO
        # background flicker and tiny GIF file size.
        patch_args: list[str] = []
        max_diag = a_cols + a_rows * 2 + 2
        idx = 1
        for center in range(-2, max_diag + 1, 2):
            fp = tmp_dir / f"em_{idx:03d}.png"
            cleanup.append(fp)
            render_emblem_patch(fp, center)
            patch_args.extend(["(", str(fp), "-repage", f"{w_img}x{h_img}+{em_x}+{em_y}", ")"])
            idx += 1

        cmd = [
            "magick",
            "-loop", "0",
            "-dispose", "None",
            "-delay", "200", "(", str(frame0), "-repage", f"{w_img}x{h_img}+0+0", ")",
            "-delay", "3",
            *patch_args,
            "-layers", "OptimizeTransparency",
            str(out_gif),
        ]
        subprocess.run(cmd, check=True)
    finally:
        for p in cleanup:
            p.unlink(missing_ok=True)
        try:
            tmp_dir.rmdir()
        except OSError:
            pass


# ---------------------------------------------------------------------------
# Render crisp terminal half-block art directly from vector geometry
# ---------------------------------------------------------------------------
def rasterize_halfblock(
    polys: list[Polygon],
    src_x0: float,
    src_y0: float,
    src_x1: float,
    src_y1: float,
    cols: int,
    rows: int,
) -> str:
    sub_h = rows * 2
    src_w = src_x1 - src_x0
    src_h = src_y1 - src_y0

    grid: list[list[bool]] = []
    for sy in range(sub_h):
        row_bits: list[bool] = []
        for sx in range(cols):
            hits = 0
            for oy in (0.15, 0.38, 0.62, 0.85):
                py = src_y0 + (sy + oy) * src_h / sub_h
                for ox in (0.15, 0.38, 0.62, 0.85):
                    px = src_x0 + (sx + ox) * src_w / cols
                    if point_in_polys_evenodd(px, py, polys):
                        hits += 1
            row_bits.append(hits >= 8)
        grid.append(row_bits)

    lines: list[str] = []
    for r in range(rows):
        top = grid[r * 2]
        bot = grid[r * 2 + 1]
        chars = []
        for c in range(cols):
            t, b = top[c], bot[c]
            if t and b:
                chars.append("█")
            elif t:
                chars.append("▀")
            elif b:
                chars.append("▄")
            else:
                chars.append(" ")
        lines.append("".join(chars).rstrip())

    while lines and not lines[0].strip():
        lines.pop(0)
    while lines and not lines[-1].strip():
        lines.pop()

    return "\n".join(lines) + "\n"


def write_terminal_branding(
    wm_all: list[Polygon],
    em_frame: list[Polygon],
    em_k: list[Polygon],
) -> None:
    branding_dir = ROOT / "branding"
    branding_dir.mkdir(parents=True, exist_ok=True)

    screensaver = rasterize_halfblock(
        wm_all,
        src_x0=54.0,
        src_y0=12.0,
        src_x1=760.0,
        src_y1=178.0,
        cols=78,
        rows=11,
    )
    (branding_dir / "screensaver.txt").write_text(screensaver, encoding="utf-8")

    about_emblem = [
        em_frame[0],
        em_frame[1],
        [(x, 135.4 if abs(y - 132.0) < 1 else (376.6 if abs(y - 380.0) < 1 else y)) for x, y in em_k[0]],
        [(x, 135.4 if abs(y - 132.0) < 1 else (376.6 if abs(y - 380.0) < 1 else y)) for x, y in em_k[1]],
    ]
    about = rasterize_halfblock(
        about_emblem,
        src_x0=32.0,
        src_y0=32.0,
        src_x1=480.0,
        src_y1=480.0,
        cols=54,
        rows=26,
    )
    (branding_dir / "about.txt").write_text(about, encoding="utf-8")


# ---------------------------------------------------------------------------
# Patch omarchy.ttf glyph U+E900 (gid=1) with our K-OS emblem
# ---------------------------------------------------------------------------
def ttf_checksum(data: bytes) -> int:
    pad = (4 - (len(data) % 4)) % 4
    padded = data + b"\x00" * pad
    vals = struct.unpack(f">{len(padded) // 4}I", padded)
    return sum(vals) & 0xFFFFFFFF


def encode_simple_glyph(contours: list[list[tuple[int, int]]]) -> bytes:
    all_pts = [pt for c in contours for pt in c]
    xs = [p[0] for p in all_pts]
    ys = [p[1] for p in all_pts]
    x_min, y_min, x_max, y_max = min(xs), min(ys), max(xs), max(ys)

    end_pts: list[int] = []
    idx = -1
    for c in contours:
        idx += len(c)
        end_pts.append(idx)

    flags = bytes([0x01] * len(all_pts))
    x_deltas = bytearray()
    y_deltas = bytearray()
    px, py = 0, 0
    for x, y in all_pts:
        x_deltas += struct.pack(">h", x - px)
        y_deltas += struct.pack(">h", y - py)
        px, py = x, y

    header = struct.pack(">hhhhh", len(contours), x_min, y_min, x_max, y_max)
    end_pts_bytes = struct.pack(f">{len(end_pts)}H", *end_pts)
    instr_len = struct.pack(">H", 0)
    raw = header + end_pts_bytes + instr_len + flags + bytes(x_deltas) + bytes(y_deltas)
    if len(raw) % 4 != 0:
        raw += b"\x00" * (4 - (len(raw) % 4))
    return raw


def build_patched_icon_font(emblem_polys: list[Polygon]) -> None:
    src_font = Path("/usr/share/fonts/omarchy/omarchy.ttf")
    if not src_font.exists():
        print("Skipping font patch: /usr/share/fonts/omarchy/omarchy.ttf not found")
        return

    data = src_font.read_bytes()
    sfnt_ver, num_tables, _sr, _es, _rs = struct.unpack(">IHHHH", data[:12])
    tables: dict[str, bytes] = {}
    for i in range(num_tables):
        tag_b, _ck, off, length = struct.unpack(">4sIII", data[12 + i * 16 : 28 + i * 16])
        tables[tag_b.decode("ascii")] = data[off : off + length]

    head = bytearray(tables["head"])
    index_to_loc_fmt = struct.unpack(">h", head[50:52])[0]
    maxp = bytearray(tables["maxp"])
    num_glyphs = struct.unpack(">H", maxp[4:6])[0]

    loca_raw = tables["loca"]
    if index_to_loc_fmt == 0:
        offsets = [v * 2 for v in struct.unpack(f">{num_glyphs + 1}H", loca_raw)]
    else:
        offsets = list(struct.unpack(f">{num_glyphs + 1}I", loca_raw))

    glyf_raw = tables["glyf"]
    glyphs = [glyf_raw[offsets[i] : offsets[i + 1]] for i in range(num_glyphs)]

    ttf_contours: list[list[tuple[int, int]]] = []
    for idx_p, poly in enumerate(emblem_polys):
        pts = [
            (
                round((x - 32.0) * 1024.0 / 448.0),
                round((480.0 - y) * 1024.0 / 448.0),
            )
            for x, y in poly
        ]
        area = signed_area([(float(x), float(y)) for x, y in pts])
        is_hole = idx_p == 1
        if is_hole and area < 0:
            pts.reverse()
        elif not is_hole and area > 0:
            pts.reverse()
        ttf_contours.append(pts)

    glyphs[1] = encode_simple_glyph(ttf_contours)

    new_glyf = bytearray()
    new_offsets = [0]
    for g in glyphs:
        if len(g) % 4 != 0:
            g = g + b"\x00" * (4 - (len(g) % 4))
        new_glyf += g
        new_offsets.append(len(new_glyf))

    if max(new_offsets) // 2 <= 0xFFFF and index_to_loc_fmt == 0:
        new_loca = struct.pack(f">{len(new_offsets)}H", *(o // 2 for o in new_offsets))
    else:
        struct.pack_into(">h", head, 50, 1)
        new_loca = struct.pack(f">{len(new_offsets)}I", *new_offsets)

    cur_max_pts, cur_max_cnt = struct.unpack(">HH", maxp[6:10])
    g1_pts = sum(len(c) for c in ttf_contours)
    g1_cnt = len(ttf_contours)
    if g1_pts > cur_max_pts:
        struct.pack_into(">H", maxp, 6, g1_pts)
    if g1_cnt > cur_max_cnt:
        struct.pack_into(">H", maxp, 8, g1_cnt)

    struct.pack_into(">I", head, 8, 0)

    tables["glyf"] = bytes(new_glyf)
    tables["loca"] = new_loca
    tables["maxp"] = bytes(maxp)
    tables["head"] = bytes(head)

    sorted_tags = sorted(tables.keys())
    n = len(sorted_tags)
    max_pow2 = 1
    e_sel = 0
    while max_pow2 * 2 <= n:
        max_pow2 *= 2
        e_sel += 1
    s_range = max_pow2 * 16
    r_shift = n * 16 - s_range

    out_header = struct.pack(">IHHHH", sfnt_ver, n, s_range, e_sel, r_shift)
    directory = bytearray()
    body = bytearray()
    data_offset = 12 + n * 16
    head_offset = 0

    for tag in sorted_tags:
        tbl = tables[tag]
        off = data_offset + len(body)
        if tag == "head":
            head_offset = off
        ck = ttf_checksum(tbl)
        directory += struct.pack(">4sIII", tag.encode("ascii"), ck, off, len(tbl))
        body += tbl
        if len(tbl) % 4 != 0:
            body += b"\x00" * (4 - (len(tbl) % 4))

    font_bytes = bytearray(out_header + directory + body)
    whole_ck = ttf_checksum(bytes(font_bytes))
    adj = (0xB1B0AFBA - whole_ck) & 0xFFFFFFFF
    struct.pack_into(">I", font_bytes, head_offset + 8, adj)

    fonts_dir = ROOT / "fonts"
    fonts_dir.mkdir(parents=True, exist_ok=True)
    (fonts_dir / "omarchy.ttf").write_bytes(bytes(font_bytes))


def main() -> None:
    wm_k, wm_os = build_wordmark_parts()
    em_frame, em_k = build_emblem_parts()

    write_svgs(wm_k, wm_os, em_frame, em_k)
    write_logo_qml(wm_k, wm_os)
    write_terminal_branding(wm_k + wm_os, em_frame, em_k)
    write_png_assets()
    build_patched_icon_font(em_frame + em_k)

    print("Generated clean solid Dracula Purple & Green K-OS assets.")


if __name__ == "__main__":
    main()
