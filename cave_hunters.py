#!/usr/bin/env -S uv run
# /// script
# requires-python = ">=3.10"
# dependencies = ["Pillow"]
# ///
"""Add prehistoric cave-painting hunter silhouettes to any dark wallpaper.

Overlays cave art style hunters, deer, handprints, and symbols onto a wallpaper.
Figures are drawn in muted tones that blend with dark backgrounds.

Usage:
    uv run cave_hunters.py input.png
    uv run cave_hunters.py input.png -o output.png
    uv run cave_hunters.py input.png --alpha 60 --color "100,140,160"
    uv run cave_hunters.py input.png --seed 123
"""

import argparse
import math
import random
import sys
from pathlib import Path

from PIL import Image, ImageDraw


# --- Drawing primitives (cave-painting style) ---


def draw_cave_hunter_with_spear(draw, cx, cy, scale=1.0, color=(50, 70, 80), alpha=35, flip=False):
    """Draw a prehistoric cave-painting style hunter with a spear, running pose."""
    col = (*color, alpha)
    s = scale
    fx = -1 if flip else 1

    def p(x, y):
        return (cx + fx * x * s, cy + y * s)

    draw.line([p(0, -20), p(10, 10)], fill=col, width=max(3, int(5 * s)))

    r = int(12 * s)
    hx, hy = p(0, -32)
    draw.ellipse([hx - r, hy - r, hx + r, hy + r], fill=col)

    draw.line([p(4, -8), p(30, -35)], fill=col, width=max(2, int(4 * s)))

    draw.line([p(25, -30), p(70, -65)], fill=col, width=max(2, int(3 * s)))
    tip = p(70, -65)
    tip2 = p(74, -60)
    tip3 = p(66, -60)
    draw.polygon([tip, tip2, tip3], fill=col)

    draw.line([p(4, -8), p(-15, 5)], fill=col, width=max(2, int(4 * s)))

    draw.line([p(10, 10), p(30, 30)], fill=col, width=max(2, int(4 * s)))
    draw.line([p(30, 30), p(35, 50)], fill=col, width=max(2, int(3 * s)))

    draw.line([p(10, 10), p(-15, 35)], fill=col, width=max(2, int(4 * s)))
    draw.line([p(-15, 35), p(-25, 50)], fill=col, width=max(2, int(3 * s)))


def draw_cave_hunter_bow(draw, cx, cy, scale=1.0, color=(50, 70, 80), alpha=35, flip=False):
    """Draw a hunter with a bow, aiming pose."""
    col = (*color, alpha)
    s = scale
    fx = -1 if flip else 1

    def p(x, y):
        return (cx + fx * x * s, cy + y * s)

    draw.line([p(0, -18), p(5, 12)], fill=col, width=max(3, int(5 * s)))

    r = int(11 * s)
    hx, hy = p(-2, -30)
    draw.ellipse([hx - r, hy - r, hx + r, hy + r], fill=col)

    draw.line([p(3, -10), p(-25, -15)], fill=col, width=max(2, int(4 * s)))
    draw.line([p(3, -10), p(35, -20)], fill=col, width=max(2, int(4 * s)))

    bow_pts = []
    for t in range(20):
        angle = -math.pi / 3 + (2 * math.pi / 3) * t / 19
        bx = cx + fx * (35 + 25 * math.cos(angle)) * s
        by = cy + (-20 + 35 * math.sin(angle)) * s
        bow_pts.append((bx, by))
    for i in range(len(bow_pts) - 1):
        draw.line([bow_pts[i], bow_pts[i + 1]], fill=col, width=max(2, int(3 * s)))

    draw.line([bow_pts[0], p(-25, -15)], fill=col, width=max(1, int(2 * s)))
    draw.line([bow_pts[-1], p(-25, -15)], fill=col, width=max(1, int(2 * s)))

    draw.line([p(-25, -15), p(55, -22)], fill=col, width=max(1, int(2 * s)))

    draw.line([p(5, 12), p(18, 45)], fill=col, width=max(2, int(4 * s)))
    draw.line([p(18, 45), p(20, 55)], fill=col, width=max(2, int(3 * s)))
    draw.line([p(5, 12), p(-10, 45)], fill=col, width=max(2, int(4 * s)))
    draw.line([p(-10, 45), p(-15, 55)], fill=col, width=max(2, int(3 * s)))


def draw_deer(draw, cx, cy, scale=1.0, color=(50, 70, 80), alpha=28, flip=False):
    """Draw a running deer/prey silhouette in cave-painting style."""
    col = (*color, alpha)
    s = scale
    fx = -1 if flip else 1

    def p(x, y):
        return (cx + fx * x * s, cy + y * s)

    draw.line([p(-25, 0), p(25, 0)], fill=col, width=max(4, int(8 * s)))

    draw.line([p(25, 0), p(35, -15)], fill=col, width=max(3, int(5 * s)))
    r = int(8 * s)
    hx, hy = p(38, -20)
    draw.ellipse([hx - r, hy - r, hx + r, hy + r], fill=col)

    draw.line([p(38, -28), p(42, -45)], fill=col, width=max(1, int(2 * s)))
    draw.line([p(42, -45), p(48, -50)], fill=col, width=max(1, int(2 * s)))
    draw.line([p(42, -45), p(36, -52)], fill=col, width=max(1, int(2 * s)))
    draw.line([p(38, -28), p(32, -42)], fill=col, width=max(1, int(2 * s)))
    draw.line([p(32, -42), p(28, -48)], fill=col, width=max(1, int(2 * s)))

    draw.line([p(15, 5), p(25, 30)], fill=col, width=max(2, int(3 * s)))
    draw.line([p(20, 5), p(35, 25)], fill=col, width=max(2, int(3 * s)))

    draw.line([p(-15, 5), p(-25, 30)], fill=col, width=max(2, int(3 * s)))
    draw.line([p(-20, 5), p(-35, 25)], fill=col, width=max(2, int(3 * s)))

    draw.line([p(-25, -2), p(-32, -8)], fill=col, width=max(1, int(2 * s)))


def draw_dots_trail(draw, x1, y1, x2, y2, color, alpha=20, count=8):
    """Draw small dots like a cave painting trail/path."""
    col = (*color, alpha)
    for i in range(count):
        t = i / max(count - 1, 1)
        x = x1 + (x2 - x1) * t + random.randint(-15, 15)
        y = y1 + (y2 - y1) * t + random.randint(-15, 15)
        r = random.randint(3, 6)
        draw.ellipse([x - r, y - r, x + r, y + r], fill=col)


def draw_handprint(draw, cx, cy, scale=1.0, color=(50, 70, 80), alpha=18):
    """Draw a stylized cave handprint."""
    col = (*color, alpha)
    s = scale
    r = int(18 * s)
    draw.ellipse([cx - r, cy - int(r * 0.8), cx + r, cy + int(r * 0.8)], fill=col)
    finger_angles = [-0.5, -0.25, 0, 0.25, 0.5]
    finger_lengths = [22, 28, 30, 27, 20]
    for angle, length in zip(finger_angles, finger_lengths):
        fx = cx + int(math.sin(angle) * length * s)
        fy = cy - int(r * 0.8) - int(math.cos(angle) * length * s)
        fw = max(3, int(5 * s))
        draw.line([(cx + int(math.sin(angle) * 5 * s), cy - int(r * 0.7)), (fx, fy)],
                  fill=col, width=fw)


# --- Composition logic ---


def generate_color_palette(base_rgb):
    """Generate 5 color variants from a base RGB tuple."""
    r, g, b = base_rgb
    return [
        (r, g, b),
        (r + 20, g + 15, b + 10),
        (r - 10, g - 10, b - 10),
        (r + 10, g + 5, b),
        (r + 30, g + 25, b + 20),
    ]


def compose_hunting_scene(draw, W, H, colors, base_alpha):
    """Place hunting figures proportionally across the wallpaper."""
    # Scale factor relative to a 5120x2880 reference
    sx = W / 5120
    sy = H / 2880
    s = min(sx, sy)

    def a(pct):
        """Alpha as percentage of base_alpha."""
        return int(base_alpha * pct / 100)

    # --- RIGHT SIDE - main hunting party ---
    draw_cave_hunter_with_spear(draw, int(4200 * sx), int(800 * sy),
                                scale=2.8 * s, color=colors[0], alpha=a(100), flip=True)
    draw_cave_hunter_bow(draw, int(4500 * sx), int(950 * sy),
                         scale=2.5 * s, color=colors[1], alpha=a(89), flip=True)
    draw_cave_hunter_with_spear(draw, int(4750 * sx), int(850 * sy),
                                scale=2.2 * s, color=colors[2], alpha=a(78), flip=True)

    draw_deer(draw, int(3850 * sx), int(750 * sy),
              scale=2.5 * s, color=colors[3], alpha=a(83), flip=True)
    draw_deer(draw, int(3550 * sx), int(680 * sy),
              scale=1.8 * s, color=colors[4], alpha=a(67), flip=True)

    # --- BOTTOM RIGHT - smaller scene ---
    draw_cave_hunter_with_spear(draw, int(4300 * sx), int(2200 * sy),
                                scale=2.0 * s, color=colors[2], alpha=a(78), flip=True)
    draw_cave_hunter_bow(draw, int(4600 * sx), int(2300 * sy),
                         scale=1.8 * s, color=colors[0], alpha=a(72), flip=True)
    draw_deer(draw, int(3950 * sx), int(2150 * sy),
              scale=1.8 * s, color=colors[1], alpha=a(67), flip=True)

    # --- LEFT SIDE - hunting party moving right ---
    draw_cave_hunter_with_spear(draw, int(350 * sx), int(600 * sy),
                                scale=2.5 * s, color=colors[0], alpha=a(89))
    draw_cave_hunter_bow(draw, int(150 * sx), int(750 * sy),
                         scale=2.2 * s, color=colors[1], alpha=a(78))
    draw_cave_hunter_with_spear(draw, int(500 * sx), int(900 * sy),
                                scale=2.0 * s, color=colors[2], alpha=a(72))

    # --- BOTTOM LEFT - stalking group ---
    draw_cave_hunter_with_spear(draw, int(250 * sx), int(2100 * sy),
                                scale=2.2 * s, color=colors[3], alpha=a(83))
    draw_cave_hunter_bow(draw, int(450 * sx), int(2300 * sy),
                         scale=2.0 * s, color=colors[0], alpha=a(76))
    draw_cave_hunter_with_spear(draw, int(100 * sx), int(2450 * sy),
                                scale=1.8 * s, color=colors[4], alpha=a(67))

    draw_deer(draw, int(700 * sx), int(550 * sy),
              scale=2.0 * s, color=colors[2], alpha=a(67))

    # --- Decorative cave art elements ---
    # Dot trails
    draw_dots_trail(draw, int(4800 * sx), int(900 * sy), int(4200 * sx), int(800 * sy),
                    colors[1], alpha=a(61), count=12)
    draw_dots_trail(draw, int(3850 * sx), int(750 * sy), int(3550 * sx), int(680 * sy),
                    colors[2], alpha=a(50), count=8)
    draw_dots_trail(draw, int(150 * sx), int(750 * sy), int(500 * sx), int(900 * sy),
                    colors[3], alpha=a(50), count=10)

    # Handprints
    draw_handprint(draw, int(4900 * sx), int(500 * sy),
                   scale=2.0 * s, color=colors[0], alpha=a(56))
    draw_handprint(draw, int(4700 * sx), int(2600 * sy),
                   scale=1.5 * s, color=colors[1], alpha=a(50))
    draw_handprint(draw, int(4950 * sx), int(1500 * sy),
                   scale=1.8 * s, color=colors[2], alpha=a(53))
    draw_handprint(draw, int(80 * sx), int(1400 * sy),
                   scale=1.8 * s, color=colors[1], alpha=a(53))

    # Sun symbol
    sun_col = (*colors[4], a(61))
    sun_x, sun_y = int(4850 * sx), int(1200 * sy)
    sun_r = int(25 * s)
    draw.ellipse([sun_x - sun_r, sun_y - sun_r, sun_x + sun_r, sun_y + sun_r],
                 outline=sun_col, width=max(2, int(3 * s)))
    dot_r = int(5 * s)
    draw.ellipse([sun_x - dot_r, sun_y - dot_r, sun_x + dot_r, sun_y + dot_r], fill=sun_col)

    # Zigzag (water symbol)
    zig_col = (*colors[3], a(56))
    zig_pts = []
    for i in range(8):
        zig_pts.append((int((4600 + i * 40) * sx), int((1800 + (20 if i % 2 == 0 else -20)) * sy)))
    for i in range(len(zig_pts) - 1):
        draw.line([zig_pts[i], zig_pts[i + 1]], fill=zig_col, width=max(2, int(3 * s)))


def parse_color(color_str):
    """Parse 'R,G,B' string into tuple."""
    parts = [int(x.strip()) for x in color_str.split(",")]
    if len(parts) != 3 or not all(0 <= x <= 255 for x in parts):
        raise argparse.ArgumentTypeError(f"Invalid color: {color_str}. Use R,G,B format (0-255).")
    return tuple(parts)


def main():
    parser = argparse.ArgumentParser(
        description="Add prehistoric cave-painting hunter silhouettes to any dark wallpaper.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="Examples:\n"
               "  uv run cave_hunters.py wallpaper.png\n"
               "  uv run cave_hunters.py wallpaper.png -o result.png\n"
               '  uv run cave_hunters.py wallpaper.png --alpha 60 --color "100,140,160"\n'
               "  uv run cave_hunters.py wallpaper.png --seed 99\n",
    )
    parser.add_argument("input", help="Path to the input wallpaper image")
    parser.add_argument("-o", "--output", help="Output path (default: <input>_hunters.<ext>)")
    parser.add_argument("--alpha", type=int, default=90,
                        help="Base alpha/opacity for figures (0-255, default: 90)")
    parser.add_argument("--color", type=parse_color, default=(100, 140, 160),
                        help="Base color as R,G,B (default: 100,140,160)")
    parser.add_argument("--seed", type=int, default=42,
                        help="Random seed for reproducible placement (default: 42)")

    args = parser.parse_args()

    random.seed(args.seed)

    input_path = Path(args.input)
    if not input_path.exists():
        print(f"Error: {input_path} not found", file=sys.stderr)
        sys.exit(1)

    if args.output:
        output_path = Path(args.output)
    else:
        output_path = input_path.with_stem(f"{input_path.stem}_hunters")

    base = Image.open(input_path)
    W, H = base.size
    print(f"Input: {input_path} ({W}x{H})")

    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    colors = generate_color_palette(args.color)
    compose_hunting_scene(draw, W, H, colors, args.alpha)

    base_rgba = base.convert("RGBA")
    result = Image.alpha_composite(base_rgba, overlay)
    final = result.convert("RGB")

    final.save(output_path)
    print(f"Output: {output_path}")


if __name__ == "__main__":
    main()
