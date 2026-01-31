#!/usr/bin/env python3
"""
Overlay names, photos, and QR codes on template_with_grid.png.

Box positions are defined in grid_boxes.py using the template grid
(1 unit = 25 px; adjust there to align with grid lines).
"""

import csv
import os
import sys
from typing import List, Dict, Any, Optional, Tuple

from PIL import Image, ImageDraw, ImageFont

# Import helpers from utils
from utils import load_and_cover_crop, generate_qr_to_fit, split_name_line

# Box mapping from grid (grid_boxes.py: 1 unit = 25 px)
from grid_boxes import (
    ID_ROWS,
    ROW_HEIGHT_PX,
    name_rect_px,
    photo_rect_px,
    qr_rect_px,
    back_text_pos_px,
    signature_line_width_px,
    get_all_boxes_for_row,
)


# ════════════════════════════════════════════════════════════════
# WRAPPERS (grid_boxes provides pixel rects/positions)
# ════════════════════════════════════════════════════════════════

def get_photo_rect(row: int) -> Tuple[int, int, int, int]:
    """(x, y, width, height) for photo box in given row."""
    x, y, w, h = photo_rect_px(row)
    return (x, y, w, h)


def get_qr_rect(row: int) -> Tuple[int, int, int, int]:
    """(x, y, width, height) for QR box in given row."""
    x, y, w, h = qr_rect_px(row)
    return (x, y, w, h)


def get_name_rect(row: int) -> Tuple[int, int, int, int]:
    """(x, y, width, height) for name box in given row."""
    x, y, w, h = name_rect_px(row)
    return (x, y, w, h)


def get_back_text_pos(row: int, text_key: str) -> Tuple[int, int]:
    """(x, y) for back text. text_key: 'name'|'sig'|'id'."""
    return back_text_pos_px(row, text_key)


# ════════════════════════════════════════════════════════════════
# LOAD MEMBERS
# ════════════════════════════════════════════════════════════════

def load_members(csv_path: str, assets_dir: Optional[str] = None) -> List[Dict[str, Any]]:
    """Load members from CSV."""
    with open(csv_path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        rows = []
        for row in reader:
            r = {k.strip(): (v.strip() if isinstance(v, str) else v) for k, v in row.items() if k}
            # Resolve photo_path relative to assets dir
            photo = r.get("photo_path") or ""
            if photo and assets_dir and not os.path.isabs(photo):
                r["photo_path"] = os.path.normpath(os.path.join(assets_dir, photo))
            rows.append(r)
    return rows


# ════════════════════════════════════════════════════════════════
# DRAW FUNCTIONS
# ════════════════════════════════════════════════════════════════

def get_font(size: int, bold: bool = False) -> ImageFont.ImageFont:
    """Get a font at the given size."""
    # Try to load a nice font, fall back to default
    font_paths = [
        "/System/Library/Fonts/Helvetica.ttc",
        "/System/Library/Fonts/SFNSText.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    ]
    if bold:
        font_paths = [
            "/System/Library/Fonts/HelveticaNeue.ttc",
            "/System/Library/Fonts/SFNSText-Bold.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        ] + font_paths
    
    for path in font_paths:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                continue
    return ImageFont.load_default()


def fit_text_in_box(
    text: str,
    max_width: int,
    max_height: int,
    initial_size: int = 72,
    min_size: int = 20,
    bold: bool = False,
) -> Tuple[str, ImageFont.ImageFont, int]:
    """
    Find the largest font size that fits text in the box.
    Returns (text, font, font_size).
    """
    text = text.upper()
    
    for size in range(initial_size, min_size - 1, -2):
        font = get_font(size, bold)
        # Get text bounding box
        bbox = font.getbbox(text)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        
        if text_width <= max_width and text_height <= max_height:
            return text, font, size
    
    return text, get_font(min_size, bold), min_size


def draw_member_on_template(
    img: Image.Image,
    draw: ImageDraw.ImageDraw,
    member: Dict[str, Any],
    row: int,
) -> None:
    """Draw one member's data onto the template image."""
    
    first = member.get("first_name") or ""
    last = member.get("last_name") or ""
    middle = member.get("middle_name") or ""
    suffix = member.get("suffix") or ""
    
    line1, line2 = split_name_line(first, last, middle, suffix)
    
    # ─────────────────────────────────────────────────────────────
    # FRONT: Draw name - FIRST name large, LAST name smaller below
    # ─────────────────────────────────────────────────────────────
    name_x, name_y, name_w, name_h = get_name_rect(row)
    
    # Use first name only (not middle name) for the large display
    first_only = first.split()[0] if first else ""  # Take just first word
    
    # Draw first name (large, centered)
    if first_only:
        text1, font1, size1 = fit_text_in_box(first_only, name_w - 40, 180, initial_size=130, min_size=50, bold=True)
        bbox1 = font1.getbbox(text1)
        tw1 = bbox1[2] - bbox1[0]
        th1 = bbox1[3] - bbox1[1]
        x1 = name_x + (name_w - tw1) // 2  # Center horizontally
        y1 = name_y + 30  # Some padding from top
        draw.text((x1, y1), text1, font=font1, fill=(0, 0, 100))  # Dark blue
    
    # Draw last name (smaller, centered below first name)
    if last:
        text2, font2, size2 = fit_text_in_box(last.upper(), name_w - 40, 70, initial_size=60, min_size=28, bold=True)
        bbox2 = font2.getbbox(text2)
        tw2 = bbox2[2] - bbox2[0]
        x2 = name_x + (name_w - tw2) // 2  # Center horizontally
        y2 = name_y + th1 + 60  # Position below first name with gap
        draw.text((x2, y2), text2, font=font2, fill=(0, 0, 100))  # Dark blue
    
    # ─────────────────────────────────────────────────────────────
    # BACK: Draw photo
    # ─────────────────────────────────────────────────────────────
    photo_x, photo_y, photo_w, photo_h = get_photo_rect(row)
    photo_path = member.get("photo_path") or ""
    
    photo_img = load_and_cover_crop(photo_path, photo_w, photo_h)
    img.paste(photo_img, (photo_x, photo_y))
    
    # ─────────────────────────────────────────────────────────────
    # BACK: Draw QR code
    # ─────────────────────────────────────────────────────────────
    qr_x, qr_y, qr_w, qr_h = get_qr_rect(row)
    qr_data = member.get("qr_data") or member.get("member_id") or ""
    
    if qr_data:
        qr_img = generate_qr_to_fit(qr_data, qr_w, qr_h)
        img.paste(qr_img, (qr_x, qr_y))
    
    # ─────────────────────────────────────────────────────────────
    # BACK: Draw personalized text - name, signature line, member ID
    # Template already has "Member's Signature" label and certification text
    # ─────────────────────────────────────────────────────────────
    full_name = f"{first} {last}".strip().upper()
    member_id = member.get("member_id") or ""
    
    name_font = get_font(28, bold=True)
    id_font = get_font(22)
    
    # Full name at top
    name_pos = get_back_text_pos(row, "name")
    draw.text(name_pos, full_name, font=name_font, fill=(0, 0, 0))

    # Signature line only (template has the "Member's Signature" label)
    sig_pos = get_back_text_pos(row, "sig")
    line_w = signature_line_width_px()
    draw.line([(sig_pos[0], sig_pos[1]), (sig_pos[0] + line_w, sig_pos[1])], fill=(0, 0, 0), width=2)

    # Member ID
    id_pos = get_back_text_pos(row, "id")
    draw.text(id_pos, f"Member ID: {member_id}", font=id_font, fill=(0, 0, 0))


# ════════════════════════════════════════════════════════════════
# MAIN
# ════════════════════════════════════════════════════════════════

def draw_box_overlay(template_path: str, output_path: str) -> None:
    """Draw box outlines on template from grid_boxes (for alignment check)."""
    template = Image.open(template_path).convert("RGB")
    draw = ImageDraw.Draw(template)
    for row in range(ID_ROWS):
        for box in get_all_boxes_for_row(row):
            x1, y1 = box["x1"], box["y1"]
            x2, y2 = box["x2"], box["y2"]
            c = tuple(int(255 * x) for x in box["color"])
            draw.rectangle([x1, y1, x2, y2], outline=c, width=3)
            draw.text((x1, y1 - 14), box["name"], fill=c, font=ImageFont.load_default())
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    template.save(output_path)
    print(f"Saved box overlay: {output_path}")


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Overlay names, photos, QR on template.")
    parser.add_argument("--draw-boxes", action="store_true", help="Draw box outlines from grid_boxes only (no data)")
    args = parser.parse_args()

    # Paths - use grid template for position adjustment
    template_path = "template_with_grid.png"
    csv_path = "assets/csv/members.csv"
    assets_dir = "assets"
    output_path = "output/ids_overlay.png"

    if not os.path.exists(template_path):
        print(f"Error: Template not found: {template_path}")
        sys.exit(1)

    if args.draw_boxes:
        draw_box_overlay(template_path, "output/boxes_overlay.png")
        return

    # Load template
    print(f"Loading template: {template_path}")
    template = Image.open(template_path).convert("RGB")
    print(f"Template size: {template.size}")

    draw = ImageDraw.Draw(template)

    print(f"Loading members from: {csv_path}")
    members = load_members(csv_path, assets_dir)
    print(f"Loaded {len(members)} members")

    for i, member in enumerate(members[:ID_ROWS]):
        print(f"Drawing member {i+1}: {member.get('first_name')} {member.get('last_name')}")
        draw_member_on_template(template, draw, member, i)

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    template.save(output_path)
    print(f"Saved: {output_path}")


if __name__ == "__main__":
    main()
