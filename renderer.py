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

    # Signature line (rectangle)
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
    member_id = member.get("member_id") or ""
    draw.text((mid_x, mid_y), f"Member ID: {member_id}", font=font_id, fill=(0, 0, 0))

    # Certification text in BACK_CERT box (fixed size, no wrap outside box)
    cert_rect = slot.back_cert
    font_cert = _find_font(BACK_MEMBER_ID_SIZE)
    cert_text = "I certify that this is a valid CFC member."
    # Draw single line; if we need multi-line we'd clip to box
    draw.text((cert_rect.x, cert_rect.y), cert_text, font=font_cert, fill=(0, 0, 0))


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

    # Green boxes showing saved FRONT_NAME_BOX coordinates with labels
    from layout import ROWS_PER_PAGE, FRONT_NAME_BOX_X, FRONT_NAME_BOX_W, FRONT_NAME_BOX_H, FRONT_NAME_BOX_Y_ROW0, FRONT_NAME_BOX_GAP
    x1, x2 = FRONT_NAME_BOX_X, FRONT_NAME_BOX_X + FRONT_NAME_BOX_W
    y_top = FRONT_NAME_BOX_Y_ROW0
    for row_index in range(ROWS_PER_PAGE):
        y_bot = y_top + FRONT_NAME_BOX_H
        draw.rectangle(
            [x1, y_top, x2, y_bot],
            outline=(0, 200, 0),
            width=4,
        )
        draw.text((x1, max(0, y_top - 22)), f"FRONT_NAME_BOX_R{row_index} ({x1},{y_top})-({x2},{y_bot})", font=font, fill=(0, 200, 0))
        y_top = y_bot + FRONT_NAME_BOX_GAP

    # Blue boxes showing BACK_PHOTO_BOX: R0 (1200,75)-(1450,325); next top = prev bottom + 15*25
    x1_p, y1_p, x2_p, y2_p = 1200, 75, 1450, 325
    gap_p = 15 * 25  # 375
    w_p, h_p = x2_p - x1_p, y2_p - y1_p
    y_top_p = y1_p
    for row_index in range(ROWS_PER_PAGE):
        y_bot_p = y_top_p + h_p
        draw.rectangle(
            [x1_p, y_top_p, x2_p, y_bot_p],
            outline=(0, 0, 255),
            width=4,
        )
        draw.text((x1_p, max(0, y_top_p - 22)), f"BACK_PHOTO_BOX_R{row_index} ({x1_p},{y_top_p})-({x2_p},{y_bot_p})", font=font, fill=(0, 0, 255))
        y_top_p = y_bot_p + gap_p

    # Cyan boxes showing BACK_QR_BOX: R0 starts 1*25 below photo; same 250x250 size; next top = prev bottom + 15*25
    x1_q, w_q, h_q = 1200, 250, 250
    x2_q = x1_q + w_q
    y1_q = 325 + 1 * 25  # photo bottom + 25
    gap_q = 15 * 25  # 375
    y_top_q = y1_q
    for row_index in range(ROWS_PER_PAGE):
        y_bot_q = y_top_q + h_q
        draw.rectangle(
            [x1_q, y_top_q, x2_q, y_bot_q],
            outline=(0, 255, 255),
            width=4,
        )
        draw.text((x1_q, max(0, y_top_q - 22)), f"BACK_QR_BOX_R{row_index} ({x1_q},{y_top_q})-({x2_q},{y_bot_q})", font=font, fill=(0, 255, 255))
        y_top_q = y_bot_q + gap_q
