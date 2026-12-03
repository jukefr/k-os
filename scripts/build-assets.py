#!/usr/bin/env python3
"""Generate all K-OS visual branding assets from a single geometric spec.

Color system (Dracula Purple & Green):
  - K monogram / K glyph: Dracula Green (#50fa7b) 5-band horizontal shading
  - -OS suffix / outer cyber frame: Dracula Purple (#bd93f9) 5-band horizontal shading
  - Surfaces: Dracula dark (#282a36 / #21222c)

Outputs:
  assets/logo.svg                - Dracula Green+Purple K-OS wordmark (810x190)
  assets/logo-mono.svg           - Monochrome K-OS wordmark (810x190)
  assets/icon.svg                - Dracula Purple-frame / Green-K emblem (512x512)
  assets/k-os.png                - 300x300 system distributor icon (RGBA)
  assets/k-os-icon.svg.tpl       - Themeable Arcade-style icon template
  assets/preview.png             - Visual preview banner for README
  splash/Logo.qml                - Quickshell 5-band Dracula boot/login/startup logo
  branding/screensaver.txt       - Terminal block-art K-OS wordmark
  branding/about.txt             - Terminal 54x26 cyber K emblem (sheen-compatible)
  plymouth/logo.png              - 800x188 boot/fallback Plymouth logo (RGBA)
  plymouth/shutdown.png          - 3840x2160 fallback Plymouth shutdown splash (RGB)
  fonts/omarchy.ttf              - Patched icon font replacing U+E900 with K emblem
"""

from __future__ import annotations

import colorsys
import math
import struct
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

DRACULA_PURPLE = "bd93f9"
DRACULA_GREEN = "50fa7b"
DRACULA_BG = "282a36"
DRACULA_DARK_BG = "21222c"


def shade_bands(accent_hex: str) -> list[tuple[int, int, int]]:
    h_hex = accent_hex.lstrip("#").lower()
    r = int(h_hex[0:2], 16) / 255.0
    g = int(h_hex[2:4], 16) / 255.0
    b = int(h_hex[4:6], 16) / 255.0
    h, l, s = colorsys.rgb_to_hls(r, g, b)

    mid = max(0.45, min(0.72, l))
    lightnesses = (
        min(0.92, mid + (1.0 - mid) * 0.62),
        min(0.84, mid + (1.0 - mid) * 0.30),
        mid,
        max(0.28, mid * 0.66),
        max(0.18, mid * 0.38),
    )
    saturations = (s, s, s, s * 0.65, s * 0.50)

    bands: list[tuple[int, int, int]] = []
    for li, si in zip(lightnesses, saturations):
        rr, gg, bb = colorsys.hls_to_rgb(h, li, si)
        bands.append((round(rr * 255), round(gg * 255), round(bb * 255)))
    return bands


def hex_rgb(c: tuple[int, int, int]) -> str:
    return f"#{c[0]:02x}{c[1]:02x}{c[2]:02x}"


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
    ym = y0 + h / 2.0  # 95.0
    st = 34.0
    bevel_delta = st * (math.sqrt(2.0) - 1.0)

    # --- Letter K (x = 54 .. 222) ---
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

    # --- Cyber Dash "-" (x = 248 .. 338) ---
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

    # --- Letter O (x = 382 .. 550) ---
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

    # --- Letter S (x = 592 .. 760) ---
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
# Write SVGs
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

    purple_bands = shade_bands(DRACULA_PURPLE)
    green_bands = shade_bands(DRACULA_GREEN)
    band_ranges = [(0, 5), (5, 7), (7, 11), (11, 14), (14, 19)]

    # Dual-tone Dracula Green K + Purple -OS wordmark SVG
    clip_defs = []
    band_paths = []
    for i, (s, e) in enumerate(band_ranges):
        y_start = round(190 * s / 19, 3)
        y_end = round(190 * e / 19, 3)
        clip_defs.append(
            f'    <clipPath id="b{i}"><rect x="0" y="{y_start}" width="810" height="{round(y_end - y_start, 3)}"/></clipPath>'
        )
        band_paths.append(
            f'  <path d="{wm_k_d}" fill="{hex_rgb(green_bands[i])}" fill-rule="evenodd" clip-path="url(#b{i})"/>'
        )
        band_paths.append(
            f'  <path d="{wm_os_d}" fill="{hex_rgb(purple_bands[i])}" fill-rule="evenodd" clip-path="url(#b{i})"/>'
        )

    logo_svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="810" height="190" viewBox="0 0 810 190">\n'
        "  <title>K-OS</title>\n"
        "  <defs>\n"
        + "\n".join(clip_defs)
        + "\n  </defs>\n"
        + "\n".join(band_paths)
        + "\n</svg>\n"
    )
    (assets_dir / "logo.svg").write_text(logo_svg, encoding="utf-8")

    logo_mono_svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="810" height="190" viewBox="0 0 810 190">\n'
        "  <title>K-OS</title>\n"
        f'  <path d="{wm_all_d}" fill="#ffffff" fill-rule="evenodd"/>\n'
        "</svg>\n"
    )
    (assets_dir / "logo-mono.svg").write_text(logo_mono_svg, encoding="utf-8")

    # Dual-tone Dracula Purple frame + Green K emblem SVG
    em_clip_defs = []
    em_band_paths = []
    for i, (s, e) in enumerate(band_ranges):
        y_start = round(32 + 448 * s / 19, 3)
        y_end = round(32 + 448 * e / 19, 3)
        em_clip_defs.append(
            f'    <clipPath id="e{i}"><rect x="0" y="{y_start}" width="512" height="{round(y_end - y_start, 3)}"/></clipPath>'
        )
        em_band_paths.append(
            f'  <path d="{em_frame_d}" fill="{hex_rgb(purple_bands[i])}" fill-rule="evenodd" clip-path="url(#e{i})"/>'
        )
        em_band_paths.append(
            f'  <path d="{em_k_d}" fill="{hex_rgb(green_bands[i])}" fill-rule="evenodd" clip-path="url(#e{i})"/>'
        )

    icon_svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">\n'
        "  <title>K-OS</title>\n"
        "  <defs>\n"
        + "\n".join(em_clip_defs)
        + "\n  </defs>\n"
        + "\n".join(em_band_paths)
        + "\n</svg>\n"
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

// K-OS angular monospace/cyber wordmark in the Dracula Purple & Green palette:
//   K   -> Dracula Green (#50fa7b), 5 horizontal lightness bands
//   -OS -> Dracula Purple (#bd93f9), 5 horizontal lightness bands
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

  function shadeBands(baseColor) {{
    const h = baseColor.hslHue < 0 ? 0 : baseColor.hslHue
    const l = baseColor.hslLightness
    const s = baseColor.hslSaturation
    const mid = Math.max(0.45, Math.min(0.72, l))
    return [
      {{ start: 0, end: 5, color: Qt.hsla(h, s, Math.min(0.92, mid + (1 - mid) * 0.62), 1) }},
      {{ start: 5, end: 7, color: Qt.hsla(h, s, Math.min(0.84, mid + (1 - mid) * 0.30), 1) }},
      {{ start: 7, end: 11, color: Qt.hsla(h, s, mid, 1) }},
      {{ start: 11, end: 14, color: Qt.hsla(h, s * 0.65, Math.max(0.28, mid * 0.66), 1) }},
      {{ start: 14, end: 19, color: Qt.hsla(h, s * 0.50, Math.max(0.18, mid * 0.38), 1) }}
    ]
  }}

  readonly property var greenBands: shadeBands(Qt.color("#50fa7b"))
  readonly property var purpleBands: shadeBands(Qt.color("#bd93f9"))

  Repeater {{
    model: 5

    Item {{
      required property int index
      readonly property var gBand: logo.greenBands[index]
      readonly property var pBand: logo.purpleBands[index]

      x: 0
      y: logo.height * gBand.start / 19
      width: logo.width
      height: logo.height * gBand.end / 19 - y
      clip: true

      Shape {{
        y: -parent.y
        width: logo.width
        height: logo.height

        ShapePath {{
          fillColor: gBand.color
          strokeColor: "transparent"
          fillRule: ShapePath.OddEvenFill
          scale: Qt.size(logo.width / 810, logo.height / 190)

          PathSvg {{
            path: logo.kPath
          }}
        }}

        ShapePath {{
          fillColor: pBand.color
          strokeColor: "transparent"
          fillRule: ShapePath.OddEvenFill
          scale: Qt.size(logo.width / 810, logo.height / 190)

          PathSvg {{
            path: logo.osPath
          }}
        }}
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

    # 1. System distributor icon: 300x300 RGBA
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

    # 2. Plymouth boot/fallback logo: 800x188 RGBA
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

    # 3. Plymouth fallback shutdown splash: 3840x2160 black with 180x180 centered emblem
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

    # 4. README visual preview banner: 1200x360 dark Dracula card with emblem + wordmark
    tmp_em = assets_dir / ".preview-em.png"
    tmp_wm = assets_dir / ".preview-wm.png"
    subprocess.run(
        ["rsvg-convert", "-w", "170", "-h", "170", "-o", str(tmp_em), str(assets_dir / "icon.svg")],
        check=True,
    )
    subprocess.run(
        ["rsvg-convert", "-w", "700", "-h", "164", "-o", str(tmp_wm), str(assets_dir / "logo.svg")],
        check=True,
    )
    subprocess.run(
        [
            "magick",
            "-size", "1200x360",
            f"xc:#{DRACULA_DARK_BG}",
            str(tmp_em), "-geometry", "+130+95", "-composite",
            str(tmp_wm), "-geometry", "+365+98", "-composite",
            str(assets_dir / "preview.png"),
        ],
        check=True,
    )
    tmp_em.unlink(missing_ok=True)
    tmp_wm.unlink(missing_ok=True)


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
# Patch omarchy.ttf glyph U+E900 (gid=1) with our K-OS emblem (pure Python!)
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
    write_png_assets()
    write_terminal_branding(wm_k + wm_os, em_frame, em_k)
    build_patched_icon_font(em_frame + em_k)

    print("Generated K-OS Dracula Purple & Green branding assets.")


if __name__ == "__main__":
    main()
