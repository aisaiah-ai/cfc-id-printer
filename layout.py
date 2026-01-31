"""
Layout definitions for CFC ID card slots.
ALL coordinates in PIXELS. No unit conversion.
Hardcoded ROW 0 box positions (x, y, w, h); other rows = add row_index * ROW_HEIGHT to y.
Tune the ROW0_* values below to align with template_with_grid.png.
"""

from dataclasses import dataclass
from typing import List


# ═══════════════════════════════════════════════════════════════
# CANVAS
# ═══════════════════════════════════════════════════════════════
CANVAS_WIDTH = 2625
CANVAS_HEIGHT = 3375
GRID_SPACING = 25

# ═══════════════════════════════════════════════════════════════
# ROW STRUCTURE
# ═══════════════════════════════════════════════════════════════
ROWS_PER_PAGE = 5
ROW_HEIGHT = 675


def row_top(row_index: int) -> int:
    return row_index * ROW_HEIGHT


# ═══════════════════════════════════════════════════════════════
# HARDCODED BOX COORDINATES — ROW 0 ONLY (absolute pixels)
# (x, y, w, h). For row i use (x, y + i*ROW_HEIGHT, w, h).
# Iterate these numbers until debug boxes align with template_with_grid.png.
# ═══════════════════════════════════════════════════════════════

# FRONT – HEADER (LOGO) — row 0: x, y, width, height (aligned to blue template)
# Red was higher and wider than blue → move down, narrow
ROW0_FRONT_HEADER = (50, 110, 1050, 175)

# FRONT – NAME BOX (saved coordinates)
# R0: (150, 275)-(1125, 625); R1+ top = prev bottom + 11*25
FRONT_NAME_BOX_X = 150
FRONT_NAME_BOX_W = 975
FRONT_NAME_BOX_H = 350
FRONT_NAME_BOX_Y_ROW0 = 275
FRONT_NAME_BOX_GAP = 11 * 25  # 275 px between rows
# For row i: y = 275 + i * (350 + 275) = 275 + i * 625
ROW0_FRONT_NAME = (FRONT_NAME_BOX_X, FRONT_NAME_BOX_Y_ROW0, FRONT_NAME_BOX_W, FRONT_NAME_BOX_H)

# FRONT – FIRSTNAME_BOX (175, 300)-(1100, 500); row i: y = 300 + i * 625
FIRSTNAME_BOX_X = 175
FIRSTNAME_BOX_Y_ROW0 = 300
FIRSTNAME_BOX_W = 1100 - 175   # 925
FIRSTNAME_BOX_H = 500 - 300    # 200
FIRSTNAME_BOX_ROW_GAP = 625    # same slot spacing as front name

# FRONT – LASTNAME_BOX (200, 525)-(1075, 600); row i: y = 525 + i * 625
LASTNAME_BOX_X = 200
LASTNAME_BOX_Y_ROW0 = 525
LASTNAME_BOX_W = 1075 - 200    # 875
LASTNAME_BOX_H = 600 - 525     # 75
LASTNAME_BOX_ROW_GAP = 625

# BACK – PHOTO BOX (saved coordinates)
# R0: (1200, 75)-(1450, 325); R1+ top = prev bottom + 15*25
BACK_PHOTO_BOX_X = 1200
BACK_PHOTO_BOX_W = 250
BACK_PHOTO_BOX_H = 250
BACK_PHOTO_BOX_Y_ROW0 = 75
BACK_PHOTO_BOX_GAP = 15 * 25  # 375 px between rows
# For row i: y = 75 + i * (250 + 375) = 75 + i * 625
ROW0_BACK_PHOTO = (BACK_PHOTO_BOX_X, BACK_PHOTO_BOX_Y_ROW0, BACK_PHOTO_BOX_W, BACK_PHOTO_BOX_H)

# BACK – QR BOX (saved coordinates)
# R0: starts 1*25 below photo bottom; same 250x250 size; R1+ top = prev bottom + 15*25
BACK_QR_BOX_X = 1200
BACK_QR_BOX_W = 250
BACK_QR_BOX_H = 250
BACK_QR_BOX_Y_ROW0 = 325 + 1 * 25  # photo bottom + 25 = 350
BACK_QR_BOX_GAP = 15 * 25  # 375 px between rows
# For row i: y = 350 + i * (250 + 375) = 350 + i * 625
ROW0_BACK_QR = (BACK_QR_BOX_X, BACK_QR_BOX_Y_ROW0, BACK_QR_BOX_W, BACK_QR_BOX_H)

# BACK – NAME_SIGNATURE_BOX (saved coordinates)
# R0: (1550, 75)-(2075, 125); R1+ top = prev bottom + 23*25
NAME_SIGNATURE_BOX_X = 1550
NAME_SIGNATURE_BOX_W = 525
NAME_SIGNATURE_BOX_H = 50
NAME_SIGNATURE_BOX_Y_ROW0 = 75
NAME_SIGNATURE_BOX_GAP = 23 * 25  # 575 px between rows
# For row i: y = 75 + i * (50 + 575) = 75 + i * 625
ROW0_NAME_SIGNATURE = (NAME_SIGNATURE_BOX_X, NAME_SIGNATURE_BOX_Y_ROW0, NAME_SIGNATURE_BOX_W, NAME_SIGNATURE_BOX_H)

# BACK – ID_SIGNATURE_BOX (saved coordinates)
# R0: (1550, 275)-(2075, 325); R1+ top = prev bottom + 23*25
ID_SIGNATURE_BOX_X = 1550
ID_SIGNATURE_BOX_W = 525
ID_SIGNATURE_BOX_H = 50
ID_SIGNATURE_BOX_Y_ROW0 = 275
ID_SIGNATURE_BOX_GAP = 23 * 25  # 575 px between rows
# For row i: y = 275 + i * (50 + 575) = 275 + i * 625
ROW0_ID_SIGNATURE = (ID_SIGNATURE_BOX_X, ID_SIGNATURE_BOX_Y_ROW0, ID_SIGNATURE_BOX_W, ID_SIGNATURE_BOX_H)

# BACK – SIGNATURE LINE — red was way above blue → move down
ROW0_BACK_SIGNATURE = (1750, 340, 750, 2)

# BACK – CERTIFICATION TEXT — red was up and left vs blue → move down and right
ROW0_BACK_CERT = (1750, 420, 750, 250)

# Back text positions (x, y) for row 0
ROW0_BACK_NAME_POS = (1750, 200)
ROW0_BACK_MEMBER_ID_POS = (1750, 350)


# ═══════════════════════════════════════════════════════════════
# DERIVED OFFSETS (for code that used offsets; kept in sync with ROW0_*)
# ═══════════════════════════════════════════════════════════════
FRONT_HEADER_X, _, FRONT_HEADER_W, FRONT_HEADER_H = ROW0_FRONT_HEADER
FRONT_NAME_X, _, FRONT_NAME_W, FRONT_NAME_H = ROW0_FRONT_NAME
BACK_PHOTO_X, _, BACK_PHOTO_W, BACK_PHOTO_H = ROW0_BACK_PHOTO
BACK_QR_X, _, BACK_QR_W, BACK_QR_H = ROW0_BACK_QR
BACK_SIGNATURE_X, _, BACK_SIGNATURE_W, BACK_SIGNATURE_LINE_H = ROW0_BACK_SIGNATURE
BACK_CERT_X, _, BACK_CERT_W, BACK_CERT_H = ROW0_BACK_CERT
BACK_NAME_X, _ = ROW0_BACK_NAME_POS
_, BACK_MEMBER_ID_Y_OFFSET = ROW0_BACK_MEMBER_ID_POS

FRONT_X_START = 0
FRONT_WIDTH = 1312
BACK_X_START = 1312
BACK_WIDTH = 1313

# ═══════════════════════════════════════════════════════════════
# FONT SIZES
# ═══════════════════════════════════════════════════════════════
FRONT_NAME_INITIAL_SIZE = 72
FRONT_NAME_MIN_SIZE = 14
BACK_FONT_SIZE = 24
BACK_SIGNATURE_LABEL_SIZE = 18
BACK_MEMBER_ID_SIZE = 20


# ═══════════════════════════════════════════════════════════════
# DATA STRUCTURES
# ═══════════════════════════════════════════════════════════════
@dataclass
class Rect:
    x: int
    y: int
    w: int
    h: int


@dataclass
class SlotLayout:
    row_index: int
    front_header: Rect
    front_name: Rect
    back_photo: Rect
    back_qr: Rect
    name_signature: Rect
    id_signature: Rect
    back_signature: Rect
    back_cert: Rect
    back_name_pos: tuple
    back_member_id_pos: tuple


def _row0_rect(box: tuple, row_index: int) -> Rect:
    """(x, y, w, h) for row 0 -> Rect for given row (y += row_index * ROW_HEIGHT)."""
    x, y0, w, h = box
    return Rect(x, y0 + row_index * ROW_HEIGHT, w, h)


def front_name_rect(row_index: int) -> Rect:
    """FRONT_NAME_BOX for row: R0 at (150,275)-(1125,625); each row top = prev bottom + 11*25."""
    y = FRONT_NAME_BOX_Y_ROW0 + row_index * (FRONT_NAME_BOX_H + FRONT_NAME_BOX_GAP)
    return Rect(FRONT_NAME_BOX_X, y, FRONT_NAME_BOX_W, FRONT_NAME_BOX_H)


def firstname_box_rect(row_index: int) -> Rect:
    """FIRSTNAME_BOX for row: R0 (175,300)-(1100,500); row i: y = 300 + i * 625."""
    y = FIRSTNAME_BOX_Y_ROW0 + row_index * FIRSTNAME_BOX_ROW_GAP
    return Rect(FIRSTNAME_BOX_X, y, FIRSTNAME_BOX_W, FIRSTNAME_BOX_H)


def lastname_box_rect(row_index: int) -> Rect:
    """LASTNAME_BOX for row: R0 (200,525)-(1075,600); row i: y = 525 + i * 625."""
    y = LASTNAME_BOX_Y_ROW0 + row_index * LASTNAME_BOX_ROW_GAP
    return Rect(LASTNAME_BOX_X, y, LASTNAME_BOX_W, LASTNAME_BOX_H)


def back_photo_rect(row_index: int) -> Rect:
    """BACK_PHOTO_BOX for row: R0 at (1200,75)-(1450,325); each row top = prev bottom + 15*25."""
    y = BACK_PHOTO_BOX_Y_ROW0 + row_index * (BACK_PHOTO_BOX_H + BACK_PHOTO_BOX_GAP)
    return Rect(BACK_PHOTO_BOX_X, y, BACK_PHOTO_BOX_W, BACK_PHOTO_BOX_H)


def back_qr_rect(row_index: int) -> Rect:
    """BACK_QR_BOX for row: R0 at (1200,350)-(1450,600); each row top = prev bottom + 15*25."""
    y = BACK_QR_BOX_Y_ROW0 + row_index * (BACK_QR_BOX_H + BACK_QR_BOX_GAP)
    return Rect(BACK_QR_BOX_X, y, BACK_QR_BOX_W, BACK_QR_BOX_H)


def name_signature_rect(row_index: int) -> Rect:
    """NAME_SIGNATURE_BOX for row: R0 at (1550,75)-(2075,125); each row top = prev bottom + 23*25."""
    y = NAME_SIGNATURE_BOX_Y_ROW0 + row_index * (NAME_SIGNATURE_BOX_H + NAME_SIGNATURE_BOX_GAP)
    return Rect(NAME_SIGNATURE_BOX_X, y, NAME_SIGNATURE_BOX_W, NAME_SIGNATURE_BOX_H)


def id_signature_rect(row_index: int) -> Rect:
    """ID_SIGNATURE_BOX for row: R0 at (1550,275)-(2075,325); each row top = prev bottom + 23*25."""
    y = ID_SIGNATURE_BOX_Y_ROW0 + row_index * (ID_SIGNATURE_BOX_H + ID_SIGNATURE_BOX_GAP)
    return Rect(ID_SIGNATURE_BOX_X, y, ID_SIGNATURE_BOX_W, ID_SIGNATURE_BOX_H)


def get_slot_layout(row_index: int) -> SlotLayout:
    rt = row_top(row_index)
    return SlotLayout(
        row_index=row_index,
        front_header=_row0_rect(ROW0_FRONT_HEADER, row_index),
        front_name=front_name_rect(row_index),
        back_photo=back_photo_rect(row_index),
        back_qr=back_qr_rect(row_index),
        name_signature=name_signature_rect(row_index),
        id_signature=id_signature_rect(row_index),
        back_signature=_row0_rect(ROW0_BACK_SIGNATURE, row_index),
        back_cert=_row0_rect(ROW0_BACK_CERT, row_index),
        back_name_pos=(ROW0_BACK_NAME_POS[0], ROW0_BACK_NAME_POS[1] + rt),
        back_member_id_pos=(ROW0_BACK_MEMBER_ID_POS[0], ROW0_BACK_MEMBER_ID_POS[1] + rt),
    )


def get_all_slots() -> List[SlotLayout]:
    return [get_slot_layout(i) for i in range(ROWS_PER_PAGE)]


def get_debug_boxes(row_index: int) -> List[tuple]:
    slot = get_slot_layout(row_index)
    return [
        ("FRONT_NAME_BOX", slot.front_name),
        ("FIRSTNAME_BOX", firstname_box_rect(row_index)),
        ("LASTNAME_BOX", lastname_box_rect(row_index)),
        ("BACK_PHOTO_BOX", slot.back_photo),
        ("BACK_QR_BOX", slot.back_qr),
        ("NAME_SIGNATURE_BOX", slot.name_signature),
        ("ID_SIGNATURE_BOX", slot.id_signature),
    ]


def get_all_debug_boxes() -> List[tuple]:
    out = []
    for row_index in range(ROWS_PER_PAGE):
        for name, rect in get_debug_boxes(row_index):
            out.append((f"{name}_R{row_index}", rect))
    return out
