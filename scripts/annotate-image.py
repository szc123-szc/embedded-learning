import argparse
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

FONT_PATH = r"C:\Windows\Fonts\Dengb.ttf"
FALLBACK_FONT = r"C:\Windows\Fonts\simhei.ttf"


def load_font(size: int) -> ImageFont.FreeTypeFont:
    for path in (FONT_PATH, FALLBACK_FONT):
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def hex_to_rgba(color: str, alpha: int = 255):
    c = color.lstrip("#")
    if len(c) == 3:
        c = "".join(ch * 2 for ch in c)
    return (int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16), alpha)


def clamp(val, lo, hi):
    return max(lo, min(hi, val))


def annotate(image_path: Path, json_path: Path, out_path: Path):
    base = Image.open(image_path).convert("RGBA")
    w, h = base.size
    scale = 2
    sw, sh = w * scale, h * scale

    canvas = base.resize((sw, sh), Image.Resampling.LANCZOS)
    overlay = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    data = json.loads(json_path.read_text(encoding="utf-8"))
    items = data.get("items", [])

    font_size = max(20, int(round(w * 0.018))) * scale
    num_font_size = max(18, int(round(w * 0.016))) * scale
    label_font = load_font(font_size)
    num_font = load_font(num_font_size)

    pad_x = int(14 * scale * (w / 1200))
    pad_y = int(8 * scale * (w / 1200))
    radius_badge = max(14, int(round(w * 0.014))) * scale
    line_w = max(3, int(round(w * 0.003))) * scale
    outline_w = line_w + 4 * scale
    box_radius = 10 * scale
    margin = 16 * scale

    for item in items:
        tx = int(round(float(item["tx"]) * sw))
        ty = int(round(float(item["ty"]) * sh))
        lx = int(round(float(item["lx"]) * sw))
        ly = int(round(float(item["ly"]) * sh))
        text = f"{item['num']}. {item['label']}"
        color = hex_to_rgba(item.get("color", "#C85A17"), 255)

        bbox = draw.textbbox((0, 0), text, font=label_font)
        tw = bbox[2] - bbox[0]
        th = bbox[3] - bbox[1]
        bw = tw + pad_x * 2
        bh = th + pad_y * 2

        bx1 = clamp(lx - bw // 2, margin, sw - bw - margin)
        by1 = clamp(ly - bh // 2, margin, sh - bh - margin)
        bx2 = bx1 + bw
        by2 = by1 + bh
        cx = (bx1 + bx2) // 2
        cy = (by1 + by2) // 2

        # 白色外描边 + 彩色引导线
        draw.line([(tx, ty), (cx, cy)], fill=(255, 253, 249, 235), width=outline_w)
        draw.line([(tx, ty), (cx, cy)], fill=color, width=line_w)

        # 目标编号圆点（白色外环 + 实心彩圆 + 白色数字）
        draw.ellipse(
            [tx - radius_badge - 3 * scale, ty - radius_badge - 3 * scale,
             tx + radius_badge + 3 * scale, ty + radius_badge + 3 * scale],
            fill=(255, 253, 249, 255),
        )
        draw.ellipse(
            [tx - radius_badge, ty - radius_badge, tx + radius_badge, ty + radius_badge],
            fill=color,
        )
        num_str = str(item["num"])
        nb = draw.textbbox((0, 0), num_str, font=num_font)
        nw = nb[2] - nb[0]
        nh = nb[3] - nb[1]
        draw.text(
            (tx - nw / 2 - nb[0], ty - nh / 2 - nb[1]),
            num_str,
            font=num_font,
            fill=(255, 255, 255, 255),
        )

        # 标签气泡淡阴影 + 浅暖米色填充 + 彩色边框
        shadow_off = 4 * scale
        draw.rounded_rectangle(
            [bx1 + shadow_off, by1 + shadow_off, bx2 + shadow_off, by2 + shadow_off],
            radius=box_radius,
            fill=(45, 35, 26, 45),
        )
        draw.rounded_rectangle(
            [bx1, by1, bx2, by2],
            radius=box_radius,
            fill=(255, 253, 249, 248),
            outline=color,
            width=max(2, int(round(2.5 * scale))),
        )
        draw.text(
            (bx1 + pad_x - bbox[0], by1 + pad_y - bbox[1]),
            text,
            font=label_font,
            fill=(45, 35, 26, 255),
        )

    merged = Image.alpha_composite(canvas, overlay)
    final_img = merged.resize((w, h), Image.Resampling.LANCZOS).convert("RGB")
    final_img.save(out_path, format="JPEG", quality=92, optimize=True)
    print(f"Annotated {len(items)} callouts -> {out_path} ({out_path.stat().st_size // 1024} KB)")


def main():
    parser = argparse.ArgumentParser(description="Burn crisp Chinese callout annotations onto an illustration.")
    parser.add_argument("image_path", help="Source image path")
    parser.add_argument("annotations_json", help="Annotations JSON file with normalized coordinates")
    parser.add_argument("--output", default=None, help="Output image path (default: <stem>-labeled.jpg)")
    args = parser.parse_args()

    img_p = Path(args.image_path).resolve()
    json_p = Path(args.annotations_json).resolve()
    out_p = Path(args.output).resolve() if args.output else img_p.with_name(f"{img_p.stem}-labeled.jpg")
    annotate(img_p, json_p, out_p)


if __name__ == "__main__":
    main()
