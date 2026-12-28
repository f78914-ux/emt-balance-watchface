#!/usr/bin/env python3
"""
Rugged & Bold asset generator for EMT-Paramedic Amazfit Balance (480x480) Watchface.
Uses 2x supersampling (LANCZOS downscale) for razor-sharp anti-aliased AMOLED rendering.
No AOD assets (disabled per user request).
"""

import math
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS_DIR = os.path.join(BASE_DIR, "assets", "balance")

FONT_SANS_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_CJK_BOLD = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"

# High-contrast rugged tactical palette
BLACK = (0, 0, 0, 255)
TRANSPARENT = (0, 0, 0, 0)
CYAN = (46, 204, 255, 255)
CYAN_LIGHT = (205, 246, 255, 255)
LIME = (198, 238, 42, 255)
RED = (246, 42, 52, 255)
BLUE_STAR = (28, 76, 194, 255)
SILVER = (226, 234, 242, 255)
STEEL_LIGHT = (118, 128, 142, 255)
STEEL_MID = (74, 82, 94, 255)
STEEL_DARK = (32, 37, 45, 255)
GREY_MID = (92, 102, 114, 255)
GREY_LIGHT = (176, 186, 198, 255)
WHITE = (255, 255, 255, 255)
AMBER = (255, 184, 36, 255)
ORANGE = (255, 114, 30, 255)
GREEN = (52, 218, 104, 255)


def ensure_dir(path):
    os.makedirs(path, exist_ok=True)


def save_png(img, rel_path):
    full_path = os.path.join(ASSETS_DIR, rel_path)
    ensure_dir(os.path.dirname(full_path))
    img.save(full_path, "PNG", optimize=True)
    return full_path


def draw_star_of_life(draw, cx, cy, r):
    """Draw bold 6-arm Star of Life emblem with thick white border and Rod of Asclepius."""
    arm_w = r * 0.37
    for scale, color in [(1.12, WHITE), (1.0, BLUE_STAR)]:
        aw = arm_w * scale
        ar = r * scale
        for angle_deg in (0, 60, 120):
            rad = math.radians(angle_deg)
            dx = math.sin(rad)
            dy = -math.cos(rad)
            px = math.cos(rad)
            py = math.sin(rad)
            pts = [
                (cx + dx * ar - px * aw * 0.5, cy + dy * ar - py * aw * 0.5),
                (cx + dx * ar + px * aw * 0.5, cy + dy * ar + py * aw * 0.5),
                (cx - dx * ar + px * aw * 0.5, cy - dy * ar + py * aw * 0.5),
                (cx - dx * ar - px * aw * 0.5, cy - dy * ar - py * aw * 0.5),
            ]
            draw.polygon(pts, fill=color)

    # Rod of Asclepius (bold staff)
    staff_w = max(3, int(r * 0.095))
    draw.rounded_rectangle(
        [cx - staff_w, cy - r * 0.72, cx + staff_w, cy + r * 0.74],
        radius=staff_w,
        fill=WHITE,
    )
    knob_r = r * 0.14
    draw.ellipse([cx - knob_r, cy - r * 0.79 - knob_r * 0.3, cx + knob_r, cy - r * 0.79 + knob_r * 1.4], fill=WHITE)

    # Bold serpent coiling around the staff
    serpent_pts = []
    steps = 44
    for i in range(steps + 1):
        t = i / steps
        y = cy - r * 0.56 + t * (r * 1.12)
        amp = r * 0.25 * (1.0 - 0.32 * t)
        x = cx + math.sin(t * math.pi * 3.5) * amp
        serpent_pts.append((x, y))
    serp_w = max(3, int(r * 0.105))
    draw.line(serpent_pts, fill=WHITE, width=serp_w, joint="curve")
    hx, hy = serpent_pts[0]
    hr = r * 0.10
    draw.ellipse([hx - hr * 1.35, hy - hr, hx + hr * 1.35, hy + hr], fill=WHITE)


def draw_curved_text(canvas, text, cx, cy, radius, font, color):
    """Draw curved text with proportional character kerning along the top arc."""
    tmp_d = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    widths = []
    for ch in text:
        if ch == " ":
            widths.append(font.size * 0.45)
        else:
            bb = tmp_d.textbbox((0, 0), ch, font=font)
            widths.append((bb[2] - bb[0]) + font.size * 0.16)

    total_arc = sum(widths)
    total_rad = total_arc / radius
    cur_rad = -total_rad / 2.0

    for ch, w in zip(text, widths):
        mid_rad = cur_rad + (w / 2.0) / radius
        cur_rad += w / radius
        if ch == " ":
            continue
        ang_deg = math.degrees(mid_rad)
        tmp = Image.new("RGBA", (72, 72), TRANSPARENT)
        td = ImageDraw.Draw(tmp)
        bb = td.textbbox((0, 0), ch, font=font)
        cw, ch_h = bb[2] - bb[0], bb[3] - bb[1]
        td.text((36 - cw / 2 - bb[0], 36 - ch_h / 2 - bb[1]), ch, font=font, fill=color)
        rotated = tmp.rotate(-ang_deg, resample=Image.BICUBIC, expand=False)
        px = int(round(cx + radius * math.sin(mid_rad) - 36))
        py = int(round(cy - radius * math.cos(mid_rad) - 36))
        canvas.alpha_composite(rotated, (px, py))


def draw_rugged_subdial_frame(draw, cx, cy, r_outer):
    """Draw heavy 3D gunmetal tactical sub-dial bezel."""
    # Outer dark chamfer ring
    draw.ellipse([cx - r_outer, cy - r_outer, cx + r_outer, cy + r_outer], fill=STEEL_LIGHT)
    # Metallic main rim
    draw.ellipse([cx - r_outer + 4, cy - r_outer + 4, cx + r_outer - 4, cy + r_outer - 4], fill=STEEL_MID)
    # Inner dark recess bevel
    draw.ellipse([cx - r_outer + 10, cy - r_outer + 10, cx + r_outer - 10, cy + r_outer - 10], fill=STEEL_DARK)
    # Pure dark dial face
    draw.ellipse([cx - r_outer + 14, cy - r_outer + 14, cx + r_outer - 14, cy + r_outer - 14], fill=(8, 11, 16, 255))


def generate_background():
    """Generate 480x480 rugged EMT dial background (2x supersampled -> 960x960 -> 480x480)."""
    S = 2
    W = 480 * S
    cx, cy = W // 2, W // 2
    img = Image.new("RGBA", (W, W), BLACK)
    draw = ImageDraw.Draw(img)

    # Heavy tactical outer bezel rim
    draw.ellipse([2 * S, 2 * S, W - 2 * S, W - 2 * S], outline=STEEL_MID, width=5 * S)
    draw.ellipse([8 * S, 8 * S, W - 8 * S, W - 8 * S], outline=STEEL_DARK, width=3 * S)

    # Bold outer minute/second ticks (240 fine ticks + 60 heavy minute ticks)
    for i in range(240):
        ang = math.radians(i * 1.5)
        is_5min = (i % 20 == 0)
        is_1min = (i % 4 == 0)
        if is_5min:
            continue
        r_out = 232 * S
        r_in = (213 if is_1min else 222) * S
        w = (3 if is_1min else 1.5) * S
        col = GREY_LIGHT if is_1min else GREY_MID
        x1, y1 = cx + r_in * math.sin(ang), cy - r_in * math.cos(ang)
        x2, y2 = cx + r_out * math.sin(ang), cy - r_out * math.cos(ang)
        draw.line([(x1, y1), (x2, y2)], fill=col, width=int(w))

    # 12 Chunky Cyan Hour Blocks + Heavy Lime 5-min Markers + Bold 5-min Numbers
    font_bezel = ImageFont.truetype(FONT_SANS_BOLD, 16 * S)
    labels = ["60", "05", "10", "15", "20", "25", "30", "35", "40", "45", "50", "55"]
    glow_layer = Image.new("RGBA", (W, W), TRANSPARENT)
    gdraw = ImageDraw.Draw(glow_layer)

    for h in range(12):
        ang_deg = h * 30
        ang = math.radians(ang_deg)
        sin_a, cos_a = math.sin(ang), math.cos(ang)
        tx, ty = cos_a, sin_a
        nx, ny = sin_a, -cos_a

        # Heavy lime-green outer block
        r_lime = 231 * S
        lx = cx + r_lime * sin_a
        ly = cy - r_lime * cos_a
        half_len = 9.0 * S
        half_thk = 3.2 * S
        lime_poly = [
            (lx - tx * half_len - nx * half_thk, ly - ty * half_len - ny * half_thk),
            (lx + tx * half_len - nx * half_thk, ly + ty * half_len - ny * half_thk),
            (lx + tx * half_len + nx * half_thk, ly + ty * half_len + ny * half_thk),
            (lx - tx * half_len + nx * half_thk, ly - ty * half_len + ny * half_thk),
        ]
        draw.polygon(lime_poly, fill=LIME)

        # Bold bezel number
        r_num = 214 * S
        tmp = Image.new("RGBA", (50 * S, 28 * S), TRANSPARENT)
        td = ImageDraw.Draw(tmp)
        lbl = labels[h]
        bb = td.textbbox((0, 0), lbl, font=font_bezel)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        td.text((25 * S - tw / 2 - bb[0], 14 * S - th / 2 - bb[1]), lbl, font=font_bezel, fill=SILVER)
        rot_deg = -ang_deg if h <= 3 or h >= 9 else 180 - ang_deg
        if h in (3, 9):
            rot_deg = -ang_deg
        rot = tmp.rotate(rot_deg, resample=Image.BICUBIC, expand=True)
        nx_pos = int(round(cx + r_num * sin_a - rot.width / 2))
        ny_pos = int(round(cy - r_num * cos_a - rot.height / 2))
        img.alpha_composite(rot, (nx_pos, ny_pos))

        # Chunky glowing cyan rectangular hour index
        r_bar_in = 182 * S
        r_bar_out = 200 * S
        bw = 5.6 * S
        bar_poly = [
            (cx + r_bar_in * sin_a - tx * bw, cy - r_bar_in * cos_a - ty * bw),
            (cx + r_bar_in * sin_a + tx * bw, cy - r_bar_in * cos_a + ty * bw),
            (cx + r_bar_out * sin_a + tx * bw, cy - r_bar_out * cos_a + ty * bw),
            (cx + r_bar_out * sin_a - tx * bw, cy - r_bar_out * cos_a - ty * bw),
        ]
        gdraw.polygon(bar_poly, fill=CYAN)
        # Bright thick core
        bw_in = 2.8 * S
        r_ci = 185 * S
        r_co = 197 * S
        core_poly = [
            (cx + r_ci * sin_a - tx * bw_in, cy - r_ci * cos_a - ty * bw_in),
            (cx + r_ci * sin_a + tx * bw_in, cy - r_ci * cos_a + ty * bw_in),
            (cx + r_co * sin_a + tx * bw_in, cy - r_co * cos_a + ty * bw_in),
            (cx + r_co * sin_a - tx * bw_in, cy - r_co * cos_a - ty * bw_in),
        ]
        draw.polygon(bar_poly, fill=CYAN)
        draw.polygon(core_poly, fill=CYAN_LIGHT)

    # Rich cyan glow
    glow_blurred = glow_layer.filter(ImageFilter.GaussianBlur(radius=4 * S))
    img = Image.alpha_composite(img, glow_blurred)
    draw = ImageDraw.Draw(img)

    # Bolder inner minute ticks
    for m in range(60):
        if m % 5 == 0:
            continue
        ang = math.radians(m * 6)
        r_in, r_out = 188 * S, 197 * S
        draw.line(
            [(cx + r_in * math.sin(ang), cy - r_in * math.cos(ang)),
             (cx + r_out * math.sin(ang), cy - r_out * math.cos(ang))],
            fill=(128, 140, 154, 200),
            width=int(1.6 * S),
        )

    # Bold diagonal lime-green hazard chevrons
    hazard_ranges = [
        (308, 326),
        (64, 82),
        (154, 174),
        (186, 206),
        (246, 266),
    ]
    for a_start, a_end in hazard_ranges:
        for deg in range(a_start, a_end, 4):
            a1 = math.radians(deg)
            a2 = math.radians(deg + 2.4)
            r1, r2 = 187 * S, 198 * S
            p1 = (cx + r1 * math.sin(a1), cy - r1 * math.cos(a1))
            p2 = (cx + r2 * math.sin(a2), cy - r2 * math.cos(a2))
            draw.line([p1, p2], fill=LIME, width=int(3.2 * S))

    # Proportional curved top title: EMERGENCY MEDICAL SERVICES
    font_curve = ImageFont.truetype(FONT_SANS_BOLD, 14.5 * S)
    draw_curved_text(img, "EMERGENCY MEDICAL SERVICES", cx, cy, 161 * S, font_curve, SILVER)
    draw = ImageDraw.Draw(img)

    # Larger, bolder Star of Life
    draw_star_of_life(draw, cx, 132 * S, 32 * S)

    # Heavier subtitle: EMT - PARAMEDIC
    font_sub = ImageFont.truetype(FONT_SANS_BOLD, 16 * S)
    sub_text = "EMT - PARAMEDIC"
    bb = draw.textbbox((0, 0), sub_text, font=font_sub)
    sw = bb[2] - bb[0]
    draw.text((cx - sw / 2 - bb[0], 171 * S - bb[1]), sub_text, font=font_sub, fill=WHITE)

    # Three heavy 124x124 rugged circular sub-dial frames (radius 62)
    draw_rugged_subdial_frame(draw, 132 * S, 240 * S, 62 * S)  # Left  (x=70,  y=178)
    draw_rugged_subdial_frame(draw, 348 * S, 240 * S, 62 * S)  # Right (x=286, y=178)
    draw_rugged_subdial_frame(draw, 240 * S, 348 * S, 62 * S)  # Bottom(x=178, y=286)

    # Heavy bottom-right chamfered tactical panel (112x68 at x=302, y=314)
    bx, by, bw, bh = 302 * S, 314 * S, 112 * S, 68 * S
    cut = 11 * S
    outer_poly = [
        (bx + cut, by),
        (bx + bw, by),
        (bx + bw, by + bh - cut),
        (bx + bw - cut, by + bh),
        (bx, by + bh),
        (bx, by + cut),
    ]
    draw.polygon(outer_poly, fill=STEEL_MID)
    pad = 4 * S
    inner_poly = [
        (bx + cut + 2, by + pad),
        (bx + bw - pad, by + pad),
        (bx + bw - pad, by + bh - cut - 2),
        (bx + bw - cut - 2, by + bh - pad),
        (bx + pad, by + bh - pad),
        (bx + pad, by + cut + 2),
    ]
    draw.polygon(inner_poly, fill=(10, 13, 18, 255), outline=STEEL_DARK)
    # Heavy top grip ticks
    for i in range(6):
        gx = bx + 38 * S + i * 8 * S
        draw.line([(gx, by + 3 * S), (gx + 4 * S, by + 9 * S)], fill=SILVER, width=int(2.6 * S))

    final_bg = img.resize((480, 480), Image.LANCZOS)
    save_png(final_bg, "bg.png")
    return final_bg


def generate_hands():
    """Generate chunky, rugged beveled Hour/Minute hands and bold ECG Second hand."""
    S = 2

    # --- Chunky Hour hand: 46x146 (pivot at 23, 120) ---
    w, h = 46 * S, 146 * S
    img = Image.new("RGBA", (w, h), TRANSPARENT)
    d = ImageDraw.Draw(img)
    cx, py = 23 * S, 120 * S
    blade = [
        (cx, 6 * S),
        (cx + 12 * S, 24 * S),
        (cx + 9.5 * S, py + 16 * S),
        (cx - 9.5 * S, py + 16 * S),
        (cx - 12 * S, 24 * S),
    ]
    d.polygon(blade, fill=SILVER, outline=(70, 80, 92, 255))
    # Subtle metallic center bevel
    d.polygon([(cx, 6 * S), (cx + 12 * S, 24 * S), (cx + 9.5 * S, py + 16 * S), (cx, py + 16 * S)],
              fill=(200, 210, 222, 255))
    # Thick glowing cyan luminous core
    core = [
        (cx, 17 * S),
        (cx + 6 * S, 29 * S),
        (cx + 4.8 * S, py - 8 * S),
        (cx - 4.8 * S, py - 8 * S),
        (cx - 6 * S, 29 * S),
    ]
    d.polygon(core, fill=CYAN)
    d.line([(cx, 22 * S), (cx, py - 12 * S)], fill=CYAN_LIGHT, width=int(3.2 * S))
    save_png(img.resize((46, 146), Image.LANCZOS), "hands/hour.png")

    # --- Chunky Minute hand: 40x200 (pivot at 20, 174) ---
    w, h = 40 * S, 200 * S
    img = Image.new("RGBA", (w, h), TRANSPARENT)
    d = ImageDraw.Draw(img)
    cx, py = 20 * S, 174 * S
    blade = [
        (cx, 5 * S),
        (cx + 9.5 * S, 22 * S),
        (cx + 7.5 * S, py + 18 * S),
        (cx - 7.5 * S, py + 18 * S),
        (cx - 9.5 * S, 22 * S),
    ]
    d.polygon(blade, fill=SILVER, outline=(70, 80, 92, 255))
    d.polygon([(cx, 5 * S), (cx + 9.5 * S, 22 * S), (cx + 7.5 * S, py + 18 * S), (cx, py + 18 * S)],
              fill=(200, 210, 222, 255))
    core = [
        (cx, 15 * S),
        (cx + 4.8 * S, 27 * S),
        (cx + 3.8 * S, py - 10 * S),
        (cx - 3.8 * S, py - 10 * S),
        (cx - 4.8 * S, 27 * S),
    ]
    d.polygon(core, fill=CYAN)
    d.line([(cx, 20 * S), (cx, py - 14 * S)], fill=CYAN_LIGHT, width=int(2.8 * S))
    save_png(img.resize((40, 200), Image.LANCZOS), "hands/minute.png")

    # --- Bold Red ECG Second hand: 44x242 (pivot at 22, 194) ---
    w, h = 44 * S, 242 * S
    img = Image.new("RGBA", (w, h), TRANSPARENT)
    d = ImageDraw.Draw(img)
    cx, py = 22 * S, 194 * S
    pts = [
        (cx, 10 * S),
        (cx, 54 * S),
        (cx - 6 * S, 59 * S),
        (cx + 15 * S, 68 * S),    # Bold R peak
        (cx - 13 * S, 77 * S),    # Bold S dip
        (cx + 5 * S, 84 * S),
        (cx, 89 * S),
        (cx, py + 38 * S),
    ]
    d.line(pts, fill=RED, width=int(4.2 * S), joint="curve")
    # Heavy counterweight paddle
    d.polygon(
        [(cx - 5 * S, py + 12 * S), (cx + 5 * S, py + 12 * S),
         (cx + 6.5 * S, py + 40 * S), (cx - 6.5 * S, py + 40 * S)],
        fill=RED,
    )
    save_png(img.resize((44, 242), Image.LANCZOS), "hands/second.png")

    # --- Chunky Red Anodized Center Cap: 30x30 ---
    w, h = 30 * S, 30 * S
    img = Image.new("RGBA", (w, h), TRANSPARENT)
    d = ImageDraw.Draw(img)
    d.ellipse([2 * S, 2 * S, 28 * S, 28 * S], fill=RED, outline=(145, 16, 24, 255), width=2 * S)
    d.ellipse([8 * S, 8 * S, 22 * S, 22 * S], fill=SILVER)
    d.ellipse([11 * S, 11 * S, 19 * S, 19 * S], fill=(32, 36, 44, 255))
    save_png(img.resize((30, 30), Image.LANCZOS), "hands/cover.png")


def ecg_y_norm(t):
    """Realistic medical P-QRS-T ECG waveform normalized in [-1, 1] for t in [0, 1]."""
    val = 0.0
    for c in (0.28, 0.72):
        dt = t - c
        val += 0.18 * math.exp(-((dt + 0.11) / 0.025) ** 2)
        val -= 0.22 * math.exp(-((dt + 0.032) / 0.011) ** 2)
        val += 1.00 * math.exp(-((dt) / 0.014) ** 2)
        val -= 0.36 * math.exp(-((dt - 0.028) / 0.012) ** 2)
        val += 0.28 * math.exp(-((dt - 0.11) / 0.036) ** 2)
    return val


def generate_animations():
    """Generate bolder, brighter low-power sprite animations (12 frames each, 6 FPS)."""
    S = 2

    # 1. Bold Animated ECG Waveform (96x36, 12 frames)
    W, H = 96 * S, 36 * S
    num_pts = 96
    wave_pts = []
    for i in range(num_pts):
        t = i / (num_pts - 1)
        x = (4 + i * (88 / (num_pts - 1))) * S
        y = (20 - ecg_y_norm(t) * 14.0) * S
        wave_pts.append((x, y, t))

    for frame in range(12):
        img = Image.new("RGBA", (W, H), TRANSPARENT)
        glow = Image.new("RGBA", (W, H), TRANSPARENT)
        d = ImageDraw.Draw(img)
        gd = ImageDraw.Draw(glow)

        head_t = (frame + 1) / 12.0
        for i in range(len(wave_pts) - 1):
            x1, y1, t1 = wave_pts[i]
            x2, y2, t2 = wave_pts[i + 1]

            if t1 < 0.55:
                r, g, b = 246, 44, 56
            elif t1 < 0.72:
                k = (t1 - 0.55) / 0.17
                r = int(246 * (1 - k) + 46 * k)
                g = int(44 * (1 - k) + 204 * k)
                b = int(56 * (1 - k) + 255 * k)
            else:
                r, g, b = 46, 204, 255

            if frame == 11:
                alpha = 250
            else:
                dist = head_t - t1
                if dist < 0:
                    dist += 1.0
                if dist < 0.10:
                    alpha = 255
                elif dist < 0.68:
                    alpha = int(255 * (1.0 - (dist - 0.10) / 0.70))
                else:
                    alpha = 52

            col = (r, g, b, max(45, min(255, alpha)))
            d.line([(x1, y1), (x2, y2)], fill=col, width=int(3.0 * S))
            if alpha > 150:
                gd.line([(x1, y1), (x2, y2)], fill=(r, g, b, 150), width=int(5.4 * S))

        if frame < 11:
            idx = min(len(wave_pts) - 1, int(head_t * (len(wave_pts) - 1)))
            hx, hy, _ = wave_pts[idx]
            gd.ellipse([hx - 6 * S, hy - 6 * S, hx + 6 * S, hy + 6 * S], fill=(255, 255, 255, 220))
            d.ellipse([hx - 3.2 * S, hy - 3.2 * S, hx + 3.2 * S, hy + 3.2 * S], fill=WHITE)

        glow = glow.filter(ImageFilter.GaussianBlur(radius=2.5 * S))
        out = Image.alpha_composite(glow, img)
        save_png(out.resize((96, 36), Image.LANCZOS), f"anim/ecg/ecg_{frame}.png")

    # 2. Bold SpO2 Pulse Wave (96x30, 12 frames)
    W, H = 96 * S, 30 * S
    for frame in range(12):
        img = Image.new("RGBA", (W, H), TRANSPARENT)
        d = ImageDraw.Draw(img)
        phase = frame / 12.0 * 2 * math.pi
        pts = []
        for i in range(88):
            t = i / 87.0
            x = (4 + i) * S
            val = math.sin(t * 4 * math.pi - phase) * 0.65 + math.sin(t * 8 * math.pi - phase * 2) * 0.25
            y = (15 - val * 9.5) * S
            pts.append((x, y))
        for i in range(len(pts) - 1):
            t = i / len(pts)
            a = int(140 + 115 * math.sin(t * math.pi))
            d.line([pts[i], pts[i + 1]], fill=(46, 204, 255, a), width=int(2.8 * S))
        save_png(img.resize((96, 30), Image.LANCZOS), f"anim/spo2/spo2_{frame}.png")

    # 3. Bold Stress Bio-Wave (96x28, 12 frames)
    W, H = 96 * S, 28 * S
    for frame in range(12):
        img = Image.new("RGBA", (W, H), TRANSPARENT)
        d = ImageDraw.Draw(img)
        phase = frame / 12.0 * 2 * math.pi
        pts = []
        for i in range(88):
            t = i / 87.0
            x = (4 + i) * S
            env = math.sin(t * math.pi)
            val = math.sin(t * 6 * math.pi - phase) * env
            y = (14 - val * 9.5) * S
            pts.append((x, y))
        for i in range(len(pts) - 1):
            t = i / len(pts)
            r = int(52 * (1 - t) + 255 * t)
            g = int(218 * (1 - t) + 184 * t)
            b = int(153 * (1 - t) + 36 * t)
            d.line([pts[i], pts[i + 1]], fill=(r, g, b, 245), width=int(2.8 * S))
        save_png(img.resize((96, 28), Image.LANCZOS), f"anim/stress/stress_{frame}.png")

    # 4. Chunky Animated Battery Icon (48x26, 12 frames)
    W, H = 48 * S, 26 * S
    for frame in range(12):
        img = Image.new("RGBA", (W, H), TRANSPARENT)
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([3 * S, 4 * S, 40 * S, 22 * S], radius=3 * S, outline=SILVER, width=int(2.6 * S))
        d.rounded_rectangle([41 * S, 8 * S, 45 * S, 18 * S], radius=1.5 * S, fill=SILVER)
        active_idx = frame % 5
        for b_i in range(4):
            bx1 = (7 + b_i * 7.5) * S
            bx2 = bx1 + 5.5 * S
            is_hi = (b_i == active_idx) or (frame == 11)
            col = CYAN_LIGHT if is_hi else (46, 204, 255, 170)
            d.rounded_rectangle([bx1, 8 * S, bx2, 18 * S], radius=1 * S, fill=col)
        save_png(img.resize((48, 26), Image.LANCZOS), f"anim/bat/bat_{frame}.png")

    # 5. Bolder Animated Walking Footprints (36x32, 12 frames)
    W, H = 36 * S, 32 * S
    for frame in range(12):
        img = Image.new("RGBA", (W, H), TRANSPARENT)
        d = ImageDraw.Draw(img)
        left_hi = (frame % 4) in (0, 1)
        c_left = CYAN_LIGHT if left_hi else (46, 204, 255, 145)
        c_right = (46, 204, 255, 145) if left_hi else CYAN_LIGHT
        y_off_l = -1.5 * S if left_hi else 1.5 * S
        y_off_r = 1.5 * S if left_hi else -1.5 * S
        d.ellipse([6 * S, 6 * S + y_off_l, 15 * S, 18 * S + y_off_l], fill=c_left)
        d.ellipse([7 * S, 20 * S + y_off_l, 14 * S, 27 * S + y_off_l], fill=c_left)
        d.ellipse([20 * S, 3 * S + y_off_r, 29 * S, 15 * S + y_off_r], fill=c_right)
        d.ellipse([21 * S, 17 * S + y_off_r, 28 * S, 24 * S + y_off_r], fill=c_right)
        save_png(img.resize((36, 32), Image.LANCZOS), f"anim/step/step_{frame}.png")

    # 6. Bold Animated Calorie Flame (34x36, 12 frames)
    W, H = 34 * S, 36 * S
    for frame in range(12):
        img = Image.new("RGBA", (W, H), TRANSPARENT)
        d = ImageDraw.Draw(img)
        sway = math.sin(frame / 12.0 * 2 * math.pi) * 2.2 * S
        outer = [
            (17 * S + sway, 3 * S),
            (26 * S, 15 * S),
            (27 * S, 25 * S),
            (17 * S, 33 * S),
            (7 * S, 25 * S),
            (8 * S, 15 * S),
        ]
        d.polygon(outer, fill=ORANGE)
        inner = [
            (17 * S + sway * 0.5, 12 * S),
            (22 * S, 21 * S),
            (17 * S, 29 * S),
            (12 * S, 21 * S),
        ]
        d.polygon(inner, fill=AMBER)
        save_png(img.resize((34, 36), Image.LANCZOS), f"anim/cal/cal_{frame}.png")


def generate_rings():
    """Generate thick, rugged 124x124 sub-dial progress rings."""
    S = 2
    W = 124 * S
    cx, cy = W // 2, W // 2
    r_out = 52 * S
    bbox = [cx - r_out, cy - r_out, cx + r_out, cy + r_out]

    # 1. Thick Heart Rate multi-color zone ring
    img = Image.new("RGBA", (W, W), TRANSPARENT)
    d = ImageDraw.Draw(img)
    zone_colors = [
        (132, 194, (46, 204, 255, 240)),
        (199, 256, (52, 218, 104, 240)),
        (261, 316, (236, 200, 42, 240)),
        (321, 375, (250, 124, 36, 240)),
        (380, 408, (246, 42, 52, 250)),
    ]
    for a1, a2, col in zone_colors:
        d.arc(bbox, start=a1, end=a2, fill=col, width=8 * S)
    save_png(img.resize((124, 124), Image.LANCZOS), "rings/hr_zone.png")

    # 2. Thick 10-segment glowing cyan battery ring (bat_0..bat_10)
    for lvl in range(11):
        img = Image.new("RGBA", (W, W), TRANSPARENT)
        glow = Image.new("RGBA", (W, W), TRANSPARENT)
        d = ImageDraw.Draw(img)
        gd = ImageDraw.Draw(glow)
        seg_count = 10
        span = 360 / seg_count
        gap = 7
        for seg in range(seg_count):
            a1 = -90 + seg * span + gap / 2
            a2 = -90 + (seg + 1) * span - gap / 2
            lit = seg < lvl
            if lit:
                col = CYAN_LIGHT if lvl > 2 else RED
                gcol = CYAN if lvl > 2 else RED
                d.arc(bbox, start=a1, end=a2, fill=col, width=9 * S)
                gd.arc(bbox, start=a1, end=a2, fill=gcol, width=13 * S)
            else:
                d.arc(bbox, start=a1, end=a2, fill=(38, 46, 58, 200), width=7 * S)
        glow = glow.filter(ImageFilter.GaussianBlur(radius=3 * S))
        out = Image.alpha_composite(glow, img)
        save_png(out.resize((124, 124), Image.LANCZOS), f"rings/bat_{lvl}.png")

    # 3. Bold radial tick progress ring for Steps (step_0..step_10)
    for lvl in range(11):
        img = Image.new("RGBA", (W, W), TRANSPARENT)
        d = ImageDraw.Draw(img)
        total_ticks = 36
        lit_ticks = int(round(lvl / 10.0 * total_ticks))
        r1, r2 = 43 * S, 52 * S
        for t in range(total_ticks):
            ang = math.radians(t * (360 / total_ticks))
            x1 = cx + r1 * math.sin(ang)
            y1 = cy - r1 * math.cos(ang)
            x2 = cx + r2 * math.sin(ang)
            y2 = cy - r2 * math.cos(ang)
            col = CYAN if t < lit_ticks else (64, 74, 86, 200)
            d.line([(x1, y1), (x2, y2)], fill=col, width=3 * S)
        save_png(img.resize((124, 124), Image.LANCZOS), f"rings/step_{lvl}.png")

    # 4. Heavy generic tactical ring
    img = Image.new("RGBA", (W, W), TRANSPARENT)
    d = ImageDraw.Draw(img)
    d.arc(bbox, start=0, end=360, fill=(52, 62, 76, 210), width=6 * S)
    d.arc(bbox, start=-125, end=-55, fill=CYAN, width=7 * S)
    d.arc(bbox, start=55, end=125, fill=CYAN, width=7 * S)
    save_png(img.resize((124, 124), Image.LANCZOS), "rings/generic.png")


def render_glyph(text, font_path, size, color, fixed_w=None, fixed_h=None, pad_x=1, pad_y=1):
    """Render bold crisp glyph to tightly-sized RGBA PNG."""
    S = 2
    font = ImageFont.truetype(font_path, size * S)
    tmp = Image.new("RGBA", (240 * S, 96 * S), TRANSPARENT)
    d = ImageDraw.Draw(tmp)
    bb = d.textbbox((0, 0), text, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    w = (fixed_w * S) if fixed_w else int(math.ceil(tw + pad_x * 2 * S))
    h = (fixed_h * S) if fixed_h else int(math.ceil(th + pad_y * 2 * S))
    out = Image.new("RGBA", (w, h), TRANSPARENT)
    od = ImageDraw.Draw(out)
    ox = (w - tw) / 2 - bb[0]
    oy = (h - th) / 2 - bb[1]
    od.text((ox, oy), text, font=font, fill=color)
    return out.resize((w // S, h // S), Image.LANCZOS)


def generate_fonts_and_icons():
    """Generate bolder bitmap fonts, CJK date/week glyphs, and crisp tactical icons."""
    # Bold Medium digits (for main sub-dials: 72, 82%, 98%)
    for d_i in range(10):
        save_png(render_glyph(str(d_i), FONT_SANS_BOLD, 23, WHITE, fixed_w=16, fixed_h=26), f"fonts/md/{d_i}.png")
    save_png(render_glyph("%", FONT_SANS_BOLD, 18, CYAN_LIGHT, fixed_w=18, fixed_h=26), "fonts/md/pct.png")
    save_png(render_glyph("°C", FONT_SANS_BOLD, 16, WHITE, fixed_w=23, fixed_h=26), "fonts/md/degc.png")
    save_png(render_glyph("-", FONT_SANS_BOLD, 22, WHITE, fixed_w=12, fixed_h=26), "fonts/md/minus.png")
    save_png(render_glyph(".", FONT_SANS_BOLD, 22, WHITE, fixed_w=8, fixed_h=26), "fonts/md/dot.png")
    save_png(render_glyph(":", FONT_SANS_BOLD, 22, CYAN, fixed_w=9, fixed_h=26), "fonts/md/colon.png")

    # Bold Small digits (for bottom dual sub-dial & date box: 12月28日, 8426, 18°C)
    for d_i in range(10):
        save_png(render_glyph(str(d_i), FONT_SANS_BOLD, 17, WHITE, fixed_w=12, fixed_h=20), f"fonts/sm/{d_i}.png")
    save_png(render_glyph("月", FONT_CJK_BOLD, 15, SILVER, fixed_w=16, fixed_h=20), "fonts/sm/month.png")
    save_png(render_glyph("日", FONT_CJK_BOLD, 15, SILVER, fixed_w=16, fixed_h=20), "fonts/sm/day.png")
    save_png(render_glyph("°C", FONT_SANS_BOLD, 13, WHITE, fixed_w=19, fixed_h=20), "fonts/sm/degc.png")
    save_png(render_glyph("-", FONT_SANS_BOLD, 16, WHITE, fixed_w=9, fixed_h=20), "fonts/sm/minus.png")
    save_png(render_glyph("%", FONT_SANS_BOLD, 14, CYAN_LIGHT, fixed_w=15, fixed_h=20), "fonts/sm/pct.png")
    save_png(render_glyph(":", FONT_SANS_BOLD, 17, CYAN, fixed_w=8, fixed_h=20), "fonts/sm/colon.png")
    save_png(render_glyph(".", FONT_SANS_BOLD, 17, WHITE, fixed_w=7, fixed_h=20), "fonts/sm/dot.png")

    # Bold Traditional Chinese Weekday glyphs (IMG_WEEK: 0=Mon..6=Sun)
    weeks_tc = ["週一", "週二", "週三", "週四", "週五", "週六", "週日"]
    weeks_sc = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
    weeks_en = ["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"]
    for i in range(7):
        save_png(render_glyph(weeks_tc[i], FONT_CJK_BOLD, 18, WHITE, fixed_w=52, fixed_h=24), f"fonts/week_tc/{i}.png")
        save_png(render_glyph(weeks_sc[i], FONT_CJK_BOLD, 18, WHITE, fixed_w=52, fixed_h=24), f"fonts/week_sc/{i}.png")
        save_png(render_glyph(weeks_en[i], FONT_SANS_BOLD, 15, WHITE, fixed_w=52, fixed_h=24), f"fonts/week_en/{i}.png")

    # Bold unit labels
    labels = {
        "bpm": ("BPM", GREY_LIGHT),
        "spo2": ("SpO2", CYAN),
        "stress": ("STRESS", AMBER),
        "kcal": ("KCAL", ORANGE),
        "km": ("KM", CYAN),
        "stand": ("STAND", GREEN),
        "steps": ("STEPS", CYAN),
        "bat": ("BAT", CYAN_LIGHT),
        "temp": ("TEMP", AMBER),
        "time": ("TIME", CYAN_LIGHT),
    }
    for key, (txt, col) in labels.items():
        save_png(render_glyph(txt, FONT_SANS_BOLD, 11, col, fixed_w=52, fixed_h=15), f"icons/lbl_{key}.png")

    # Bold static icons
    S = 2
    # Heart icon with ECG pulse line (26x24)
    img = Image.new("RGBA", (26 * S, 24 * S), TRANSPARENT)
    d = ImageDraw.Draw(img)
    d.ellipse([2 * S, 2 * S, 14 * S, 14 * S], fill=RED)
    d.ellipse([12 * S, 2 * S, 24 * S, 14 * S], fill=RED)
    d.polygon([(3 * S, 10 * S), (23 * S, 10 * S), (13 * S, 22 * S)], fill=RED)
    d.line([(6 * S, 11 * S), (10 * S, 11 * S), (12 * S, 6 * S), (14 * S, 16 * S), (16 * S, 11 * S), (20 * S, 11 * S)],
           fill=WHITE, width=int(1.8 * S))
    save_png(img.resize((26, 24), Image.LANCZOS), "icons/heart.png")

    # Weather sun + cloud icon (30x24)
    img = Image.new("RGBA", (30 * S, 24 * S), TRANSPARENT)
    d = ImageDraw.Draw(img)
    d.ellipse([14 * S, 2 * S, 25 * S, 13 * S], fill=AMBER)
    d.ellipse([5 * S, 9 * S, 16 * S, 20 * S], fill=WHITE)
    d.ellipse([11 * S, 6 * S, 22 * S, 18 * S], fill=WHITE)
    d.ellipse([16 * S, 11 * S, 25 * S, 20 * S], fill=WHITE)
    d.rectangle([10 * S, 13 * S, 21 * S, 20 * S], fill=WHITE)
    save_png(img.resize((30, 24), Image.LANCZOS), "icons/weather.png")

    # Distance pin icon (26x24)
    img = Image.new("RGBA", (26 * S, 24 * S), TRANSPARENT)
    d = ImageDraw.Draw(img)
    d.ellipse([6 * S, 2 * S, 20 * S, 16 * S], fill=CYAN)
    d.polygon([(7 * S, 12 * S), (19 * S, 12 * S), (13 * S, 22 * S)], fill=CYAN)
    d.ellipse([10 * S, 6 * S, 16 * S, 12 * S], fill=BLACK)
    save_png(img.resize((26, 24), Image.LANCZOS), "icons/distance.png")

    # Stand icon (26x24)
    img = Image.new("RGBA", (26 * S, 24 * S), TRANSPARENT)
    d = ImageDraw.Draw(img)
    d.ellipse([10 * S, 2 * S, 16 * S, 8 * S], fill=GREEN)
    d.rounded_rectangle([9 * S, 9 * S, 17 * S, 17 * S], radius=2 * S, fill=GREEN)
    d.line([(11 * S, 17 * S), (10 * S, 23 * S)], fill=GREEN, width=int(2.6 * S))
    d.line([(15 * S, 17 * S), (16 * S, 23 * S)], fill=GREEN, width=int(2.6 * S))
    save_png(img.resize((26, 24), Image.LANCZOS), "icons/stand.png")

    # SpO2 droplet icon (26x24)
    img = Image.new("RGBA", (26 * S, 24 * S), TRANSPARENT)
    d = ImageDraw.Draw(img)
    d.polygon([(13 * S, 2 * S), (21 * S, 14 * S), (5 * S, 14 * S)], fill=CYAN)
    d.ellipse([5 * S, 10 * S, 21 * S, 23 * S], fill=CYAN)
    d.ellipse([9 * S, 14 * S, 14 * S, 19 * S], fill=CYAN_LIGHT)
    save_png(img.resize((26, 24), Image.LANCZOS), "icons/spo2.png")

    # Stress gauge icon (26x24)
    img = Image.new("RGBA", (26 * S, 24 * S), TRANSPARENT)
    d = ImageDraw.Draw(img)
    d.arc([3 * S, 4 * S, 23 * S, 24 * S], start=180, end=360, fill=AMBER, width=4 * S)
    d.line([(13 * S, 16 * S), (19 * S, 9 * S)], fill=WHITE, width=int(2.6 * S))
    d.ellipse([10 * S, 13 * S, 16 * S, 19 * S], fill=WHITE)
    save_png(img.resize((26, 24), Image.LANCZOS), "icons/stress.png")


def generate_edit_assets():
    """Generate WATCHFACE_EDIT_GROUP masks, selection rings (124x124 / 112x68), tips, and previews."""
    S = 2

    save_png(Image.new("RGBA", (480, 480), (0, 0, 0, 155)), "edit/mask_100.png")
    save_png(Image.new("RGBA", (480, 480), (0, 0, 0, 95)), "edit/mask_70.png")

    for name, col, width in [
        ("select_circle.png", CYAN, 4),
        ("unselect_circle.png", (140, 150, 165, 175), 2.5),
    ]:
        img = Image.new("RGBA", (124 * S, 124 * S), TRANSPARENT)
        d = ImageDraw.Draw(img)
        d.ellipse([2 * S, 2 * S, 122 * S, 122 * S], outline=col, width=int(width * S))
        save_png(img.resize((124, 124), Image.LANCZOS), f"edit/{name}")

    for name, col, width in [
        ("select_box.png", CYAN, 4),
        ("unselect_box.png", (140, 150, 165, 175), 2.5),
    ]:
        img = Image.new("RGBA", (112 * S, 68 * S), TRANSPARENT)
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([2 * S, 2 * S, 110 * S, 66 * S], radius=8 * S, outline=col, width=int(width * S))
        save_png(img.resize((112, 68), Image.LANCZOS), f"edit/{name}")

    img = Image.new("RGBA", (130 * S, 36 * S), TRANSPARENT)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([2 * S, 2 * S, 128 * S, 34 * S], radius=16 * S, fill=(236, 240, 244, 248), outline=CYAN, width=int(2.5 * S))
    save_png(img.resize((130, 36), Image.LANCZOS), "edit/tips_bg.png")

    circle_previews = [
        ("heart", "心率", "ECG", RED),
        ("bat", "電量", "82%", CYAN),
        ("step", "步數", "8426", CYAN_LIGHT),
        ("spo2", "血氧", "98%", CYAN),
        ("stress", "壓力", "32", AMBER),
        ("cal", "熱量", "420", ORANGE),
        ("weather", "天氣", "18°C", AMBER),
        ("distance", "距離", "6.2K", CYAN),
        ("stand", "站立", "9/12", GREEN),
    ]
    for key, title, sample, col in circle_previews:
        img = Image.new("RGBA", (124 * S, 124 * S), TRANSPARENT)
        d = ImageDraw.Draw(img)
        d.ellipse([6 * S, 6 * S, 118 * S, 118 * S], fill=(12, 18, 26, 230), outline=col, width=4 * S)
        f1 = ImageFont.truetype(FONT_CJK_BOLD, 18 * S)
        f2 = ImageFont.truetype(FONT_SANS_BOLD, 16 * S)
        bb1 = d.textbbox((0, 0), title, font=f1)
        d.text(((124 * S - (bb1[2] - bb1[0])) / 2 - bb1[0], 34 * S - bb1[1]), title, font=f1, fill=WHITE)
        bb2 = d.textbbox((0, 0), sample, font=f2)
        d.text(((124 * S - (bb2[2] - bb2[0])) / 2 - bb2[0], 66 * S - bb2[1]), sample, font=f2, fill=col)
        save_png(img.resize((124, 124), Image.LANCZOS), f"edit/prev_{key}.png")

    box_previews = [
        ("date", "日期", "12/28", WHITE),
        ("time", "時間", "10:10", CYAN),
        ("weather", "天氣", "18°C", AMBER),
        ("bat", "電量", "82%", CYAN_LIGHT),
        ("heart", "心率", "72", RED),
        ("spo2", "血氧", "98%", CYAN),
    ]
    for key, title, sample, col in box_previews:
        img = Image.new("RGBA", (112 * S, 68 * S), TRANSPARENT)
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([3 * S, 3 * S, 109 * S, 65 * S], radius=8 * S, fill=(12, 18, 26, 235), outline=col, width=3 * S)
        f1 = ImageFont.truetype(FONT_CJK_BOLD, 14 * S)
        f2 = ImageFont.truetype(FONT_SANS_BOLD, 14 * S)
        bb1 = d.textbbox((0, 0), title, font=f1)
        d.text(((112 * S - (bb1[2] - bb1[0])) / 2 - bb1[0], 11 * S - bb1[1]), title, font=f1, fill=WHITE)
        bb2 = d.textbbox((0, 0), sample, font=f2)
        d.text(((112 * S - (bb2[2] - bb2[0])) / 2 - bb2[0], 36 * S - bb2[1]), sample, font=f2, fill=col)
        save_png(img.resize((112, 68), Image.LANCZOS), f"edit/prev_box_{key}.png")


def generate_preview_icon(bg_img):
    """Composite a 324x324 watchface selector preview icon.png + 480x480 full preview."""
    canvas = bg_img.copy()

    # Left HR sub-dial (x=70, y=178, 124x124)
    canvas.alpha_composite(Image.open(os.path.join(ASSETS_DIR, "rings/hr_zone.png")), (70, 178))
    canvas.alpha_composite(Image.open(os.path.join(ASSETS_DIR, "icons/heart.png")), (119, 193))
    canvas.alpha_composite(Image.open(os.path.join(ASSETS_DIR, "anim/ecg/ecg_11.png")), (84, 217))
    canvas.alpha_composite(Image.open(os.path.join(ASSETS_DIR, "fonts/md/7.png")), (116, 251))
    canvas.alpha_composite(Image.open(os.path.join(ASSETS_DIR, "fonts/md/2.png")), (133, 251))
    canvas.alpha_composite(Image.open(os.path.join(ASSETS_DIR, "icons/lbl_bpm.png")), (106, 276))

    # Right Battery sub-dial (x=286, y=178, 124x124)
    canvas.alpha_composite(Image.open(os.path.join(ASSETS_DIR, "rings/bat_8.png")), (286, 178))
    canvas.alpha_composite(Image.open(os.path.join(ASSETS_DIR, "anim/bat/bat_11.png")), (324, 206))
    canvas.alpha_composite(Image.open(os.path.join(ASSETS_DIR, "fonts/md/8.png")), (322, 239))
    canvas.alpha_composite(Image.open(os.path.join(ASSETS_DIR, "fonts/md/2.png")), (339, 239))
    canvas.alpha_composite(Image.open(os.path.join(ASSETS_DIR, "fonts/md/pct.png")), (356, 239))

    # Bottom Steps + Weather sub-dial (x=178, y=286, 124x124)
    canvas.alpha_composite(Image.open(os.path.join(ASSETS_DIR, "rings/step_8.png")), (178, 286))
    canvas.alpha_composite(Image.open(os.path.join(ASSETS_DIR, "anim/step/step_0.png")), (222, 297))
    for idx, ch in enumerate("8426"):
        canvas.alpha_composite(Image.open(os.path.join(ASSETS_DIR, f"fonts/sm/{ch}.png")), (216 + idx * 12, 328))
    canvas.alpha_composite(Image.open(os.path.join(ASSETS_DIR, "icons/weather.png")), (225, 349))
    for idx, ch in enumerate(["1", "8", "degc"]):
        canvas.alpha_composite(Image.open(os.path.join(ASSETS_DIR, f"fonts/sm/{ch}.png")), (218 + idx * 12, 372))

    # Bottom-Right Date box (x=302, y=314, 112x68)
    x_cur = 315
    for ch in ["1", "2", "month", "2", "8", "day"]:
        dg = Image.open(os.path.join(ASSETS_DIR, f"fonts/sm/{ch}.png"))
        canvas.alpha_composite(dg, (x_cur, 326))
        x_cur += dg.width
    canvas.alpha_composite(Image.open(os.path.join(ASSETS_DIR, "fonts/week_tc/0.png")), (332, 350))

    # Composite chunky hands at 10:10:36
    def paste_hand(path, pivot_x, pivot_y, angle_deg):
        h_img = Image.open(os.path.join(ASSETS_DIR, path))
        big = Image.new("RGBA", (480, 480), TRANSPARENT)
        big.alpha_composite(h_img, (240 - pivot_x, 240 - pivot_y))
        rot = big.rotate(-angle_deg, resample=Image.BICUBIC, center=(240, 240))
        canvas.alpha_composite(rot)

    paste_hand("hands/hour.png", 23, 120, 305)
    paste_hand("hands/minute.png", 20, 174, 58)
    paste_hand("hands/second.png", 22, 194, 218)
    canvas.alpha_composite(Image.open(os.path.join(ASSETS_DIR, "hands/cover.png")), (225, 225))

    mask = Image.new("L", (480, 480), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, 479, 479], fill=255)
    out = Image.new("RGBA", (480, 480), TRANSPARENT)
    out.paste(canvas, (0, 0), mask)

    save_png(out.resize((324, 324), Image.LANCZOS), "icon.png")
    out.save(os.path.join(BASE_DIR, "preview_480.png"), "PNG", optimize=True)


def main():
    print("Generating RUGGED EMT-Paramedic Amazfit Balance assets (no AOD)...")
    bg = generate_background()
    generate_hands()
    generate_animations()
    generate_rings()
    generate_fonts_and_icons()
    generate_edit_assets()
    generate_preview_icon(bg)
    print(f"Done! Rugged assets generated in {ASSETS_DIR}")


if __name__ == "__main__":
    main()
