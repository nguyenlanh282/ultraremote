#!/usr/bin/env python3
"""Generate Ultra Remote brand icons and banners across all platforms.

Usage:
  python3 scripts/generate_brand_assets.py
  python3 scripts/generate_brand_assets.py --source /path/to/custom_1024.png
"""
import argparse
import math
import shutil
import subprocess
import tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[1]


def render_default_logo(size: int = 1024, circular: bool = False, opaque: bool = False) -> Image.Image:
    """Render a crisp supersampled Ultra Remote icon."""
    ss = 2
    s = size * ss
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))

    # Build diagonal gradient background (#0F172A -> #1D4ED8 -> #06B6D4)
    grad = Image.new("RGBA", (s, s), (0, 0, 0, 255))
    px = grad.load()
    c0 = (15, 23, 42)
    c1 = (29, 78, 216)
    c2 = (6, 182, 212)
    denom = float(2 * (s - 1))
    for y in range(s):
        for x in range(s):
            t = (x + y) / denom
            if t < 0.55:
                k = t / 0.55
                r = int(c0[0] + (c1[0] - c0[0]) * k)
                g = int(c0[1] + (c1[1] - c0[1]) * k)
                b = int(c0[2] + (c1[2] - c0[2]) * k)
            else:
                k = (t - 0.55) / 0.45
                r = int(c1[0] + (c2[0] - c1[0]) * k)
                g = int(c1[1] + (c2[1] - c1[1]) * k)
                b = int(c1[2] + (c2[2] - c1[2]) * k)
            px[x, y] = (r, g, b, 255)

    # Mask for rounded square, circle, or full square (iOS/Android opaque icon)
    mask = Image.new("L", (s, s), 255 if opaque else 0)
    mdraw = ImageDraw.Draw(mask)
    pad = int(s * 0.04) if not opaque else 0
    if circular:
        mdraw.ellipse([pad, pad, s - pad, s - pad], fill=255)
    elif not opaque:
        radius = int(s * 0.22)
        mdraw.rounded_rectangle([pad, pad, s - pad, s - pad], radius=radius, fill=255)

    img.paste(grad, (0, 0), mask)

    # Subtle ambient glow ring inside icon
    glow = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(glow)
    gdraw.ellipse(
        [int(s * 0.14), int(s * 0.06), int(s * 0.86), int(s * 0.62)],
        fill=(56, 189, 248, 55),
    )
    glow = glow.filter(ImageFilter.GaussianBlur(radius=int(s * 0.08)))
    img = Image.alpha_composite(img, Image.composite(glow, Image.new("RGBA", (s, s), (0, 0, 0, 0)), mask))

    draw = ImageDraw.Draw(img)

    # Subtle inner border highlight
    if not opaque and not circular:
        bpad = int(s * 0.055)
        draw.rounded_rectangle(
            [bpad, bpad, s - bpad, s - bpad],
            radius=int(s * 0.205),
            outline=(255, 255, 255, 48),
            width=max(2, int(s * 0.008)),
        )

    # Stylized monitor frame (outer clean rounded rectangle)
    mx0, my0 = int(s * 0.20), int(s * 0.23)
    mx1, my1 = int(s * 0.80), int(s * 0.66)
    stroke = max(4, int(s * 0.052))
    draw.rounded_rectangle(
        [mx0, my0, mx1, my1],
        radius=int(s * 0.085),
        outline=(255, 255, 255, 245),
        width=stroke,
    )

    # Monitor stand & base
    cx = s // 2
    stand_w = int(s * 0.058)
    stand_top = my1 - int(stroke * 0.25)
    stand_bot = int(s * 0.77)
    draw.rectangle([cx - stand_w // 2, stand_top, cx + stand_w // 2, stand_bot], fill=(255, 255, 255, 240))
    base_w = int(s * 0.30)
    base_h = int(s * 0.052)
    draw.rounded_rectangle(
        [cx - base_w // 2, stand_bot - base_h // 2, cx + base_w // 2, stand_bot + base_h // 2],
        radius=base_h // 2,
        fill=(255, 255, 255, 245),
    )

    # Bidirectional ultra-fast link arrows inside monitor (cyan-white accent)
    # Upper-right arrow ->
    ay1 = int(s * 0.39)
    ax_l = int(s * 0.34)
    ax_r = int(s * 0.65)
    aw = max(3, int(s * 0.044))
    head = int(s * 0.078)
    draw.rounded_rectangle([ax_l, ay1 - aw // 2, ax_r - head // 2, ay1 + aw // 2], radius=aw // 2, fill=(186, 230, 253, 255))
    draw.polygon([(ax_r, ay1), (ax_r - head, ay1 - head * 0.72), (ax_r - head, ay1 + head * 0.72)], fill=(186, 230, 253, 255))

    # Lower-left arrow <-
    ay2 = int(s * 0.51)
    ax_l2 = int(s * 0.35)
    ax_r2 = int(s * 0.66)
    draw.rounded_rectangle([ax_l2 + head // 2, ay2 - aw // 2, ax_r2, ay2 + aw // 2], radius=aw // 2, fill=(255, 255, 255, 255))
    draw.polygon([(ax_l2, ay2), (ax_l2 + head, ay2 - head * 0.72), (ax_l2 + head, ay2 + head * 0.72)], fill=(255, 255, 255, 255))

    out = img.resize((size, size), Image.Resampling.LANCZOS)
    if opaque:
        return out.convert("RGB")
    return out


def make_circle(src: Image.Image, size: int) -> Image.Image:
    im = src.convert("RGBA").resize((size, size), Image.Resampling.LANCZOS)
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, size - 1, size - 1], fill=255)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    out.paste(im, (0, 0), mask)
    return out


def generate_icns(master: Image.Image, target: Path) -> None:
    with tempfile.TemporaryDirectory() as td:
        iconset = Path(td) / "ultra_remote.iconset"
        iconset.mkdir()
        specs = [
            ("icon_16x16.png", 16),
            ("icon_16x16@2x.png", 32),
            ("icon_32x32.png", 32),
            ("icon_32x32@2x.png", 64),
            ("icon_128x128.png", 128),
            ("icon_128x128@2x.png", 256),
            ("icon_256x256.png", 256),
            ("icon_256x256@2x.png", 512),
            ("icon_512x512.png", 512),
            ("icon_512x512@2x.png", 1024),
        ]
        for fname, sz in specs:
            master.resize((sz, sz), Image.Resampling.LANCZOS).save(iconset / fname, "PNG")
        subprocess.run(["iconutil", "-c", "icns", str(iconset), "-o", str(target)], check=True)


def write_svgs() -> None:
    # macOS template status bar icon (18x18 monochrome)
    status_svg = """<svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 36 36">
  <rect x="4" y="6" width="28" height="19" rx="4" fill="none" stroke="#000" stroke-width="3.2"/>
  <rect x="16" y="25" width="4" height="4.5" fill="#000"/>
  <rect x="11" y="28.5" width="14" height="3" rx="1.5" fill="#000"/>
  <path d="M11 13.5h9v-2.2l4.5 3.4-4.5 3.4v-2.2h-9z" fill="#000"/>
  <path d="M25 18.5h-9v-2.2l-4.5 3.4 4.5 3.4v-2.2h9z" fill="#000"/>
</svg>
"""
    (ROOT / "apps/desktop/resources/macos/status_item.svg").write_text(status_svg, encoding="utf-8")

    # Docs banner SVG (used in README)
    banner_svg = """<svg xmlns="http://www.w3.org/2000/svg" width="520" height="110" viewBox="0 0 520 110">
  <defs>
    <linearGradient id="ur-bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0F172A"/>
      <stop offset="55%" stop-color="#1D4ED8"/>
      <stop offset="100%" stop-color="#06B6D4"/>
    </linearGradient>
    <linearGradient id="ur-text" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#1D4ED8"/>
      <stop offset="100%" stop-color="#06B6D4"/>
    </linearGradient>
  </defs>
  <g transform="translate(10, 11)">
    <rect x="0" y="0" width="88" height="88" rx="20" fill="url(#ur-bg)"/>
    <rect x="18" y="20" width="52" height="37" rx="7" fill="none" stroke="#FFFFFF" stroke-width="4.8"/>
    <rect x="41.5" y="57" width="5" height="9" fill="#FFFFFF"/>
    <rect x="31" y="65" width="26" height="4.8" rx="2.4" fill="#FFFFFF"/>
    <path d="M30 34.5h19v-3.5l7.5 5.5-7.5 5.5v-3.5H30z" fill="#BAE6FD"/>
    <path d="M58 44.5H39V41l-7.5 5.5L39 52v-3.5h19z" fill="#FFFFFF"/>
  </g>
  <text x="120" y="69" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Inter, Roboto, sans-serif" font-size="48" font-weight="800" letter-spacing="-0.5" fill="#0F172A">Ultra <tspan fill="url(#ur-text)">Remote</tspan></text>
</svg>
"""
    (ROOT / "docs/images/ultra-remote-banner.svg").write_text(banner_svg, encoding="utf-8")
    # Also update crossdesk-banner.svg so any remaining doc references show Ultra Remote
    (ROOT / "docs/images/crossdesk-banner.svg").write_text(banner_svg, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=None, help="Optional 1024x1024 PNG icon to use instead of generated default")
    args = parser.parse_args()

    if args.source:
        master_rgba = Image.open(args.source).convert("RGBA").resize((1024, 1024), Image.Resampling.LANCZOS)
        master_rgb = Image.new("RGB", (1024, 1024), (15, 23, 42))
        master_rgb.paste(master_rgba, mask=master_rgba.split()[3])
        circle_180 = make_circle(master_rgba, 180)
    else:
        master_rgba = render_default_logo(1024, circular=False, opaque=False)
        master_rgb = render_default_logo(1024, circular=False, opaque=True)
        circle_180 = render_default_logo(180, circular=True, opaque=False)

    # 1. Linux desktop icons
    for sz in [16, 24, 32, 48, 64, 96, 128, 256, 512]:
        out = ROOT / f"apps/desktop/resources/linux/crossdesk_{sz}x{sz}.png"
        master_rgba.resize((sz, sz), Image.Resampling.LANCZOS).save(out, "PNG")

    # 2. Windows ICO
    ico_path = ROOT / "apps/desktop/resources/windows/crossdesk.ico"
    master_rgba.save(ico_path, format="ICO", sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])

    # 3. macOS ICNS
    generate_icns(master_rgba, ROOT / "apps/desktop/resources/macos/crossdesk.icns")

    # 4. Android brand icon
    master_rgb.save(ROOT / "apps/android/app/src/main/res/drawable-nodpi/mobile_brand.png", "PNG")

    # 5. iOS AppIcon
    master_rgb.save(ROOT / "apps/ios/CrossDeskMobile/Assets.xcassets/AppIcon.appiconset/CrossDeskAppIcon-1024.png", "PNG")

    # 6. HarmonyOS app_icon
    master_rgba.resize((256, 256), Image.Resampling.LANCZOS).save(
        ROOT / "apps/harmony/AppScope/resources/base/media/app_icon.png", "PNG"
    )

    # 7. MCP UI icon
    mcp_icon = ROOT / "apps/mcp/ui/assets/crossdesk.png"
    if mcp_icon.parent.exists():
        master_rgba.resize((128, 128), Image.Resampling.LANCZOS).save(mcp_icon, "PNG")

    # 8. Web Client icons + favicon
    web_icons = ROOT / "apps/web/icons"
    if web_icons.exists():
        for sz in [120, 152, 167, 180]:
            master_rgba.resize((sz, sz), Image.Resampling.LANCZOS).save(
                web_icons / f"crossdesk-{sz}-square.png", "PNG"
            )
        circle_180.save(web_icons / "crossdesk-180-circle.png", "PNG")
        master_rgba.save(
            ROOT / "apps/web/favicon.ico",
            format="ICO",
            sizes=[(16, 16), (32, 32), (48, 48), (64, 64)],
        )
        # Remove sponsor icons from web client
        for sp in ["hualongai.webp", "zhenapi.webp"]:
            p = web_icons / sp
            if p.exists():
                p.unlink()

    # 9. SVGs
    write_svgs()
    print("Generated all Ultra Remote brand icons, .icns, .ico, and banner SVGs successfully.")


if __name__ == "__main__":
    main()
