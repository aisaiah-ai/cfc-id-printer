"""
Draw text and images onto the card canvas using layout constants only.
All coordinates and dimensions come from layout; no layout numeric literals here.
Typography: Montserrat-Bold / DejaVuSans-Bold; name sizing per spec.
"""

import os
import math
from typing import Dict, Any, Optional, Tuple

from PIL import Image, ImageDraw, ImageFont

from layout import (
    SlotLayout,
    Rect,
    get_slot_layout,
    firstname_box_rect,
    lastname_box_rect,
    CANVAS_WIDTH,
    CANVAS_HEIGHT,
    GRID_SPACING,
)
from utils import (
    load_and_cover_crop,
    generate_qr_to_fit,
    split_name_line,
)

# Typography: font stack — Primary: Montserrat-Bold; Fallback: DejaVuSans-Bold (explicit paths only)
# Assets folder first so generation uses assets when available
FONT_STACK = [
    "assets/fonts/Montserrat-Bold.ttf",
    "Montserrat-Bold.ttf",
    "fonts/Montserrat-Bold.ttf",
    "/usr/share/fonts/truetype/montserrat/Montserrat-Bold.ttf",
    "/usr/share/fonts/TTF/Montserrat-Bold.ttf",
    "/System/Library/Fonts/Supplemental/Montserrat-Bold.ttf",
    "assets/fonts/DejaVuSans-Bold.ttf",
    "DejaVuSans-Bold.ttf",
    "fonts/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
]

# Name box typography (pixels)
# First name taller 2×25, +20% bigger; +20% height (fonts taller)
FIRST_NAME_START_SIZE = int((120 + (2 * 25)) * 1.2 * 1.2)  # 170 → 204 → 245 px (+20% height)
LAST_NAME_RATIO = 0.55
LAST_NAME_TALLER_ADD_PX = 2 * 25        # add 50 px to last name size
FONT_HEIGHT_MULTIPLIER = 1.2           # increase height only by 20% (fonts taller)
NAME_BOX_WIDTH_FRACTION = 0.90
NAME_LINE_GAP_PX = 10
FIRST_NAME_MIN_SIZE = 24
# First name top = 25 px from top of front name box
FRONT_NAME_BOX_TOP_OFFSET_PX = 25
LAST_NAME_Y_OFFSET_DOWN_PX = 2 * 25   # last name lower (move down) for vertical centering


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


def _resolve_font_path() -> Optional[str]:
    """
    Resolve font file path from stack. Primary: Montserrat-Bold.ttf.
    Fallback: DejaVuSans-Bold.ttf. No Arial, Helvetica, or default PIL.
    """
    cwd = os.getcwd()
    script_dir = os.path.dirname(os.path.abspath(__file__))
    search_roots = [cwd, script_dir]
    for root in search_roots:
        for name in FONT_STACK:
            path = name if os.path.isabs(name) else os.path.join(root, name)
            if os.path.isfile(path):
                return path
    for path in FONT_STACK:
        if os.path.isabs(path) and os.path.isfile(path):
            return path
    return None


def _load_name_font(size: int) -> ImageFont.FreeTypeFont:
    """Load the name font at given size (px). Uses Montserrat-Bold then DejaVuSans-Bold."""
    path = _resolve_font_path()
    if path:
        return ImageFont.truetype(path, size)
    raise FileNotFoundError(
        "No font found. Add Montserrat-Bold.ttf or DejaVuSans-Bold.ttf to project or system."
    )


def _text_bbox(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont) -> Tuple[int, int, int, int]:
    """Return (x0, y0, x1, y1) for text with font; (0,0) anchor."""
    return draw.textbbox((0, 0), text, font=font)


def _fit_text_to_box(
    draw: ImageDraw.ImageDraw,
    text: str,
    box: Rect,
    initial_size: int,
    min_size: int,
    margin_fraction: float = 0.98,
) -> Tuple[int, ImageFont.FreeTypeFont]:
    """Scale font down until text fits in box (width and height). Return (size, font)."""
    max_w = int(box.w * margin_fraction)
    max_h = int(box.h * margin_fraction)
    size = initial_size
    while size >= min_size:
        font = _load_name_font(size)
        bbox = _text_bbox(draw, text, font)
        tw = bbox[2] - bbox[0]
        th = bbox[3] - bbox[1]
        if tw <= max_w and th <= max_h:
            return size, font
        size -= 2
    size = max(size, min_size)
    return size, _load_name_font(size)


def _draw_text_centered_in_box(
    draw: ImageDraw.ImageDraw,
    text: str,
    box: Rect,
    font: ImageFont.FreeTypeFont,
    fill: Tuple[int, int, int] = (0, 0, 0),
) -> None:
    """
    Draw text centered horizontally and vertically in box.
    Uses anchor='la' (left-ascender); position (x,y) so the text bbox is centered in box.
    """
    bbox = _text_bbox(draw, text, font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    # Center the text bbox in the box: when drawn at (x,y) with anchor la, bbox is at (x+bbox[0], y+bbox[1])...
    # We want bbox center = box center => x = box.x + (box.w - tw)/2 - bbox[0], y = box.y + (box.h - th)/2 - bbox[1]
    x = box.x + (box.w - tw) // 2 - bbox[0]
    y = box.y + (box.h - th) // 2 - bbox[1]
    draw.text((x, y), text, font=font, fill=fill, anchor="la")


def render_front_name(
    draw: ImageDraw.ImageDraw,
    member: Dict[str, Any],
    firstname_box: Rect,
    lastname_box: Rect,
    debug: bool = False,
) -> None:
    """
    Draw FIRST NAME in FIRSTNAME_BOX and LAST NAME in LASTNAME_BOX.
    - ALL CAPS, centered in each box.
    - Font scaled to fit each box (width and height).
    - Uses Montserrat-Bold / DejaVuSans-Bold.
    """
    first = member.get("first_name") or ""
    last = member.get("last_name") or ""
    middle = member.get("middle_name") or ""
    suffix = member.get("suffix") or ""
    line1, line2 = split_name_line(first, last, middle, suffix)
    # First name box: use preferred name if set (try common column names including "Preffered Name"), else line1
    preferred = (
        member.get("preferred_name")
        or member.get("Preferred Name")
        or member.get("Preffered Name")
        or member.get("preferred name")
        or ""
    )
    first_text = (preferred.strip() or line1 or " ").strip().upper()
    last_text = (line2 or " ").strip().upper()

    # First name: cap max size to the size that fits "KRISTINA" (same as Michael/Kristina) so short names like HOPE don't get bigger
    FIRSTNAME_REFERENCE = "KRISTINA"
    ref_size, _ = _fit_text_to_box(
        draw, FIRSTNAME_REFERENCE, firstname_box, FIRST_NAME_START_SIZE, FIRST_NAME_MIN_SIZE
    )
    first_size, font_first = _fit_text_to_box(
        draw, first_text, firstname_box, ref_size, FIRST_NAME_MIN_SIZE
    )
    _draw_text_centered_in_box(draw, first_text, firstname_box, font_first)

    # Last name: fit to lastname_box (box is 75px tall, so start with smaller size)
    last_size, font_last = _fit_text_to_box(
        draw, last_text, lastname_box, 72, 12
    )
    _draw_text_centered_in_box(draw, last_text, lastname_box, font_last)

    if debug:
        for box, label in [(firstname_box, "FIRSTNAME_BOX"), (lastname_box, "LASTNAME_BOX")]:
            draw.rectangle(
                [box.x, box.y, box.x + box.w, box.y + box.h],
                outline=(200, 100, 100),
                width=2,
            )
        label_font = _load_name_font(14)
        draw.text((firstname_box.x, max(0, firstname_box.y - 18)), f"FIRST: {first_size}px", font=label_font, fill=(180, 80, 80))
        draw.text((lastname_box.x, max(0, lastname_box.y - 18)), f"LAST: {last_size}px", font=label_font, fill=(180, 80, 80))


def draw_slot(
    image: Image.Image,
    member: Dict[str, Any],
    row_index: int,
    debug: bool = False,
    draw_boxes: bool = True,
) -> None:
    """
    Draw one member's data into one row. Uses only layout constants (get_slot_layout).
    Front: render_front_name (first/last, Montserrat/DejaVu, sized per spec).
    Back: photo (cover crop), QR (nearest-neighbor fit).
    When draw_boxes=True, draw layout box outlines; when False, omit them.
    """
    slot = get_slot_layout(row_index)
    draw = ImageDraw.Draw(image)

    # FRONT – FIRSTNAME_BOX and LASTNAME_BOX: fit text to each box, centered
    firstname_box = firstname_box_rect(row_index)
    lastname_box = lastname_box_rect(row_index)
    render_front_name(draw, member, firstname_box, lastname_box, debug=debug)

    # BACK – PHOTO BOX: center-crop to exact box size; placeholder if missing
    photo_path = member.get("photo_path") or ""
    photo_img = load_and_cover_crop(photo_path, slot.back_photo.w, slot.back_photo.h)
    image.paste(photo_img, (slot.back_photo.x, slot.back_photo.y))

    # BACK – QR BOX: generate at high resolution, resize nearest-neighbor to fit
    qr_data = member.get("qr_data") or member.get("member_id") or ""
    if qr_data:
        qr_img = generate_qr_to_fit(qr_data, slot.back_qr.w, slot.back_qr.h)
        image.paste(qr_img, (slot.back_qr.x, slot.back_qr.y))

    # BACK – NAME_SIGNATURE_BOX: first_name middle_name last_name (fit to box, centered)
    full_name = " ".join(
        (member.get("first_name") or "", member.get("middle_name") or "",
         member.get("last_name") or "")
    ).replace("  ", " ").strip() or " "
    _, font_sig_name = _fit_text_to_box(
        draw, full_name, slot.name_signature, int(22 * 1.2 * 1.5), 10, margin_fraction=0.95
    )
    _draw_text_centered_in_box(draw, full_name, slot.name_signature, font_sig_name)

    # BACK – ID_SIGNATURE_BOX: "Member ID: " + member_id (fit to box, centered)
    member_id = (member.get("member_id") or "").strip()
    id_sig_text = "Member ID: " + member_id if member_id else " "
    _, font_sig_id = _fit_text_to_box(
        draw, id_sig_text, slot.id_signature, int(22 * 1.2 * 1.5), 10, margin_fraction=0.95
    )
    _draw_text_centered_in_box(draw, id_sig_text, slot.id_signature, font_sig_id)

    # Include layout box outlines in output when draw_boxes=True
    if draw_boxes:
        _draw_slot_layout_boxes(
            draw, firstname_box, lastname_box, slot.back_photo, slot.back_qr,
            slot.name_signature, slot.id_signature,
        )


def _draw_slot_layout_boxes(
    draw: ImageDraw.ImageDraw,
    firstname_box: Rect,
    lastname_box: Rect,
    back_photo: Rect,
    back_qr: Rect,
    name_signature: Optional[Rect] = None,
    id_signature: Optional[Rect] = None,
) -> None:
    """Draw outline of layout boxes on the output."""
    outline_color = (80, 80, 80)
    width = 2
    rects = [firstname_box, lastname_box, back_photo, back_qr]
    if name_signature is not None:
        rects.append(name_signature)
    if id_signature is not None:
        rects.append(id_signature)
    for rect in rects:
        draw.rectangle(
            [rect.x, rect.y, rect.x + rect.w, rect.y + rect.h],
            outline=outline_color,
            width=width,
        )


def draw_debug_overlay(image: Image.Image) -> None:
    """
    Draw all layout boxes and labels on the image. Used when --debug is set.
    Exports debug_layout.png. No layout literals; uses get_all_debug_boxes().
    """
    from layout import get_all_debug_boxes

    draw = ImageDraw.Draw(image)
    try:
        font = _load_name_font(20)
    except Exception:
        font = ImageFont.load_default()

    # All boxes from layout (name box outline is here; per-slot baselines/sizes in render_front_name)
    for name, rect in get_all_debug_boxes():
        # Use min height 12 in debug so thin boxes (e.g. signature line) are visible
        h = max(rect.h, 12)
        draw.rectangle(
            [rect.x, rect.y, rect.x + rect.w, rect.y + h],
            outline=(255, 0, 0),
            width=3,
        )
        draw.text((rect.x, max(0, rect.y - 22)), name, font=font, fill=(255, 0, 0))
