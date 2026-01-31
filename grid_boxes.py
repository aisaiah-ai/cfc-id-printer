"""
Box mapping based on template_with_grid.png grid.

Grid system:
  - Minor lines every 25 px
  - Major lines every 500 px (every 20 grid units)
  - 1 grid unit = 25 pixels

Template: 2625 × 3375 px = 105 × 135 grid units
Rows: 5 ID cards per page → row height = 675 px = 27 grid units
"""

from typing import Tuple

# ════════════════════════════════════════════════════════════════
# GRID SYSTEM
# ════════════════════════════════════════════════════════════════

GRID_UNIT_PX = 25  # 1 grid unit = 25 pixels (minor grid spacing)

TEMPLATE_WIDTH_PX = 2625
TEMPLATE_HEIGHT_PX = 3375

WIDTH_UNITS = TEMPLATE_WIDTH_PX // GRID_UNIT_PX   # 105
HEIGHT_UNITS = TEMPLATE_HEIGHT_PX // GRID_UNIT_PX  # 135

# Rows: 5 ID cards per page
ID_ROWS = 5
ROW_HEIGHT_PX = TEMPLATE_HEIGHT_PX // ID_ROWS   # 675
ROW_HEIGHT_UNITS = ROW_HEIGHT_PX // GRID_UNIT_PX  # 27

# Major grid lines (every 500 px = 20 units)
MAJOR_GRID_UNITS = 20  # 500 / 25


def grid_to_px(unit: float) -> int:
    """Convert grid units to pixels (1 unit = 25 px)."""
    return int(unit * GRID_UNIT_PX)


def px_to_grid(px: float) -> float:
    """Convert pixels to grid units."""
    return px / GRID_UNIT_PX


# ════════════════════════════════════════════════════════════════
# BOX DEFINITIONS (in grid units)
#
# All per-row boxes use (x1, y1, x2, y2) with y relative to row top.
# Absolute y in pixels = row * ROW_HEIGHT_PX + grid_to_px(y1).
#
# To adjust: change the grid unit numbers to align with grid lines.
# ════════════════════════════════════════════════════════════════

# ─── FRONT (left half, x roughly 0–52 units) ────────────────────
# Name box: large first name + smaller last name below logo

NAME_BOX = (
    2,  7,  25, 22   # x1, y1, x2, y2 (grid units, y relative to row)
)
# In pixels (row 0): x 50–625, y 175–550

# ─── BACK (right half, x roughly 52–105 units) ──────────────────
# Photo box: upper left of back section

PHOTO_BOX = (
    54,  2,  60, 10   # x1, y1, x2, y2 (grid units, y relative to row)
)
# In pixels: x 1350–1500, y 50–250 (within row)

# QR code box: below photo

QR_BOX = (
    54, 12,  60, 19   # x1, y1, x2, y2 (grid units, y relative to row)
)
# In pixels: x 1350–1500, y 300–475 (within row)

# ─── BACK TEXT (to the right of photo/QR) ────────────────────────
# Positions as (x, y) in grid units, y relative to row top

TEXT_NAME_POS = (61,  2)   # Full name
TEXT_SIG_POS   = (61,  4)   # Signature line
TEXT_ID_POS    = (61,  6)   # Member ID line
TEXT_LINE_WIDTH_UNITS = 14   # Signature line length (14 × 25 = 350 px)


# ════════════════════════════════════════════════════════════════
# CONVERSION: grid box → pixel (x, y, w, h) for a given row
# ════════════════════════════════════════════════════════════════

def name_rect_px(row: int) -> Tuple[int, int, int, int]:
    """(x, y, width, height) in pixels for name box in given row."""
    x1, y1, x2, y2 = NAME_BOX
    row_y_px = row * ROW_HEIGHT_PX
    return (
        grid_to_px(x1),
        row_y_px + grid_to_px(y1),
        grid_to_px(x2 - x1),
        grid_to_px(y2 - y1),
    )


def photo_rect_px(row: int) -> Tuple[int, int, int, int]:
    """(x, y, width, height) in pixels for photo box in given row."""
    x1, y1, x2, y2 = PHOTO_BOX
    row_y_px = row * ROW_HEIGHT_PX
    return (
        grid_to_px(x1),
        row_y_px + grid_to_px(y1),
        grid_to_px(x2 - x1),
        grid_to_px(y2 - y1),
    )


def qr_rect_px(row: int) -> Tuple[int, int, int, int]:
    """(x, y, width, height) in pixels for QR box in given row."""
    x1, y1, x2, y2 = QR_BOX
    row_y_px = row * ROW_HEIGHT_PX
    return (
        grid_to_px(x1),
        row_y_px + grid_to_px(y1),
        grid_to_px(x2 - x1),
        grid_to_px(y2 - y1),
    )


def back_text_pos_px(row: int, text_key: str) -> Tuple[int, int]:
    """(x, y) in pixels for back text position. text_key: 'name'|'sig'|'id'."""
    pos_map = {
        "name": TEXT_NAME_POS,
        "sig": TEXT_SIG_POS,
        "id": TEXT_ID_POS,
    }
    gx, gy = pos_map[text_key]
    row_y_px = row * ROW_HEIGHT_PX
    return (grid_to_px(gx), row_y_px + grid_to_px(gy))


def signature_line_width_px() -> int:
    """Signature line length in pixels."""
    return grid_to_px(TEXT_LINE_WIDTH_UNITS)


# ════════════════════════════════════════════════════════════════
# DEBUG: list all boxes in grid units (for reference)
# ════════════════════════════════════════════════════════════════

def get_all_boxes_for_row(row: int) -> list:
    """
    Return list of box definitions for drawing debug outlines.
    Each item: {"name": str, "x1": int, "y1": int, "x2": int, "y2": int, "color": tuple}
    All in pixels.
    """
    row_y = row * ROW_HEIGHT_PX
    boxes = []

    # Name box (front)
    x1, y1, x2, y2 = NAME_BOX
    boxes.append({
        "name": "Name",
        "x1": grid_to_px(x1), "y1": row_y + grid_to_px(y1),
        "x2": grid_to_px(x2), "y2": row_y + grid_to_px(y2),
        "color": (0, 0.6, 0),
    })

    # Photo box (back)
    x1, y1, x2, y2 = PHOTO_BOX
    boxes.append({
        "name": "Photo",
        "x1": grid_to_px(x1), "y1": row_y + grid_to_px(y1),
        "x2": grid_to_px(x2), "y2": row_y + grid_to_px(y2),
        "color": (0, 0, 0.8),
    })

    # QR box (back)
    x1, y1, x2, y2 = QR_BOX
    boxes.append({
        "name": "QR",
        "x1": grid_to_px(x1), "y1": row_y + grid_to_px(y1),
        "x2": grid_to_px(x2), "y2": row_y + grid_to_px(y2),
        "color": (0.6, 0, 0.6),
    })

    return boxes
