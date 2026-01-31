"""
Draw text and images onto the card canvas using layout constants only.
All coordinates and dimensions come from layout; no layout numeric literals here.
"""

import os
from typing import Dict, Any, Optional, Tuple

from PIL import Image, ImageDraw, ImageFont

from layout import (
    SlotLayout,
    Rect,
    get_slot_layout,
    CANVAS_WIDTH,
    CANVAS_HEIGHT,
    GRID_SPACING,
    FRONT_NAME_INITIAL_SIZE,
    FRONT_NAME_MIN_SIZE,
    BACK_FONT_SIZE,
    BACK_SIGNATURE_LABEL_SIZE,
    BACK_MEMBER_ID_SIZE,
)
from utils import (
    load_and_cover_crop,
    generate_qr_to_fit,
    split_name_line,
)


def draw_grid(image: Image.Image) -> None:
    """
    Draw the reference grid: lines every GRID_SPACING (25) px from 0 to canvas edges.
    Matches template_with_grid.png: 0, 25, 50, ... 2625 (vertical) and 0, 25, ... 3375 (horizontal).
    """
    draw = ImageDraw.Draw(image)
    color = (200, 200, 200)
    # Vertical lines at x = 0, 25, 50, ..., 2625
    for x in range(0, CANVAS_WIDTH + 1, GRID_SPACING):
        draw.line([(x, 0), (x, CANVAS_HEIGHT)], fill=color, width=1)
    # Horizontal lines at y = 0, 25, 50, ..., 3375
    for y in range(0, CANVAS_HEIGHT + 1, GRID_SPACING):
        draw.line([(0, y), (CANVAS_WIDTH, y)], fill=color, width=1)


def _find_font(size: int) -> ImageFont.FreeTypeFont:
    """Load a scalable font at given size (points). Prefer system Helvetica/Arial."""
    candidates = [
        "/System/Library/Fonts/Helvetica.ttc",
        "/System/Library/Fonts/Arial.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    ]
    for path in candidates:
        if os.path.isfile(path):
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                continue
    return ImageFont.load_default()


def _fit_text_to_box(
    draw: ImageDraw.ImageDraw,
    text: str,
    box: Rect,
    initial_size: int,
    min_size: int,
) -> Tuple[str, int, ImageFont.FreeTypeFont]:
    """
    Return (text_upper, font_size, font) so that text (uppercase) fits inside box.
    Font size is reduced until text fits; never exceed box boundaries.
    """
    upper = (text or " ").strip().upper()
    size = initial_size
    while size >= min_size:
        font = _find_font(size)
        bbox = draw.textbbox((0, 0), upper, font=font)
        tw = bbox[2] - bbox[0]
        th = bbox[3] - bbox[1]
        if tw <= box.w and th <= box.h:
            return upper, size, font
        size -= 2
    return upper, min_size, _find_font(min_size)


def _draw_centered_text(
    draw: ImageDraw.ImageDraw,
    text: str,
    box: Rect,
    font: ImageFont.FreeTypeFont,
    fill: Tuple[int, int, int] = (0, 0, 0),
) -> None:
    """Draw text horizontally and vertically centered within box."""
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    x = box.x + (box.w - tw) // 2
    y = box.y + (box.h - th) // 2
    draw.text((x, y), text, font=font, fill=fill)


def draw_slot(
    image: Image.Image,
    member: Dict[str, Any],
    row_index: int,
) -> None:
    """
    Draw one member's data into one row. Uses only layout constants (get_slot_layout).
    No layout numeric literals. Front: stacked first/last name, centered, auto-scaled.
    Back: photo (cover crop), QR (nearest-neighbor fit), fixed-size text.
    """
    slot = get_slot_layout(row_index)
    draw = ImageDraw.Draw(image)

    first = member.get("first_name") or ""
    last = member.get("last_name") or ""
    middle = member.get("middle_name") or ""
    suffix = member.get("suffix") or ""
    line1, line2 = split_name_line(first, last, middle, suffix)

    # FRONT – NAME BOX: first and last stacked, centered, auto-scale to fit
    name_box = slot.front_name
    half_h = name_box.h // 2
    # Upper half: first name
    upper_box = Rect(name_box.x, name_box.y, name_box.w, half_h)
    text1, size1, font1 = _fit_text_to_box(
        draw, line1 or " ", upper_box, FRONT_NAME_INITIAL_SIZE, FRONT_NAME_MIN_SIZE
    )
    _draw_centered_text(draw, text1, upper_box, font1)
    # Lower half: last name
    lower_box = Rect(name_box.x, name_box.y + half_h, name_box.w, half_h)
    text2, size2, font2 = _fit_text_to_box(
        draw, line2 or " ", lower_box, max(FRONT_NAME_MIN_SIZE, size1 - 8), FRONT_NAME_MIN_SIZE
    )
    _draw_centered_text(draw, text2, lower_box, font2)

    # BACK – PHOTO BOX: center-crop to exact box size; placeholder if missing
    photo_path = member.get("photo_path") or ""
    photo_img = load_and_cover_crop(photo_path, slot.back_photo.w, slot.back_photo.h)
    image.paste(photo_img, (slot.back_photo.x, slot.back_photo.y))

    # BACK – QR BOX: generate at high resolution, resize nearest-neighbor to fit
    qr_data = member.get("qr_data") or member.get("member_id") or ""
    if qr_data:
        qr_img = generate_qr_to_fit(qr_data, slot.back_qr.w, slot.back_qr.h)
        image.paste(qr_img, (slot.back_qr.x, slot.back_qr.y))

    # BACK – fixed-size text: name, signature line, label, member ID
    nx, ny = slot.back_name_pos
    font_back = _find_font(BACK_FONT_SIZE)
    small_name = f"{first} {last}".strip().upper() or "MEMBER"
    draw.text((nx, ny), small_name, font=font_back, fill=(0, 0, 0))

    # NAME_SIGNATURE_BOX: Draw member's name for signature
    name_sig_rect = slot.name_signature
    font_sig = _find_font(18)
    full_name = f"{first} {middle} {last} {suffix}".replace("  ", " ").strip()
    draw.text((name_sig_rect.x + 5, name_sig_rect.y + 15), full_name, font=font_sig, fill=(0, 0, 0))
    # Draw label below
    draw.text((name_sig_rect.x + 5, name_sig_rect.y + name_sig_rect.h + 2), "Member's Signature", font=_find_font(14), fill=(100, 100, 100))

    # ID_SIGNATURE_BOX: Draw member ID
    id_sig_rect = slot.id_signature
    member_id = member.get("member_id") or ""
    draw.text((id_sig_rect.x + 5, id_sig_rect.y + 15), f"ID: {member_id}", font=font_sig, fill=(0, 0, 0))
    # Draw label below
    draw.text((id_sig_rect.x + 5, id_sig_rect.y + id_sig_rect.h + 2), "Member ID", font=_find_font(14), fill=(100, 100, 100))

    # Signature line (rectangle) - keeping original signature line
    sr = slot.back_signature
    draw.rectangle(
        [sr.x, sr.y, sr.x + sr.w, sr.y + sr.h],
        outline=(80, 80, 80),
        fill=None,
    )
    font_label = _find_font(BACK_SIGNATURE_LABEL_SIZE)
    draw.text((sr.x, sr.y + sr.h + 2), "Member's Signature", font=font_label, fill=(0, 0, 100))

    mid_x, mid_y = slot.back_member_id_pos
    font_id = _find_font(BACK_MEMBER_ID_SIZE)
    draw.text((mid_x, mid_y), f"Member ID: {member_id}", font=font_id, fill=(0, 0, 0))

    # Certification text in BACK_CERT box (fixed size, no wrap outside box)
    cert_rect = slot.back_cert
    font_cert = _find_font(BACK_MEMBER_ID_SIZE)
    
    # Draw additional member details from CSV
    role = member.get("role") or ""
    head_role = member.get("head_role") or ""
    head_name = member.get("head_name") or ""
    head_member_id = member.get("head_member_id") or ""
    area = member.get("area") or ""
    service = member.get("service") or ""
    
    y_offset = cert_rect.y
    line_height = 22
    font_details = _find_font(16)
    
    if role:
        draw.text((cert_rect.x, y_offset), f"Role: {role}", font=font_details, fill=(0, 0, 0))
        y_offset += line_height
    if head_role:
        draw.text((cert_rect.x, y_offset), f"Head Role: {head_role}", font=font_details, fill=(0, 0, 0))
        y_offset += line_height
    if head_name:
        draw.text((cert_rect.x, y_offset), f"Head: {head_name}", font=font_details, fill=(0, 0, 0))
        y_offset += line_height
    if area:
        draw.text((cert_rect.x, y_offset), f"Area: {area}", font=font_details, fill=(0, 0, 0))
        y_offset += line_height
    if service:
        draw.text((cert_rect.x, y_offset), f"Service: {service}", font=font_details, fill=(0, 0, 0))
        y_offset += line_height


def draw_debug_overlay(image: Image.Image) -> None:
    """
    Draw all layout boxes and labels on the image. Used when --debug is set.
    Exports debug_layout.png. No layout literals; uses get_all_debug_boxes().
    """
    from layout import get_all_debug_boxes

    draw = ImageDraw.Draw(image)
    try:
        font = _find_font(20)
    except Exception:
        font = ImageFont.load_default()

    # All boxes now use get_all_debug_boxes() from layout (includes new name_signature and id_signature)
    for name, rect in get_all_debug_boxes():
        # Use min height 12 in debug so thin boxes (e.g. signature line) are visible
        h = max(rect.h, 12)
        draw.rectangle(
            [rect.x, rect.y, rect.x + rect.w, rect.y + h],
            outline=(255, 0, 0),
            width=3,
        )
        draw.text((rect.x, max(0, rect.y - 22)), name, font=font, fill=(255, 0, 0))
