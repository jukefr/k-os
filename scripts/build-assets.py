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
  assets/k-os-logo.gif           - Square animated K-OS emblem with diagonal sheen
  assets/theme-ultrawide.png     - Desktop theme preview screenshot for README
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

    # Square animated K-OS emblem GIF with Omarchy-style 45-degree diagonal sheen
    write_logo_gif(assets_dir / "k-os-logo.gif")

    # Desktop theme preview banner (if theme wallpaper exists)
    bg_src = ROOT / "theme/k-os-dracula/backgrounds/1-aurora-peak.jpg"
    if bg_src.exists():
        write_theme_preview(bg_src, assets_dir / "theme-ultrawide.png")


def write_logo_gif(out_gif: Path) -> None:
    """Render a 320x320 square animated GIF of the K-OS emblem with a 45-degree
    specular sheen sweep matching Omarchy's About animation."""
    em_frame, em_k = build_emblem_parts()
    size = 320
    # Map 512x512 (active 32..480 = 448) into 36..284 (248x248 centered in 320x320)
    scale = 248.0 / 448.0
    offset = 36.0

    def tx_polys(polys: list[Polygon]) -> list[Polygon]:
        return [[(offset + (x - 32.0) * scale, offset + (y - 32.0) * scale) for x, y in p] for p in polys]

    frame_polys = tx_polys(em_frame)
    k_polys = tx_polys(em_k)

    # Pre-rasterize coverage masks (0..16 from 4x4 supersampling) once for speed
    def scanline_intervals(y: float, polys: list[Polygon]) -> list[tuple[float, float]]:
        xs: list[float] = []
        for pts in polys:
            n = len(pts)
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 > y) != (y2 > y):
                    xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        return [(xs[i], xs[i + 1]) for i in range(0, len(xs) - 1, 2)]

    def build_mask(polys: list[Polygon]) -> list[bytearray]:
        sub = (0.125, 0.375, 0.625, 0.875)
        mask = [bytearray(size) for _ in range(size)]
        for y in range(size):
            row = mask[y]
            for oy in sub:
                for x0, x1 in scanline_intervals(y + oy, polys):
                    ix0 = max(0, int(math.floor(x0)))
                    ix1 = min(size - 1, int(math.floor(x1)))
                    for x in range(ix0, ix1 + 1):
                        if x >= x0 and x + 1 <= x1:
                            row[x] += 4
                        else:
                            hits = 0
                            for ox in sub:
                                if x0 <= x + ox < x1:
                                    hits += 1
                            row[x] += hits
        return mask

    m_frame = build_mask(frame_polys)
    m_k = build_mask(k_polys)

    # Background #191a24 (Dracula deep dark), frame #bd93f9, K #50fa7b
    bg_r, bg_g, bg_b = 0x19, 0x1A, 0x24
    fr_r, fr_g, fr_b = 0xBD, 0x93, 0xF9
    kr_r, kr_g, kr_b = 0x50, 0xFA, 0x7B

    # Precompute base RGB image and active pixel list (only lit pixels ever change!)
    base_rgb = bytearray(size * size * 3)
    lit_pixels: list[tuple[int, int, int, int, int, int, int]] = []
    # Each entry: (idx3, diag = x + y, cov_total, base_r, base_g, base_b, is_k)
    for y in range(size):
        rf = m_frame[y]
        rk = m_k[y]
        for x in range(size):
            idx = (y * size + x) * 3
            cf = rf[x]
            ck = rk[x]
            if cf == 0 and ck == 0:
                base_rgb[idx] = bg_r
                base_rgb[idx + 1] = bg_g
                base_rgb[idx + 2] = bg_b
            else:
                cov = min(16, cf + ck)
                inv = 16 - cov
                r0 = (fr_r * cf + kr_r * ck + bg_r * inv + 8) >> 4
                g0 = (fr_g * cf + kr_g * ck + bg_g * inv + 8) >> 4
                b0 = (fr_b * cf + kr_b * ck + bg_b * inv + 8) >> 4
                base_rgb[idx] = r0
                base_rgb[idx + 1] = g0
                base_rgb[idx + 2] = b0
                lit_pixels.append((idx, x + y, cov, r0, g0, b0))

    # Diagonal coordinate d = x + y spans 72..568 across the emblem (0..640 full canvas)
    band_half = 42.0
    sweep_steps = 36
    d_start = 20.0
    d_end = 620.0

    tmp_dir = ROOT / "assets/.gif-frames"
    tmp_dir.mkdir(parents=True, exist_ok=True)
    frame_paths: list[Path] = []

    try:
        # Frame 0: resting still frame (will get 1.8s delay)
        p0 = tmp_dir / "frame_000.ppm"
        header = f"P6\n{size} {size}\n255\n".encode("ascii")
        p0.write_bytes(header + bytes(base_rgb))
        frame_paths.append(p0)

        # Sweep frames: crisp 45-degree specular glint sweeping top-left -> bottom-right
        for s_i in range(sweep_steps):
            center = d_start + (d_end - d_start) * s_i / (sweep_steps - 1)
            buf = bytearray(base_rgb)
            for idx, diag, cov, r0, g0, b0 in lit_pixels:
                dist = abs(diag - center)
                if dist < band_half:
                    # Smooth raised-cosine specular profile, weighted by pixel coverage
                    w = 0.5 * (1.0 + math.cos(math.pi * dist / band_half))
                    w = (w ** 1.35) * 0.92 * (cov / 16.0)
                    buf[idx] = min(255, int(r0 + (255 - r0) * w + 0.5))
                    buf[idx + 1] = min(255, int(g0 + (255 - g0) * w + 0.5))
                    buf[idx + 2] = min(255, int(b0 + (255 - b0) * w + 0.5))
            fp = tmp_dir / f"frame_{s_i + 1:03d}.ppm"
            fp.write_bytes(header + bytes(buf))
            frame_paths.append(fp)

        # Build an exact Dracula palette (<=256 colors) so #191a24, #bd93f9,
        # #50fa7b, and smooth sheen/AA steps never tint-shift during quantization.
        pal_colors: list[tuple[int, int, int]] = [(bg_r, bg_g, bg_b), (255, 255, 255)]
        for sr, sg, sb in ((fr_r, fr_g, fr_b), (kr_r, kr_g, kr_b)):
            # AA steps from background to solid logo color (skip i=1..2 so #191a24 stays exact)
            for i in range(3, 17):
                t = i / 16.0
                pal_colors.append((
                    round(bg_r + (sr - bg_r) * t),
                    round(bg_g + (sg - bg_g) * t),
                    round(bg_b + (sb - bg_b) * t),
                ))
            # 32 specular sheen steps from solid logo color to pure white
            for i in range(1, 33):
                t = i / 32.0
                pal_colors.append((
                    round(sr + (255 - sr) * t),
                    round(sg + (255 - sg) * t),
                    round(sb + (255 - sb) * t),
                ))
            # 32 AA+sheen mid-edge blends against background
            for cov_i in (4, 8, 12):
                ct = cov_i / 16.0
                er = bg_r + (sr - bg_r) * ct
                eg = bg_g + (sg - bg_g) * ct
                eb = bg_b + (sb - bg_b) * ct
                for sh_i in (1, 2, 3, 4, 5, 6, 7):
                    wt = (sh_i / 8.0) * 0.92 * ct
                    pal_colors.append((
                        min(255, round(er + (255 - er) * wt)),
                        min(255, round(eg + (255 - eg) * wt)),
                        min(255, round(eb + (255 - eb) * wt)),
                    ))
        pal_path = tmp_dir / "palette.ppm"
        pal_bytes = bytearray()
        for r, g, b in pal_colors[:256]:
            pal_bytes.extend((r, g, b))
        pal_path.write_bytes(f"P6\n{min(256, len(pal_colors))} 1\n255\n".encode("ascii") + bytes(pal_bytes))
        frame_paths.append(pal_path)

        # Assemble optimized looping GIF via ImageMagick:
        # Frame 0 rests 180cs (1.8s), sweep frames play at 3cs (33fps -> ~1.08s sweep).
        cmd = [
            "magick",
            "-loop", "0",
            "-dispose", "none",
            "-delay", "180", str(frame_paths[0]),
            "-delay", "3",
        ]
        cmd.extend(str(p) for p in frame_paths[1:-1])
        cmd.extend(["-treedepth", "8", "+dither", "-remap", str(pal_path), "-layers", "Optimize", str(out_gif)])
        subprocess.run(cmd, check=True)
    finally:
        for p in frame_paths:
            p.unlink(missing_ok=True)
        try:
            tmp_dir.rmdir()
        except OSError:
            pass


def write_theme_preview(bg_src: Path, out_png: Path) -> None:
    tmp_dir = ROOT / "assets"
    bg_1280 = tmp_dir / ".tmp-bg1280.png"
    bg_blur = tmp_dir / ".tmp-bgblur.png"
    frosted = tmp_dir / ".tmp-frosted.png"
    ov_svg = tmp_dir / ".tmp-overlay.svg"
    ov_png = tmp_dir / ".tmp-overlay.png"

    try:
        subprocess.run(
            [
                "magick", str(bg_src),
                "-resize", "1280x720^", "-gravity", "center", "-extent", "1280x720",
                str(bg_1280),
            ],
            check=True,
        )
        subprocess.run(
            ["magick", str(bg_1280), "-blur", "0x10", "-modulate", "82,115,100", str(bg_blur)],
            check=True,
        )
        subprocess.run(
            [
                "magick", str(bg_1280),
                "(", str(bg_blur), "-crop", "780x620+40+56", "+repage", ")", "-geometry", "+40+56", "-composite",
                "(", str(bg_blur), "-crop", "398x620+842+56", "+repage", ")", "-geometry", "+842+56", "-composite",
                str(frosted),
            ],
            check=True,
        )

        # Explicit x coordinates for every column so librsvg never collapses spacing.
        ov_svg.write_text(
            """<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 1280 720">
  <defs>
    <linearGradient id="activeBorder" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#bd93f9" stop-opacity="0.94"/>
      <stop offset="100%" stop-color="#50fa7b" stop-opacity="0.94"/>
    </linearGradient>
    <style>
      .mono { font-family: 'JetBrainsMono Nerd Font', 'JetBrains Mono', monospace; }
    </style>
  </defs>

  <!-- Completely transparent Top Bar (0.0 alpha, height 30) -->
  <rect x="12" y="5" width="22" height="20" rx="2" fill="#bd93f9"/>
  <text x="23" y="20" class="mono" font-size="13" font-weight="700" fill="#21222c" text-anchor="middle">1</text>
  <text x="50" y="20" class="mono" font-size="13" fill="#f8f8f2" text-anchor="middle">2</text>
  <text x="74" y="20" class="mono" font-size="13" fill="#f8f8f2" text-anchor="middle">3</text>
  <text x="98" y="20" class="mono" font-size="13" fill="#7884b4" text-anchor="middle">4</text>
  <text x="122" y="20" class="mono" font-size="13" fill="#7884b4" text-anchor="middle">5</text>

  <!-- Bar center clock -->
  <text x="640" y="20" class="mono" font-size="13" fill="#f8f8f2" text-anchor="middle">Thursday 04:15</text>

  <!-- Bar right indicators (explicit x per item, zero spacing collapse) -->
  <circle cx="1012" cy="15" r="4" fill="#50fa7b"/>
  <text x="1024" y="20" class="mono" font-size="12.5" fill="#f8f8f2">K-OS</text>
  <text x="1074" y="20" class="mono" font-size="12.5" fill="#bd93f9">NET</text>
  <text x="1116" y="20" class="mono" font-size="12.5" fill="#f8f8f2">VOL 72%</text>
  <text x="1192" y="20" class="mono" font-size="12.5" fill="#50fa7b">BAT 100%</text>

  <!-- Active Left Window (Terminal, 0.95 opacity, 45deg purple->green border) -->
  <rect x="40" y="56" width="780" height="620" fill="#282a36" fill-opacity="0.95" stroke="url(#activeBorder)" stroke-width="2.5"/>

  <!-- Prompt 1 -->
  <text x="72"  y="106" class="mono" font-size="16" font-weight="700" fill="#bd93f9">~/Projects/dotfiles/k-os</text>
  <text x="314" y="106" class="mono" font-size="16" font-weight="700" fill="#50fa7b">❯</text>
  <text x="334" y="106" class="mono" font-size="16" fill="#f8f8f2">k-os-brand status</text>

  <text x="72" y="144" class="mono" font-size="15" fill="#7884b4">K-OS Branding Status</text>
  <line x1="72" y1="158" x2="788" y2="158" stroke="#44475a" stroke-width="1"/>

  <!-- Status table with exact fixed columns -->
  <text x="72" y="192" class="mono" font-size="15" fill="#50fa7b">[OK]</text>
  <text x="122" y="192" class="mono" font-size="15" fill="#f8f8f2">OS release</text>
  <text x="320" y="192" class="mono" font-size="15" fill="#bd93f9">PRETTY_NAME="K-OS"</text>

  <text x="72" y="220" class="mono" font-size="15" fill="#50fa7b">[OK]</text>
  <text x="122" y="220" class="mono" font-size="15" fill="#f8f8f2">Limine bootloader</text>
  <text x="320" y="220" class="mono" font-size="15" fill="#bd93f9">K-OS Bootloader</text>

  <text x="72" y="248" class="mono" font-size="15" fill="#50fa7b">[OK]</text>
  <text x="122" y="248" class="mono" font-size="15" fill="#f8f8f2">Initcpio splash</text>
  <text x="320" y="248" class="mono" font-size="15" fill="#8be9fd">/etc/initcpio/install/k-os-splash</text>

  <text x="72" y="276" class="mono" font-size="15" fill="#50fa7b">[OK]</text>
  <text x="122" y="276" class="mono" font-size="15" fill="#f8f8f2">Plymouth theme</text>
  <text x="320" y="276" class="mono" font-size="15" fill="#bd93f9">Theme=k-os</text>

  <text x="72" y="304" class="mono" font-size="15" fill="#50fa7b">[OK]</text>
  <text x="122" y="304" class="mono" font-size="15" fill="#f8f8f2">Theme active</text>
  <text x="320" y="304" class="mono" font-size="15" fill="#50fa7b">K-OS Dracula</text>

  <!-- Prompt 2 -->
  <text x="72"  y="350" class="mono" font-size="16" font-weight="700" fill="#bd93f9">~/Projects/dotfiles/k-os</text>
  <text x="314" y="350" class="mono" font-size="16" font-weight="700" fill="#50fa7b">❯</text>
  <text x="334" y="350" class="mono" font-size="16" fill="#f8f8f2">git status -s</text>

  <text x="80"  y="382" class="mono" font-size="15" fill="#ff5555">M</text>
  <text x="104" y="382" class="mono" font-size="15" fill="#f8f8f2">theme/k-os-dracula/colors.toml</text>

  <text x="80"  y="408" class="mono" font-size="15" fill="#50fa7b">A</text>
  <text x="104" y="408" class="mono" font-size="15" fill="#f8f8f2">theme/k-os-dracula/shell.toml</text>

  <text x="80"  y="434" class="mono" font-size="15" fill="#f1fa8c">!</text>
  <text x="104" y="434" class="mono" font-size="15" fill="#7884b4">2 files staged on</text>
  <text x="268" y="434" class="mono" font-size="15" fill="#ff79c6">main</text>

  <!-- Selection bar -->
  <rect x="72" y="456" width="716" height="30" rx="2" fill="#44475a"/>
  <text x="84" y="476" class="mono" font-size="15" fill="#f8f8f2">selected text on Dracula selection (#44475a)</text>

  <!-- ANSI Palette Swatches (6 cols x 2 rows) -->
  <rect x="72"  y="512" width="106" height="34" rx="2" fill="#ff5555"/>
  <rect x="194" y="512" width="106" height="34" rx="2" fill="#f1fa8c"/>
  <rect x="316" y="512" width="106" height="34" rx="2" fill="#50fa7b"/>
  <rect x="438" y="512" width="106" height="34" rx="2" fill="#8be9fd"/>
  <rect x="560" y="512" width="106" height="34" rx="2" fill="#bd93f9"/>
  <rect x="682" y="512" width="106" height="34" rx="2" fill="#ff79c6"/>

  <rect x="72"  y="554" width="106" height="34" rx="2" fill="#ff6e6e"/>
  <rect x="194" y="554" width="106" height="34" rx="2" fill="#ffffa5"/>
  <rect x="316" y="554" width="106" height="34" rx="2" fill="#69ff94"/>
  <rect x="438" y="554" width="106" height="34" rx="2" fill="#a4ffff"/>
  <rect x="560" y="554" width="106" height="34" rx="2" fill="#d6acff"/>
  <rect x="682" y="554" width="106" height="34" rx="2" fill="#ff92df"/>

  <!-- Bottom token legend -->
  <text x="72"  y="634" class="mono" font-size="14" fill="#bd93f9">accent</text>
  <rect x="136" y="617" width="84" height="24" rx="2" fill="#bd93f9"/>
  <text x="246" y="634" class="mono" font-size="14" fill="#50fa7b">green</text>
  <rect x="302" y="617" width="84" height="24" rx="2" fill="#50fa7b"/>
  <text x="412" y="634" class="mono" font-size="14" fill="#7884b4">surface</text>
  <rect x="484" y="617" width="84" height="24" rx="2" fill="#343746" stroke="#44475a" stroke-width="1"/>

  <!-- Inactive Right Window (0.93 opacity, subtle #44475a border) -->
  <rect x="842" y="56" width="398" height="620" fill="#282a36" fill-opacity="0.93" stroke="#44475a" stroke-width="2"/>

  <text x="872" y="106" class="mono" font-size="14" fill="#7884b4">unfocused window (0.93 opacity)</text>
  <text x="872" y="136" class="mono" font-size="15" fill="#7884b4">muted / comment text</text>
  <text x="872" y="166" class="mono" font-size="15" fill="#f8f8f2">foreground text (#f8f8f2)</text>
  <text x="872" y="196" class="mono" font-size="15" fill="#e6e6de">light foreground (#e6e6de)</text>

  <line x1="872" y1="224" x2="1210" y2="224" stroke="#44475a" stroke-width="1"/>

  <text x="872" y="256" class="mono" font-size="14" fill="#bd93f9">theme/k-os-dracula/colors.toml</text>
  <text x="872" y="288" class="mono" font-size="14" fill="#7884b4">mode</text>
  <text x="972" y="288" class="mono" font-size="14" fill="#7884b4">=</text>
  <text x="992" y="288" class="mono" font-size="14" fill="#f1fa8c">"dark"</text>

  <text x="872" y="314" class="mono" font-size="14" fill="#7884b4">accent</text>
  <text x="972" y="314" class="mono" font-size="14" fill="#7884b4">=</text>
  <text x="992" y="314" class="mono" font-size="14" fill="#bd93f9">"#bd93f9"</text>

  <text x="872" y="340" class="mono" font-size="14" fill="#7884b4">green</text>
  <text x="972" y="340" class="mono" font-size="14" fill="#7884b4">=</text>
  <text x="992" y="340" class="mono" font-size="14" fill="#50fa7b">"#50fa7b"</text>

  <text x="872" y="366" class="mono" font-size="14" fill="#7884b4">background</text>
  <text x="972" y="366" class="mono" font-size="14" fill="#7884b4">=</text>
  <text x="992" y="366" class="mono" font-size="14" fill="#f8f8f2">"#282a36"</text>

  <text x="872" y="392" class="mono" font-size="14" fill="#7884b4">foreground</text>
  <text x="972" y="392" class="mono" font-size="14" fill="#7884b4">=</text>
  <text x="992" y="392" class="mono" font-size="14" fill="#f8f8f2">"#f8f8f2"</text>

  <line x1="872" y1="422" x2="1210" y2="422" stroke="#44475a" stroke-width="1"/>

  <text x="872" y="454" class="mono" font-size="14" fill="#50fa7b">transparency &amp; blur</text>
  <text x="872" y="486" class="mono" font-size="14" fill="#7884b4">top bar</text>
  <text x="972" y="486" class="mono" font-size="14" fill="#7884b4">:</text>
  <text x="992" y="486" class="mono" font-size="14" fill="#f8f8f2">0.00 transparent</text>

  <text x="872" y="512" class="mono" font-size="14" fill="#7884b4">windows</text>
  <text x="972" y="512" class="mono" font-size="14" fill="#7884b4">:</text>
  <text x="992" y="512" class="mono" font-size="14" fill="#f8f8f2">0.96 / 0.93 opacity</text>

  <text x="872" y="538" class="mono" font-size="14" fill="#7884b4">terminals</text>
  <text x="972" y="538" class="mono" font-size="14" fill="#7884b4">:</text>
  <text x="992" y="538" class="mono" font-size="14" fill="#f8f8f2">0.95 / 0.91 opacity</text>

  <text x="872" y="564" class="mono" font-size="14" fill="#7884b4">browsers</text>
  <text x="972" y="564" class="mono" font-size="14" fill="#7884b4">:</text>
  <text x="992" y="564" class="mono" font-size="14" fill="#f8f8f2">1.00 solid opaque</text>
</svg>
""",
            encoding="utf-8",
        )
        subprocess.run(["rsvg-convert", "-w", "1280", "-h", "720", "-o", str(ov_png), str(ov_svg)], check=True)
        subprocess.run(["magick", str(frosted), str(ov_png), "-composite", str(out_png)], check=True)
    finally:
        for p in (bg_1280, bg_blur, frosted, ov_svg, ov_png):
            p.unlink(missing_ok=True)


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
    write_png_assets()
    write_terminal_branding(wm_k + wm_os, em_frame, em_k)
    build_patched_icon_font(em_frame + em_k)

    print("Generated clean solid Dracula Purple & Green K-OS assets.")


if __name__ == "__main__":
    main()
