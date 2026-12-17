#!/usr/bin/env python3
"""Generate print.png and demo.gif (PIL only, offline, deterministic).

Reflects the real UI: ice-blue glass dashboard, factory funnel whose segment
widths are station capacities, narrow rose bottleneck segment, KPI cards.
"""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
ACCENT = "#38bdf8"
ACCENT2 = "#bae6fd"
ROSE = "#fb7185"
STATIONS = [("Cutting", 145.7), ("Welding", 103.0), ("Painting", 49.5),
            ("Assembly", 226.2), ("Inspection", 232.3)]


def font(size, bold=False):
    p = ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold
         else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
    if os.path.exists(p):
        return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def hx(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))


def frame(t=0.0):
    W, H = 1200, 750
    img = Image.new("RGB", (W, H), (3, 13, 24))
    d = ImageDraw.Draw(img, "RGBA")
    for y in range(H):
        d.line([(0, y), (W, y)], fill=(int(3 + 8 * y / H), int(13 + 22 * y / H),
                                        int(24 + 34 * y / H)))
    d.ellipse([-180, -220, 420, 320], fill=hx(ACCENT) + (50,))
    d.ellipse([820, 420, 1360, 900], fill=hx(ACCENT2) + (38,))
    d.rounded_rectangle([48, 36, 640, 92], 28, fill=(255, 255, 255, 18),
                        outline=(255, 255, 255, 45))
    d.text((72, 50), "ARA 1226 · Production Consultant", font=font(25, True),
           fill=(224, 242, 254))
    for i, lab in enumerate(["EN", "PT", "ES"]):
        x = 930 + i * 72
        d.rounded_rectangle([x, 36, x + 60, 92], 28,
                            fill=hx(ACCENT) if i == 0 else (255, 255, 255, 20))
        d.text((x + 16, 52), lab, font=font(20, True),
               fill=(8, 47, 73) if i == 0 else (220, 240, 250))
    d.text((52, 118), "Line funnel — find the bottleneck", font=font(30, True),
           fill=(240, 249, 255))
    # funnel panel
    d.rounded_rectangle([48, 180, 700, 690], 32, fill=(255, 255, 255, 14),
                        outline=(186, 230, 253, 60), width=2)
    max_cap = 232.3
    cx, y = 374, 212
    for name, cap in STATIONS:
        bottle = name == "Painting"
        w = max(390 if bottle else 150, cap / max_cap * 560)
        pulse = int(10 * t) if bottle else 0
        col = hx(ROSE) if bottle else hx(ACCENT)
        d.rounded_rectangle([cx - w / 2 - pulse, y, cx + w / 2 + pulse, y + 62], 16,
                            fill=col + (235,))
        label = f"{name}  {cap:.1f}/h" + ("  BOTTLENECK" if bottle else "")
        tw = d.textlength(label, font=font(21, True))
        d.text((cx - tw / 2, y + 18), label, font=font(21, True),
               fill=(76, 5, 25) if bottle else (8, 47, 73))
        y += 62
        if name != "Inspection":
            d.polygon([(cx - 12, y + 4), (cx + 12, y + 4), (cx, y + 24)],
                      fill=hx(ACCENT2))
            y += 30
    # side KPI cards
    cards = [("LINE CAPACITY", "49.5/h"), ("BOTTLENECK", "Painting"),
             ("DEMAND", "60/h · takt 60s")]
    for i, (lab, val) in enumerate(cards):
        yy = 180 + i * 132
        d.rounded_rectangle([732, yy, 1152, yy + 112], 28, fill=(255, 255, 255, 16),
                            outline=(186, 230, 253, 55))
        d.text((762, yy + 18), lab, font=font(19, True), fill=hx(ACCENT2))
        d.text((762, yy + 48), val, font=font(36, True),
               fill=hx(ROSE) if i == 1 else (255, 255, 255))
    d.rounded_rectangle([732, 576, 1152, 690], 28, fill=(251, 113, 133, 40),
                        outline=hx(ROSE) + (200,), width=2)
    d.text((762, 596), "Missing 10.5/h — one more", font=font(22, True),
           fill=(255, 228, 235))
    d.text((762, 630), "painter lifts line to 74.2/h", font=font(22, True),
           fill=(255, 228, 235))
    return img


def main():
    os.makedirs(os.path.join(ROOT, "assets"), exist_ok=True)
    frame(0.35).save(os.path.join(ROOT, "assets", "print.png"))
    frames = [frame(i / 11) for i in range(12)]
    frames[0].save(os.path.join(ROOT, "assets", "demo.gif"), save_all=True,
                   append_images=frames[1:], duration=140, loop=0)
    print("assets ok")


if __name__ == "__main__":
    main()
