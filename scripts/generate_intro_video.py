#!/usr/bin/env python3
"""Render a 1080p motion-graphics intro video with synced Vietnamese neural voiceover for Ultra Remote."""
import json
import math
import pathlib
import subprocess
import sys
import tempfile
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "apps/homepage/assets"
OUT_DIR.mkdir(parents=True, exist_ok=True)
VIDEO_PATH = OUT_DIR / "ultra-remote-intro.mp4"
POSTER_PATH = OUT_DIR / "ultra-remote-poster.png"
LOGO_PATH = ROOT / "docs/images/ultra-remote-logo-preview.png"
TIMELINE_PATH = pathlib.Path(
    "/Users/lanh/.gemini/antigravity/brain/51f3df5c-0669-4b90-9d33-7d3f6782702a/scratch/voiceover/timeline.json"
)

W, H = 1920, 1080
FPS = 30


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
    img = Image.new("RGBA", (W, H), (7, 11, 20, 255))
    grad = Image.new("RGBA", (1, H))
    gpx = grad.load()
    for y in range(H):
        t = y / (H - 1)
        r = int(7 + (11 - 7) * t)
        g = int(11 + (20 - 11) * t)
        b = int(20 + (38 - 20) * t)
        gpx[0, y] = (r, g, b, 255)
    img.paste(grad.resize((W, H)), (0, 0))

    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([W * 0.10, -H * 0.25, W * 0.72, H * 0.55], fill=(37, 99, 235, 38))
    gd.ellipse([W * 0.45, H * 0.45, W * 1.10, H * 1.25], fill=(6, 182, 212, 28))
    glow = glow.filter(ImageFilter.GaussianBlur(radius=140))
    img = Image.alpha_composite(img, glow)

    grid = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(grid)
    for x in range(0, W, 80):
        dr.line([(x, 0), (x, H)], fill=(148, 163, 184, 14), width=1)
    for y in range(0, H, 80):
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


def draw_subtitle(draw: ImageDraw.ImageDraw, text: str, font, alpha: int):
    if not text or alpha < 8:
        return
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    px, py = 30, 13
    y = H - 84
    box = [W // 2 - tw // 2 - px, y - py, W // 2 + tw // 2 + px, y + th + py]
    draw.rounded_rectangle(
        box,
        radius=16,
        fill=(7, 11, 20, int(218 * alpha / 255)),
        outline=(56, 189, 248, int(115 * alpha / 255)),
        width=1,
    )
    draw.text((W // 2 - tw // 2, y - bbox[1]), text, font=font, fill=(241, 245, 249, alpha))


def prepare_logo(size: int) -> Image.Image:
    raw = Image.open(LOGO_PATH).convert("RGBA").resize((size, size), Image.Resampling.LANCZOS)
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, size - 1, size - 1], radius=int(size * 0.22), fill=255)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    out.paste(raw, (0, 0), mask)
    return out


def build_master_audio(timeline: dict, out_wav: pathlib.Path) -> None:
    """Mix all 5 Vietnamese voiceover segments at exact timestamps over gentle ducked ambient pad."""
    total = timeline["total"]
    segs = timeline["segments"]

    cmd = ["ffmpeg", "-y"]
    # Input 0: gentle warm ambient chord pad (very soft so voiceover is crystal clear)
    cmd += [
        "-f", "lavfi", "-t", str(total),
        "-i",
        "aevalsrc=0.022*(sin(2*PI*220*t)+0.5*sin(2*PI*329.63*t)+0.35*sin(2*PI*440*t)+0.2*sin(2*PI*659.25*t)*(0.5+0.5*sin(2*PI*0.2*t))):s=48000:c=stereo",
    ]
    for seg in segs:
        cmd += ["-i", seg["mp3"]]

    filters = []
    # Soft ambient bed with smooth fade-in / fade-out
    filters.append(f"[0:a]lowpass=f=1800,afade=t=in:st=0:d=1.2,afade=t=out:st={max(0.1, total - 1.6):.2f}:d=1.5[bed]")

    v_labels = []
    for idx, seg in enumerate(segs, start=1):
        delay_ms = int(round(seg["start"] * 1000))
        lbl = f"v{idx}"
        # Normalize speech clarity, stereo, exact millisecond offset
        filters.append(
            f"[{idx}:a]aresample=48000,aformat=channel_layouts=stereo,"
            f"highpass=f=80,acompressor=threshold=-18dB:ratio=2.5:attack=5:release=60,"
            f"volume=1.35,adelay={delay_ms}|{delay_ms}[{lbl}]"
        )
        v_labels.append(f"[{lbl}]")

    all_inputs = "[bed]" + "".join(v_labels)
    filters.append(
        f"{all_inputs}amix=inputs={len(segs) + 1}:duration=first:dropout_transition=0:normalize=0,"
        f"alimiter=limit=0.92[out]"
    )

    cmd += [
        "-filter_complex", ";".join(filters),
        "-map", "[out]",
        "-ar", "48000", "-ac", "2",
        str(out_wav),
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def scene_vis(t: float, s0: float, s1: float, fade: float = 0.45) -> float:
    if t < s0 - 0.05 or t > s1 + 0.05:
        return 0.0
    enter = ease_out_expo((t - s0) / max(0.35, fade))
    leave = 1.0 - ease_in_out((t - (s1 - fade)) / fade) if t > (s1 - fade) else 1.0
    return clamp01(enter * leave)


def render_frame(t: float, base_bg: Image.Image, logo_lg: Image.Image, logo_sm: Image.Image, fonts: dict, segs: list) -> Image.Image:
    frame = base_bg.copy()
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    s1, s2, s3, s4, s5 = segs

    # Top subtle brand chrome on scenes 2-4
    if s2["start"] - 0.1 <= t <= s4["end"] + 0.1:
        alpha_bar = int(255 * clamp01(min((t - (s2["start"] - 0.1)) / 0.4, (s4["end"] + 0.1 - t) / 0.4)))
        if alpha_bar > 5:
            sm = logo_sm.copy()
            sm.putalpha(sm.split()[3].point(lambda a: int(a * alpha_bar / 255)))
            overlay.paste(sm, (80, 40), sm)
            draw.text((134, 48), "Ultra Remote", font=fonts["bar"], fill=(241, 245, 249, alpha_bar))
            draw.text((W - 310, 52), "ultraremote.app", font=fonts["mono_sm"], fill=(56, 189, 248, alpha_bar))

    # --- SCENE 1: Brand Reveal & Core Value ---
    if t < s1["end"] + 0.1:
        lt = t
        fade_out = 1.0 - ease_in_out((t - (s1["end"] - 0.45)) / 0.45) if t > s1["end"] - 0.45 else 1.0
        p1 = ease_out_expo(lt / 0.85)
        p2 = ease_out_cubic((lt - 0.3) / 0.75)
        p3 = ease_out_cubic((lt - 0.7) / 0.75)

        a1 = int(255 * p1 * fade_out)
        a2 = int(255 * p2 * fade_out)
        a3 = int(255 * p3 * fade_out)

        sc = 0.84 + 0.16 * p1
        lsz = max(8, int(210 * sc))
        lg = logo_lg.resize((lsz, lsz), Image.Resampling.LANCZOS)
        lg.putalpha(lg.split()[3].point(lambda a: int(a * a1 / 255)))
        overlay.paste(lg, (W // 2 - lsz // 2, int(210 + (1.0 - p1) * 32)), lg)

        draw_centered_text(draw, W // 2, int(456 + (1 - p2) * 28), "Ultra Remote", fonts["h1"], (248, 250, 252, a2))
        draw_centered_text(draw, W // 2, int(574 + (1 - p3) * 20), "Điều khiển máy tính từ xa thế hệ mới · Nhanh · Tự chủ hoàn toàn", fonts["sub"], (148, 163, 184, a3))
        if a3 > 10:
            draw_pill(draw, W // 2, int(662 + (1 - p3) * 16), "https://ultraremote.app/", fonts["mono_md"],
                      bg=(37, 99, 235, int(45 * a3 / 255)), outline=(56, 189, 248, int(150 * a3 / 255)), fg=(186, 230, 253, a3))
        draw_subtitle(draw, "Điều khiển máy tính từ xa nhanh, gọn nhẹ và tự chủ hoàn toàn dữ liệu", fonts["cap"], a3)

    # --- SCENE 2: P2P + AV1/H.265 144 FPS -> Benefit: Mượt như ngồi trực tiếp ---
    if s2["start"] - 0.15 <= t <= s2["end"] + 0.1:
        lt = max(0.0, t - s2["start"])
        vis = scene_vis(t, s2["start"], s2["end"])
        enter = ease_out_expo(lt / 0.65)
        A = int(255 * vis)

        draw.text((80, 118), "01 / KẾT NỐI P2P TỨC THÌ · PHẦN CỨNG AV1 / H.265", font=fonts["eyebrow"], fill=(56, 189, 248, A))
        draw.text((80, 152), "Độ trễ siêu thấp 144 FPS — mượt như ngồi trước máy thật", font=fonts["h2"], fill=(248, 250, 252, A))

        lx = int(80 - (1 - enter) * 55)
        draw_rounded_card(draw, [lx, 248, lx + 740, 810], radius=24, fill=(13, 21, 38, int(240 * vis)), outline=(51, 65, 85, int(200 * vis)))
        for i, col in enumerate([(239, 68, 68), (245, 158, 11), (34, 197, 94)]):
            draw.ellipse([lx + 26 + i * 24, 274, lx + 40 + i * 24, 288], fill=(*col, A))
        draw.text((lx + 115, 271), "Ultra Remote · Máy điều khiển", font=fonts["mono_sm"], fill=(148, 163, 184, A))
        draw.line([(lx, 314), (lx + 740, 314)], fill=(51, 65, 85, int(150 * vis)), width=1)

        draw.text((lx + 44, 354), "ID thiết bị từ xa (9 chữ số)", font=fonts["label"], fill=(148, 163, 184, A))
        draw_rounded_card(draw, [lx + 44, 396, lx + 696, 474], radius=14, fill=(7, 11, 20, A), outline=(37, 99, 235, A), width=2)
        full_id = "842 910 375"
        typed_n = int(clamp01((lt - 0.4) / 1.2) * len(full_id))
        draw.text((lx + 68, 416), full_id[:typed_n] + ("|" if typed_n < len(full_id) else ""), font=fonts["mono_lg"], fill=(248, 250, 252, A))

        connected = lt >= 2.0
        btn_fill = (16, 185, 129, A) if connected else (37, 99, 235, A)
        draw_rounded_card(draw, [lx + 44, 508, lx + 696, 582], radius=14, fill=btn_fill, outline=btn_fill, width=0)
        draw_centered_text(draw, lx + 370, 528, "Đã kết nối P2P · 14 ms · 144 FPS" if connected else "Kết nối ngay", fonts["btn"], (255, 255, 255, A))

        metrics = [("ĐỘ TRỄ", "14 ms"), ("TỐI ĐA", "144 FPS"), ("PHẦN CỨNG", "AV1 / H.265"), ("MÃ HÓA", "DTLS-SRTP")]
        for idx, (k, v) in enumerate(metrics):
            mx = lx + 44 + idx * 166
            draw_rounded_card(draw, [mx, 624, mx + 152, 744], radius=14, fill=(19, 30, 52, A), outline=(51, 65, 85, int(160 * vis)), width=1)
            draw.text((mx + 16, 646), k, font=fonts["tiny"], fill=(148, 163, 184, A))
            draw.text((mx + 16, 682), v, font=fonts["mono_sm"], fill=(56, 189, 248, A) if connected else (203, 213, 225, A))

        if lt > 1.75:
            bp = ease_out_expo((lt - 1.75) / 0.55)
            bx0, bx1, by = lx + 742, 1080, 530
            cur_x = int(bx0 + (bx1 - bx0) * bp)
            draw.line([(bx0, by), (cur_x, by)], fill=(6, 182, 212, A), width=5)
            draw.ellipse([cur_x - 8, by - 8, cur_x + 8, by + 8], fill=(186, 230, 253, A))

        rx = int(1080 + (1 - enter) * 55)
        draw_rounded_card(draw, [rx, 248, rx + 760, 810], radius=24, fill=(13, 21, 38, int(240 * vis)), outline=(6, 182, 212, A) if connected else (51, 65, 85, int(200 * vis)), width=2)
        draw.text((rx + 32, 271), "MacBook Pro Studio · 2560×1440 · P2P Trực tiếp", font=fonts["mono_sm"], fill=(186, 230, 253, A) if connected else (100, 116, 139, A))
        draw.line([(rx, 314), (rx + 760, 314)], fill=(51, 65, 85, int(150 * vis)), width=1)

        screen_alpha = int(A * (1.0 if connected else 0.35))
        draw_rounded_card(draw, [rx + 28, 340, rx + 732, 774], radius=16, fill=(9, 15, 28, screen_alpha), outline=(30, 41, 59, screen_alpha), width=1)
        draw_rounded_card(draw, [rx + 50, 364, rx + 240, 748], radius=10, fill=(15, 23, 42, screen_alpha), outline=(30, 41, 59, screen_alpha), width=1)
        for row in range(6):
            w_bar = 110 + (row * 27) % 65
            draw.rounded_rectangle([rx + 68, 392 + row * 46, rx + 68 + w_bar, 406 + row * 46], radius=6, fill=(51, 65, 85, screen_alpha))
        draw_rounded_card(draw, [rx + 264, 364, rx + 708, 540], radius=12, fill=(17, 29, 52, screen_alpha), outline=(37, 99, 235, int(screen_alpha * 0.6)), width=1)
        draw.text((rx + 286, 386), "WebRTC Hardware · AV1 / H.265", font=fonts["label"], fill=(186, 230, 253, screen_alpha))
        for b in range(14):
            bh = int(36 + 38 * math.sin(lt * 4.5 + b * 0.55) ** 2)
            bx = rx + 288 + b * 28
            draw.rounded_rectangle([bx, 514 - bh, bx + 16, 514], radius=4, fill=(6, 182, 212, screen_alpha))
        draw_rounded_card(draw, [rx + 264, 562, rx + 476, 748], radius=12, fill=(15, 23, 42, screen_alpha), outline=(51, 65, 85, screen_alpha), width=1)
        draw.text((rx + 284, 588), "Truyền tệp", font=fonts["label"], fill=(226, 232, 240, screen_alpha))
        draw.text((rx + 284, 632), "124 MB/s", font=fonts["mono_md"], fill=(52, 211, 153, screen_alpha))
        draw_rounded_card(draw, [rx + 496, 562, rx + 708, 748], radius=12, fill=(15, 23, 42, screen_alpha), outline=(51, 65, 85, screen_alpha), width=1)
        draw.text((rx + 516, 588), "Bảng nhớ tạm", font=fonts["label"], fill=(226, 232, 240, screen_alpha))
        draw.text((rx + 516, 632), "Đồng bộ tức thì", font=fonts["mono_sm"], fill=(56, 189, 248, screen_alpha))

        cap = (
            "Nhập mã 9 chữ số — thiết lập kết nối P2P trực tiếp, độ trễ siêu thấp"
            if lt < s2["dur"] * 0.48
            else "Mã hóa phần cứng AV1 / H.265 lên tới 144 FPS — mượt như ngồi trước máy thật"
        )
        draw_subtitle(draw, cap, fonts["cap"], A)

    # --- SCENE 3: DeskHub & Cross-Platform -> Benefit: Quản trị nhiều máy mọi nơi ---
    if s3["start"] - 0.15 <= t <= s3["end"] + 0.1:
        lt = max(0.0, t - s3["start"])
        vis = scene_vis(t, s3["start"], s3["end"])
        A = int(255 * vis)

        draw.text((80, 118), "02 / TƯỜNG ĐA MÀN HÌNH DESKHUB · 6 NỀN TẢNG", font=fonts["eyebrow"], fill=(56, 189, 248, A))
        draw.text((80, 152), "Giám sát nhiều máy tính song song — làm việc mọi lúc, mọi nơi", font=fonts["h2"], fill=(248, 250, 252, A))

        tiles = [
            ("macOS Studio · M4 Max", "2560×1440 · 60 fps · P2P", (37, 99, 235)),
            ("Windows Workstation · RTX", "3840×2160 · AV1 · 12 ms", (6, 182, 212)),
            ("Ubuntu Server · Headless", "1920×1080 · Xvfb · 19 ms", (16, 185, 129)),
            ("Web Client & iOS / Android", "Mở trực tiếp trên trình duyệt", (99, 102, 241)),
        ]
        active_idx = int((lt * 0.9) % 4)
        for i, (title, sub, col) in enumerate(tiles):
            col_i, row_i = i % 2, i // 2
            stagger = ease_out_cubic((lt - i * 0.12) / 0.55)
            tx = 80 + col_i * 895
            ty = int(244 + row_i * 290 + (1 - stagger) * 32)
            is_active = (i == active_idx)
            outline = (*col, A) if is_active else (51, 65, 85, int(190 * vis))
            draw_rounded_card(draw, [tx, ty, tx + 865, ty + 264], radius=22, fill=(13, 21, 38, int(238 * vis)), outline=outline, width=3 if is_active else 2)
            draw.ellipse([tx + 28, ty + 28, tx + 42, ty + 42], fill=(52, 211, 153, A))
            draw.text((tx + 56, ty + 20), title, font=fonts["card_h"], fill=(248, 250, 252, A))
            draw.text((tx + 56, ty + 62), sub, font=fonts["mono_sm"], fill=(148, 163, 184, A))
            draw_rounded_card(draw, [tx + 28, ty + 106, tx + 837, ty + 236], radius=12, fill=(8, 13, 24, A), outline=(30, 41, 59, A), width=1)
            for k in range(3):
                bx = tx + 50 + k * 255
                draw_rounded_card(draw, [bx, ty + 124, bx + 235, ty + 216], radius=10, fill=(17, 27, 48, A), outline=(*col, int(130 * vis)), width=1)
                prog = 0.35 + 0.55 * (0.5 + 0.5 * math.sin(lt * 2.5 + i + k))
                draw.rounded_rectangle([bx + 18, ty + 184, bx + 18 + int(198 * prog), ty + 196], radius=6, fill=(*col, A))

        platforms = ["Windows", "macOS", "Linux", "iOS", "Android", "HarmonyOS", "Web Client"]
        for p_idx, pname in enumerate(platforms):
            px = 80 + p_idx * 254
            draw_rounded_card(draw, [px, 848, px + 236, 906], radius=12, fill=(15, 23, 42, A), outline=(51, 65, 85, int(180 * vis)), width=1)
            draw_centered_text(draw, px + 118, 864, pname, fonts["label"], (226, 232, 240, A))

        cap = (
            "DeskHub giúp giám sát và điều khiển nhiều máy tính song song trong 1 cửa sổ"
            if lt < s3["dur"] * 0.5
            else "Hỗ trợ Windows, macOS, Linux, iOS, Android & trình duyệt Web không cần cài đặt"
        )
        draw_subtitle(draw, cap, fonts["cap"], A)

    # --- SCENE 4: Privacy, File Transfer, CLI & AI MCP, Self-Host Docker ---
    if s4["start"] - 0.15 <= t <= s4["end"] + 0.1:
        lt = max(0.0, t - s4["start"])
        vis = scene_vis(t, s4["start"], s4["end"])
        enter = ease_out_expo(lt / 0.6)
        A = int(255 * vis)

        draw.text((80, 118), "03 / BẢO MẬT · AI AGENT MCP · SELF-HOST DOCKER", font=fonts["eyebrow"], fill=(56, 189, 248, A))
        draw.text((80, 152), "An toàn tuyệt đối, tự động hóa thông minh, làm chủ hạ tầng", font=fonts["h2"], fill=(248, 250, 252, A))

        lx = int(80 - (1 - enter) * 40)
        draw_rounded_card(draw, [lx, 248, lx + 860, 860], radius=24, fill=(10, 16, 30, int(245 * vis)), outline=(51, 65, 85, A), width=2)
        draw.text((lx + 32, 274), "Terminal CLI & AI MCP Server", font=fonts["mono_sm"], fill=(56, 189, 248, A))
        draw.line([(lx, 318), (lx + 860, 318)], fill=(51, 65, 85, int(150 * vis)), width=1)

        term_lines = [
            ("$ npx @ultraremote/cli 842910375", (248, 250, 252)),
            ("✓ Kết nối tới api.ultraremote.app:9099 (DTLS-SRTP)", (52, 211, 153)),
            ("✓ P2P đã thiết lập · Độ trễ 14 ms · 60 FPS", (52, 211, 153)),
            ("", (148, 163, 184)),
            ("# Điều khiển máy tính bằng AI Agent qua chuẩn MCP", (100, 116, 139)),
            ("$ ultraremote-mcp --server api.ultraremote.app", (186, 230, 253)),
            ("→ Tool: capture_screen, click, type_text, transfer_file", (148, 163, 184)),
            ("✓ Sẵn sàng cho Claude / Codex / Antigravity", (56, 189, 248)),
        ]
        visible_lines = int(clamp01(lt / 2.2) * len(term_lines)) + 1
        for idx, (line, col) in enumerate(term_lines[:visible_lines]):
            draw.text((lx + 36, 356 + idx * 54), line, font=fonts["mono_sm"], fill=(*col, A))

        rx = int(980 + (1 - enter) * 40)
        features = [
            ("Màn hình riêng tư & Khóa tự động", "Tự làm đen màn hình máy từ xa & khóa máy ngay khi ngắt kết nối", (6, 182, 212)),
            ("Truyền tệp hai chiều tốc độ cao", "Duyệt thư mục hai bên, đồng bộ Clipboard & tự xóa khi kết thúc phiên", (16, 185, 129)),
            ("Tự chủ máy chủ Docker tại ultraremote.app", "Signaling + Coturn TURN riêng — 100% Tiếng Việt (13 ngôn ngữ)", (37, 99, 235)),
        ]
        for idx, (ftitle, fdesc, fcol) in enumerate(features):
            fy = 248 + idx * 212
            draw_rounded_card(draw, [rx, fy, rx + 860, fy + 188], radius=22, fill=(13, 21, 38, int(240 * vis)), outline=(*fcol, int(190 * vis)), width=2)
            draw.rounded_rectangle([rx + 28, fy + 34, rx + 36, fy + 154], radius=4, fill=(*fcol, A))
            draw.text((rx + 60, fy + 40), ftitle, font=fonts["card_h"], fill=(248, 250, 252, A))
            draw.text((rx + 60, fy + 98), fdesc, font=fonts["body_sm"], fill=(148, 163, 184, A))

        cap = (
            "Bảo vệ tối đa với Màn hình riêng tư, tự khóa máy & truyền tệp hai chiều tốc độ cao"
            if lt < s4["dur"] * 0.5
            else "Tích hợp sẵn Terminal CLI, AI Agent MCP & máy chủ Docker tự chủ hạ tầng"
        )
        draw_subtitle(draw, cap, fonts["cap"], A)

    # --- SCENE 5: Outro CTA ---
    if t >= s5["start"] - 0.15:
        lt = max(0.0, t - s5["start"])
        p = ease_out_expo(lt / 0.7)
        A = int(255 * p)
        lg = logo_lg.resize((190, 190), Image.Resampling.LANCZOS)
        lg.putalpha(lg.split()[3].point(lambda a: int(a * A / 255)))
        overlay.paste(lg, (W // 2 - 95, int(230 + (1 - p) * 24)), lg)
        draw_centered_text(draw, W // 2, int(456 + (1 - p) * 20), "Ultra Remote", fonts["h1"], (248, 250, 252, A))
        draw_centered_text(draw, W // 2, int(570 + (1 - p) * 18), "Nhanh · Bảo mật · Tự chủ hoàn toàn", fonts["sub"], (148, 163, 184, A))
        draw_pill(draw, W // 2, int(656 + (1 - p) * 14), "https://ultraremote.app/", fonts["mono_md"],
                  bg=(37, 99, 235, int(60 * p)), outline=(56, 189, 248, int(200 * p)), fg=(240, 249, 255, A))
        draw_subtitle(draw, "Trải nghiệm điều khiển từ xa không giới hạn ngay hôm nay tại ultraremote.app", fonts["cap"], A)

    return Image.alpha_composite(frame, overlay).convert("RGB")


def main() -> None:
    timeline = json.loads(TIMELINE_PATH.read_text(encoding="utf-8"))
    total = float(timeline["total"])
    segs = timeline["segments"]
    total_frames = int(round(total * FPS))

    base_bg = make_base_bg()
    logo_lg = prepare_logo(240)
    logo_sm = prepare_logo(40)
    fonts = {
        "h1": load_font(86, bold=True),
        "h2": load_font(44, bold=True),
        "sub": load_font(29, bold=False),
        "eyebrow": load_font(19, bold=True, mono=True),
        "card_h": load_font(28, bold=True),
        "body_sm": load_font(21, bold=False),
        "label": load_font(21, bold=True),
        "btn": load_font(25, bold=True),
        "bar": load_font(23, bold=True),
        "cap": load_font(24, bold=True),
        "tiny": load_font(15, bold=True, mono=True),
        "mono_sm": load_font(19, bold=False, mono=True),
        "mono_md": load_font(25, bold=True, mono=True),
        "mono_lg": load_font(36, bold=True, mono=True),
    }

    # Save crisp hero poster frame (Scene 2 connected state)
    poster_t = segs[1]["start"] + 2.6
    poster = render_frame(poster_t, base_bg, logo_lg, logo_sm, fonts, segs)
    poster.save(POSTER_PATH, "PNG", optimize=True)
    print("Saved poster:", POSTER_PATH)

    with tempfile.TemporaryDirectory() as td:
        master_wav = pathlib.Path(td) / "master_audio.wav"
        build_master_audio(timeline, master_wav)
        print("Built synced Vietnamese voiceover + ambient bed:", master_wav)

        cmd = [
            "ffmpeg", "-y",
            "-f", "rawvideo", "-vcodec", "rawvideo",
            "-s", f"{W}x{H}", "-pix_fmt", "rgb24", "-r", str(FPS),
            "-i", "-",
            "-i", str(master_wav),
            "-c:v", "libx264", "-preset", "medium", "-crf", "22", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "160k",
            "-shortest",
            "-movflags", "+faststart",
            str(VIDEO_PATH),
        ]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
        assert proc.stdin is not None
        try:
            for f in range(total_frames):
                img = render_frame(f / FPS, base_bg, logo_lg, logo_sm, fonts, segs)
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
    print(f"Rendered voiced intro video: {VIDEO_PATH} ({total:.2f}s, {size_mb:.2f} MB)")


if __name__ == "__main__":
    main()
