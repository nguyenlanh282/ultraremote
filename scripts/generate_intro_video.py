#!/usr/bin/env python3
"""Render a 16-second 1080p motion-graphics intro video for Ultra Remote."""
import math
import pathlib
import subprocess
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "apps/homepage/assets"
OUT_DIR.mkdir(parents=True, exist_ok=True)
VIDEO_PATH = OUT_DIR / "ultra-remote-intro.mp4"
POSTER_PATH = OUT_DIR / "ultra-remote-poster.png"
LOGO_PATH = ROOT / "docs/images/ultra-remote-logo-preview.png"

W, H = 1920, 1080
FPS = 30
DURATION = 16.0
TOTAL_FRAMES = int(FPS * DURATION)


def load_font(size: int, bold: bool = False, mono: bool = False) -> ImageFont.FreeTypeFont:
    if mono:
        candidates = [
            "/System/Library/Fonts/SFNSMono.ttf",
            "/System/Library/Fonts/Menlo.ttc",
        ]
    elif bold:
        candidates = [
            "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
            "/System/Library/Fonts/SFNS.ttf",
            "/System/Library/Fonts/HelveticaNeue.ttc",
        ]
    else:
        candidates = [
            "/System/Library/Fonts/SFNS.ttf",
            "/System/Library/Fonts/Supplemental/Arial.ttf",
            "/System/Library/Fonts/HelveticaNeue.ttc",
        ]
    for path in candidates:
        if pathlib.Path(path).exists():
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                continue
    return ImageFont.load_default()


def clamp01(x: float) -> float:
    return max(0.0, min(1.0, x))


def ease_out_cubic(x: float) -> float:
    x = clamp01(x)
    return 1.0 - (1.0 - x) ** 3


def ease_out_expo(x: float) -> float:
    x = clamp01(x)
    return 1.0 if x >= 1.0 else 1.0 - (2.0 ** (-10.0 * x))


def ease_in_out(x: float) -> float:
    x = clamp01(x)
    return 3 * x * x - 2 * x * x * x


def make_base_bg() -> Image.Image:
    """Create rich dark control-room base backdrop with architectural grid."""
    img = Image.new("RGBA", (W, H), (7, 11, 20, 255))
    # Subtle vertical gradient
    grad = Image.new("RGBA", (1, H))
    gpx = grad.load()
    for y in range(H):
        t = y / (H - 1)
        r = int(7 + (11 - 7) * t)
        g = int(11 + (20 - 11) * t)
        b = int(20 + (38 - 20) * t)
        gpx[0, y] = (r, g, b, 255)
    img.paste(grad.resize((W, H)), (0, 0))

    # Subtle cobalt + cyan atmospheric pools
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([W * 0.10, -H * 0.25, W * 0.72, H * 0.55], fill=(37, 99, 235, 38))
    gd.ellipse([W * 0.45, H * 0.45, W * 1.10, H * 1.25], fill=(6, 182, 212, 28))
    glow = glow.filter(ImageFilter.GaussianBlur(radius=140))
    img = Image.alpha_composite(img, glow)

    # Architectural fine grid
    grid = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(grid)
    step = 80
    for x in range(0, W, step):
        dr.line([(x, 0), (x, H)], fill=(148, 163, 184, 14), width=1)
    for y in range(0, H, step):
        dr.line([(0, y), (W, y)], fill=(148, 163, 184, 14), width=1)
    img = Image.alpha_composite(img, grid)
    return img


def draw_rounded_card(draw: ImageDraw.ImageDraw, box, radius=24, fill=(15, 23, 42, 225), outline=(51, 65, 85, 190), width=2):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def draw_pill(draw: ImageDraw.ImageDraw, cx: int, y: int, text: str, font, bg=(37, 99, 235, 36), outline=(56, 189, 248, 130), fg=(186, 230, 253, 255)):
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    px, py = 24, 11
    box = [cx - tw // 2 - px, y, cx + tw // 2 + px, y + th + py * 2]
    draw.rounded_rectangle(box, radius=999, fill=bg, outline=outline, width=2)
    draw.text((cx - tw // 2, y + py - bbox[1]), text, font=font, fill=fg)


def draw_centered_text(draw: ImageDraw.ImageDraw, cx: int, y: int, text: str, font, fill):
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    draw.text((cx - tw // 2, y), text, font=font, fill=fill)


def prepare_logo(size: int) -> Image.Image:
    raw = Image.open(LOGO_PATH).convert("RGBA").resize((size, size), Image.Resampling.LANCZOS)
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, size - 1, size - 1], radius=int(size * 0.22), fill=255)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    out.paste(raw, (0, 0), mask)
    return out


def render_frame(t: float, base_bg: Image.Image, logo_lg: Image.Image, logo_sm: Image.Image, fonts: dict) -> Image.Image:
    frame = base_bg.copy()
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    # Top subtle brand chrome on scenes 2-4
    if 3.4 <= t <= 14.1:
        alpha_bar = int(255 * clamp01(min((t - 3.4) / 0.4, (14.1 - t) / 0.4)))
        if alpha_bar > 5:
            sm = logo_sm.copy()
            sm.putalpha(sm.split()[3].point(lambda a: int(a * alpha_bar / 255)))
            overlay.paste(sm, (80, 44), sm)
            draw.text((134, 52), "Ultra Remote", font=fonts["bar"], fill=(241, 245, 249, alpha_bar))
            draw.text((W - 320, 56), "ultraremote.app", font=fonts["mono_sm"], fill=(56, 189, 248, alpha_bar))

    # --- SCENE 1: 0.0 - 3.5s Brand Reveal ---
    if t < 3.6:
        fade_out = 1.0 - ease_in_out((t - 3.0) / 0.55) if t > 3.0 else 1.0
        p1 = ease_out_expo(t / 0.9)
        p2 = ease_out_cubic((t - 0.35) / 0.75)
        p3 = ease_out_cubic((t - 0.75) / 0.75)

        a1 = int(255 * p1 * fade_out)
        a2 = int(255 * p2 * fade_out)
        a3 = int(255 * p3 * fade_out)

        # Logo with scale + slide
        sc = 0.84 + 0.16 * p1
        lsz = max(8, int(210 * sc))
        lg = logo_lg.resize((lsz, lsz), Image.Resampling.LANCZOS)
        lg.putalpha(lg.split()[3].point(lambda a: int(a * a1 / 255)))
        ly = int(230 + (1.0 - p1) * 32)
        overlay.paste(lg, (W // 2 - lsz // 2, ly), lg)

        draw_centered_text(draw, W // 2, int(480 + (1 - p2) * 28), "Ultra Remote", fonts["h1"], (248, 250, 252, a2))
        draw_centered_text(draw, W // 2, int(598 + (1 - p3) * 20), "Điều khiển máy tính từ xa siêu tốc · Đa nền tảng · Tự chủ máy chủ", fonts["sub"], (148, 163, 184, a3))
        if a3 > 10:
            draw_pill(draw, W // 2, int(688 + (1 - p3) * 18), "https://ultraremote.app/", fonts["mono_md"],
                      bg=(37, 99, 235, int(45 * a3 / 255)), outline=(56, 189, 248, int(150 * a3 / 255)), fg=(186, 230, 253, a3))

    # --- SCENE 2: 3.4 - 7.6s Instant P2P Connection Demo ---
    if 3.4 <= t < 7.7:
        lt = t - 3.4
        enter = ease_out_expo(lt / 0.65)
        leave = 1.0 - ease_in_out((t - 7.1) / 0.55) if t > 7.1 else 1.0
        vis = enter * leave
        A = int(255 * vis)

        draw.text((80, 126), "01 / KẾT NỐI P2P TỨC THÌ", font=fonts["eyebrow"], fill=(56, 189, 248, A))
        draw.text((80, 162), "Nhập mã thiết bị 9 chữ số — kết nối trong chớp mắt", font=fonts["h2"], fill=(248, 250, 252, A))

        # Left card: Controller window
        lx = int(80 - (1 - enter) * 60)
        draw_rounded_card(draw, [lx, 270, lx + 740, 820], radius=24, fill=(13, 21, 38, int(240 * vis)), outline=(51, 65, 85, int(200 * vis)))
        # Window dots
        for i, col in enumerate([(239, 68, 68), (245, 158, 11), (34, 197, 94)]):
            draw.ellipse([lx + 26 + i * 24, 296, lx + 40 + i * 24, 310], fill=(*col, A))
        draw.text((lx + 115, 293), "Ultra Remote · Máy điều khiển", font=fonts["mono_sm"], fill=(148, 163, 184, A))
        draw.line([(lx, 336), (lx + 740, 336)], fill=(51, 65, 85, int(150 * vis)), width=1)

        # Input field with typing animation
        draw.text((lx + 44, 380), "ID thiết bị từ xa", font=fonts["label"], fill=(148, 163, 184, A))
        draw_rounded_card(draw, [lx + 44, 422, lx + 696, 502], radius=14, fill=(7, 11, 20, A), outline=(37, 99, 235, A), width=2)
        full_id = "842 910 375"
        typed_n = int(clamp01((lt - 0.5) / 1.1) * len(full_id))
        draw.text((lx + 68, 443), full_id[:typed_n] + ("|" if typed_n < len(full_id) else ""), font=fonts["mono_lg"], fill=(248, 250, 252, A))

        # Connect button
        connected = lt >= 1.95
        btn_fill = (16, 185, 129, A) if connected else (37, 99, 235, A)
        draw_rounded_card(draw, [lx + 44, 536, lx + 696, 612], radius=14, fill=btn_fill, outline=btn_fill, width=0)
        btn_txt = "Đã kết nối P2P · 14 ms" if connected else "Kết nối ngay"
        draw_centered_text(draw, lx + 370, 557, btn_txt, fonts["btn"], (255, 255, 255, A))

        # Telemetry metrics row
        metrics = [("ĐỘ TRỄ", "14 ms"), ("KHUNG HÌNH", "60 FPS"), ("CODEC", "AV1 / H.265"), ("MÃ HÓA", "DTLS-SRTP")]
        for idx, (k, v) in enumerate(metrics):
            mx = lx + 44 + idx * 166
            draw_rounded_card(draw, [mx, 654, mx + 152, 774], radius=14, fill=(19, 30, 52, A), outline=(51, 65, 85, int(160 * vis)), width=1)
            draw.text((mx + 16, 676), k, font=fonts["tiny"], fill=(148, 163, 184, A))
            draw.text((mx + 16, 712), v, font=fonts["mono_sm"], fill=(56, 189, 248, A) if connected else (203, 213, 225, A))

        # Animated connection beam between left and right windows
        if lt > 1.75:
            bp = ease_out_expo((lt - 1.75) / 0.55)
            bx0, bx1, by = lx + 742, 1080, 545
            cur_x = int(bx0 + (bx1 - bx0) * bp)
            draw.line([(bx0, by), (cur_x, by)], fill=(6, 182, 212, A), width=5)
            draw.ellipse([cur_x - 8, by - 8, cur_x + 8, by + 8], fill=(186, 230, 253, A))

        # Right card: Remote Desktop live stream preview
        rx = int(1080 + (1 - enter) * 60)
        draw_rounded_card(draw, [rx, 270, rx + 760, 820], radius=24, fill=(13, 21, 38, int(240 * vis)), outline=(6, 182, 212, A) if connected else (51, 65, 85, int(200 * vis)), width=2)
        draw.text((rx + 32, 293), "MacBook Pro Studio · 2560×1440 · P2P Trực tiếp", font=fonts["mono_sm"], fill=(186, 230, 253, A) if connected else (100, 116, 139, A))
        draw.line([(rx, 336), (rx + 760, 336)], fill=(51, 65, 85, int(150 * vis)), width=1)

        # Simulated remote IDE/workspace inside remote screen
        screen_alpha = int(A * (1.0 if connected else 0.35))
        draw_rounded_card(draw, [rx + 28, 362, rx + 732, 788], radius=16, fill=(9, 15, 28, screen_alpha), outline=(30, 41, 59, screen_alpha), width=1)
        # Code / dashboard blocks inside remote screen
        draw_rounded_card(draw, [rx + 50, 386, rx + 240, 764], radius=10, fill=(15, 23, 42, screen_alpha), outline=(30, 41, 59, screen_alpha), width=1)
        for row in range(6):
            w_bar = 110 + (row * 27) % 65
            draw.rounded_rectangle([rx + 68, 414 + row * 46, rx + 68 + w_bar, 428 + row * 46], radius=6, fill=(51, 65, 85, screen_alpha))
        # Main remote canvas chart + cards
        draw_rounded_card(draw, [rx + 264, 386, rx + 708, 560], radius=12, fill=(17, 29, 52, screen_alpha), outline=(37, 99, 235, int(screen_alpha * 0.6)), width=1)
        draw.text((rx + 286, 408), "WebRTC Hardware Pipeline", font=fonts["label"], fill=(186, 230, 253, screen_alpha))
        # Animated waveform bars
        for b in range(14):
            bh = int(38 + 38 * math.sin(lt * 4.5 + b * 0.55) ** 2)
            bx = rx + 288 + b * 28
            draw.rounded_rectangle([bx, 536 - bh, bx + 16, 536], radius=4, fill=(6, 182, 212, screen_alpha))
        draw_rounded_card(draw, [rx + 264, 582, rx + 476, 764], radius=12, fill=(15, 23, 42, screen_alpha), outline=(51, 65, 85, screen_alpha), width=1)
        draw.text((rx + 284, 608), "Truyền tệp", font=fonts["label"], fill=(226, 232, 240, screen_alpha))
        draw.text((rx + 284, 650), "124 MB/s", font=fonts["mono_md"], fill=(52, 211, 153, screen_alpha))
        draw_rounded_card(draw, [rx + 496, 582, rx + 708, 764], radius=12, fill=(15, 23, 42, screen_alpha), outline=(51, 65, 85, screen_alpha), width=1)
        draw.text((rx + 516, 608), "Bảng nhớ tạm", font=fonts["label"], fill=(226, 232, 240, screen_alpha))
        draw.text((rx + 516, 650), "Đồng bộ tức thì", font=fonts["mono_sm"], fill=(56, 189, 248, screen_alpha))

    # --- SCENE 3: 7.5 - 11.6s DeskHub Multi-Screen & Cross-Platform ---
    if 7.5 <= t < 11.7:
        lt = t - 7.5
        enter = ease_out_expo(lt / 0.65)
        leave = 1.0 - ease_in_out((t - 11.1) / 0.55) if t > 11.1 else 1.0
        vis = enter * leave
        A = int(255 * vis)

        draw.text((80, 126), "02 / DESKHUB & ĐA NỀN TẢNG", font=fonts["eyebrow"], fill=(56, 189, 248, A))
        draw.text((80, 162), "Quản trị nhiều màn hình cùng lúc trên mọi hệ điều hành", font=fonts["h2"], fill=(248, 250, 252, A))

        # 2x2 DeskHub Wall
        tiles = [
            ("macOS Studio · M4 Max", "2560×1440 · 60 fps · P2P", (37, 99, 235)),
            ("Windows Workstation · RTX", "3840×2160 · AV1 · 12 ms", (6, 182, 212)),
            ("Ubuntu Server · Headless", "1920×1080 · Xvfb · 19 ms", (16, 185, 129)),
            ("Web & Mobile · iOS / Android", "Không cần cài đặt · WebRTC", (99, 102, 241)),
        ]
        active_idx = int((lt * 1.15) % 4)
        for i, (title, sub, col) in enumerate(tiles):
            col_i = i % 2
            row_i = i // 2
            stagger = ease_out_cubic((lt - i * 0.12) / 0.55)
            tx = 80 + col_i * 895
            ty = int(265 + row_i * 305 + (1 - stagger) * 35)
            is_active = (i == active_idx)
            outline = (*col, A) if is_active else (51, 65, 85, int(190 * vis))
            draw_rounded_card(draw, [tx, ty, tx + 865, ty + 275], radius=22, fill=(13, 21, 38, int(238 * vis)), outline=outline, width=3 if is_active else 2)
            # Status dot
            draw.ellipse([tx + 28, ty + 32, tx + 42, ty + 46], fill=(52, 211, 153, A))
            draw.text((tx + 56, ty + 24), title, font=fonts["card_h"], fill=(248, 250, 252, A))
            draw.text((tx + 56, ty + 68), sub, font=fonts["mono_sm"], fill=(148, 163, 184, A))
            # Mini screen visualization inside each DeskHub tile
            draw_rounded_card(draw, [tx + 28, ty + 114, tx + 837, ty + 248], radius=12, fill=(8, 13, 24, A), outline=(30, 41, 59, A), width=1)
            for k in range(3):
                bx = tx + 50 + k * 255
                draw_rounded_card(draw, [bx, ty + 134, bx + 235, ty + 228], radius=10, fill=(17, 27, 48, A), outline=(*col, int(130 * vis)), width=1)
                prog = 0.35 + 0.55 * (0.5 + 0.5 * math.sin(lt * 2.6 + i + k))
                draw.rounded_rectangle([bx + 18, ty + 194, bx + 18 + int(198 * prog), ty + 206], radius=6, fill=(*col, A))

        # Platform strip at bottom
        platforms = ["Windows", "macOS", "Linux", "iOS", "Android", "HarmonyOS", "Web Client"]
        px_start = 80
        for p_idx, pname in enumerate(platforms):
            pw = 236
            px = px_start + p_idx * 254
            draw_rounded_card(draw, [px, 902, px + pw, 962], radius=12, fill=(15, 23, 42, A), outline=(51, 65, 85, int(180 * vis)), width=1)
            draw_centered_text(draw, px + pw // 2, 918, pname, fonts["label"], (226, 232, 240, A))

    # --- SCENE 4: 11.5 - 14.1s AI MCP, CLI, Self-Host Docker & Privacy ---
    if 11.5 <= t < 14.2:
        lt = t - 11.5
        enter = ease_out_expo(lt / 0.6)
        leave = 1.0 - ease_in_out((t - 13.65) / 0.5) if t > 13.65 else 1.0
        vis = enter * leave
        A = int(255 * vis)

        draw.text((80, 126), "03 / AI AGENT MCP · CLI · TỰ CHỦ MÁY CHỦ", font=fonts["eyebrow"], fill=(56, 189, 248, A))
        draw.text((80, 162), "Dành cho đội ngũ kỹ thuật, vận hành và tự động hóa AI", font=fonts["h2"], fill=(248, 250, 252, A))

        # Left terminal card (CLI + MCP)
        lx = int(80 - (1 - enter) * 40)
        draw_rounded_card(draw, [lx, 270, lx + 860, 880], radius=24, fill=(10, 16, 30, int(245 * vis)), outline=(51, 65, 85, A), width=2)
        draw.text((lx + 32, 296), "Terminal CLI & AI MCP Server", font=fonts["mono_sm"], fill=(56, 189, 248, A))
        draw.line([(lx, 340), (lx + 860, 340)], fill=(51, 65, 85, int(150 * vis)), width=1)

        term_lines = [
            ("$ npx @ultraremote/cli 842910375", (248, 250, 252)),
            ("✓ Kết nối tới api.ultraremote.app:9099 (DTLS-SRTP)", (52, 211, 153)),
            ("✓ P2P đã thiết lập · Độ trễ 14 ms · 60 FPS", (52, 211, 153)),
            ("", (148, 163, 184)),
            ("# Điều khiển máy tính bằng AI Agent qua MCP", (100, 116, 139)),
            ("$ ultraremote-mcp --server api.ultraremote.app", (186, 230, 253)),
            ("→ Tool: capture_screen, click, type_text, transfer_file", (148, 163, 184)),
            ("✓ Sẵn sàng kết nối Claude / Codex / Antigravity", (56, 189, 248)),
        ]
        visible_lines = int(clamp01(lt / 1.3) * len(term_lines)) + 1
        for idx, (line, col) in enumerate(term_lines[:visible_lines]):
            draw.text((lx + 36, 378 + idx * 54), line, font=fonts["mono_sm"], fill=(*col, A))

        # Right card: Self-Host & Security stack
        rx = int(980 + (1 - enter) * 40)
        features = [
            ("Docker Self-Host tại api.ultraremote.app", "Signaling + Coturn TURN + chứng chỉ TLS tự động cho IP/Domain", (37, 99, 235)),
            ("Bảo mật Màn hình riêng tư", "Tự làm đen màn hình máy từ xa & tự khóa máy khi ngắt kết nối", (6, 182, 212)),
            ("Tiếng Việt đầy đủ (13 ngôn ngữ)", "1.099 chuỗi bản địa hóa cho Desktop, iOS, Android, HarmonyOS & Web", (16, 185, 129)),
        ]
        for idx, (ftitle, fdesc, fcol) in enumerate(features):
            fy = 270 + idx * 210
            draw_rounded_card(draw, [rx, fy, rx + 860, fy + 186], radius=22, fill=(13, 21, 38, int(240 * vis)), outline=(*fcol, int(190 * vis)), width=2)
            draw.rounded_rectangle([rx + 28, fy + 34, rx + 36, fy + 152], radius=4, fill=(*fcol, A))
            draw.text((rx + 60, fy + 40), ftitle, font=fonts["card_h"], fill=(248, 250, 252, A))
            draw.text((rx + 60, fy + 98), fdesc, font=fonts["body_sm"], fill=(148, 163, 184, A))

    # --- SCENE 5: 14.0 - 16.0s Clean Outro CTA ---
    if t >= 14.0:
        lt = t - 14.0
        p = ease_out_expo(lt / 0.7)
        A = int(255 * p)
        lg = logo_lg.resize((190, 190), Image.Resampling.LANCZOS)
        lg.putalpha(lg.split()[3].point(lambda a: int(a * A / 255)))
        overlay.paste(lg, (W // 2 - 95, int(250 + (1 - p) * 24)), lg)
        draw_centered_text(draw, W // 2, int(476 + (1 - p) * 20), "Ultra Remote", fonts["h1"], (248, 250, 252, A))
        draw_centered_text(draw, W // 2, int(590 + (1 - p) * 18), "Nhanh · Bảo mật · Tự chủ hoàn toàn", fonts["sub"], (148, 163, 184, A))
        draw_pill(draw, W // 2, int(676 + (1 - p) * 14), "https://ultraremote.app/", fonts["mono_md"],
                  bg=(37, 99, 235, int(60 * p)), outline=(56, 189, 248, int(200 * p)), fg=(240, 249, 255, A))

    return Image.alpha_composite(frame, overlay).convert("RGB")


def main() -> None:
    base_bg = make_base_bg()
    logo_lg = prepare_logo(240)
    logo_sm = prepare_logo(40)
    fonts = {
        "h1": load_font(86, bold=True),
        "h2": load_font(46, bold=True),
        "sub": load_font(30, bold=False),
        "eyebrow": load_font(20, bold=True, mono=True),
        "card_h": load_font(30, bold=True),
        "body_sm": load_font(22, bold=False),
        "label": load_font(22, bold=True),
        "btn": load_font(26, bold=True),
        "bar": load_font(24, bold=True),
        "tiny": load_font(15, bold=True, mono=True),
        "mono_sm": load_font(20, bold=False, mono=True),
        "mono_md": load_font(26, bold=True, mono=True),
        "mono_lg": load_font(38, bold=True, mono=True),
    }

    # Save crisp hero poster frame (Scene 2 connected state at t=5.8s)
    poster = render_frame(5.8, base_bg, logo_lg, logo_sm, fonts)
    poster.save(POSTER_PATH, "PNG", optimize=True)
    print("Saved poster:", POSTER_PATH)

    # Render video with pleasant warm ambient pad audio synthesized via ffmpeg
    cmd = [
        "ffmpeg", "-y",
        "-f", "rawvideo", "-vcodec", "rawvideo",
        "-s", f"{W}x{H}", "-pix_fmt", "rgb24", "-r", str(FPS),
        "-i", "-",
        "-f", "lavfi", "-t", str(DURATION),
        "-i", "aevalsrc=0.06*(sin(2*PI*220*t)+0.5*sin(2*PI*329.63*t)+0.4*sin(2*PI*440*t)+0.25*sin(2*PI*659.25*t)*(0.5+0.5*sin(2*PI*0.25*t))):s=44100:c=stereo",
        "-af", f"afade=t=in:st=0:d=1.2,afade=t=out:st={DURATION-1.5}:d=1.5",
        "-c:v", "libx264", "-preset", "medium", "-crf", "22", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "128k",
        "-movflags", "+faststart",
        str(VIDEO_PATH),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    assert proc.stdin is not None
    try:
        for f in range(TOTAL_FRAMES):
            img = render_frame(f / FPS, base_bg, logo_lg, logo_sm, fonts)
            proc.stdin.write(img.tobytes())
        proc.stdin.close()
        stderr = proc.stderr.read().decode("utf-8", errors="ignore") if proc.stderr else ""
        ret = proc.wait()
        if ret != 0:
            print("FFmpeg failed:", stderr[-1000:], file=sys.stderr)
            sys.exit(ret)
    finally:
        if proc.poll() is None:
            proc.kill()

    size_mb = VIDEO_PATH.stat().st_size / (1024 * 1024)
    print(f"Rendered intro video: {VIDEO_PATH} ({size_mb:.2f} MB)")


if __name__ == "__main__":
    main()
