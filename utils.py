"""
Utility helpers: image load/crop, QR generation, text fitting.
"""

import io
import os
from typing import Optional, Tuple

import qrcode
from PIL import Image


# --- Image helpers ---


def load_and_cover_crop(
    image_path: str,
    target_width: int,
    target_height: int,
    fill_color: Tuple[int, int, int] = (200, 200, 200),
) -> Image.Image:
    """
    Load image from path and crop to fit target size using "cover" behavior:
    scale so the image covers the whole rect, then center-crop.
    Returns RGB PIL Image. If file missing, returns gray placeholder.
    """
    if not image_path or not os.path.isfile(image_path):
        # Gray placeholder
        img = Image.new("RGB", (target_width, target_height), color=fill_color)
        return img

    try:
        img = Image.open(image_path).convert("RGB")
    except Exception:
        img = Image.new("RGB", (target_width, target_height), color=fill_color)
        return img

    return cover_crop_pil(img, target_width, target_height)


def cover_crop_pil(
    img: Image.Image,
    target_width: int,
    target_height: int,
) -> Image.Image:
    """
    Center-crop and resize PIL image to exactly (target_width, target_height)
    using "cover" behavior: scale so the image covers the rect, then crop.
    """
    if img.size[0] <= 0 or img.size[1] <= 0:
        return Image.new("RGB", (target_width, target_height), (200, 200, 200))

    tw, th = target_width, target_height
    iw, ih = img.size
    scale = max(tw / iw, th / ih)
    new_w = int(iw * scale + 0.5)
    new_h = int(ih * scale + 0.5)
    img = img.resize((new_w, new_h), Image.Resampling.LANCZOS)
    # Center crop
    x0 = (new_w - tw) // 2
    y0 = (new_h - th) // 2
    img = img.crop((x0, y0, x0 + tw, y0 + th))
    return img


def pil_to_bytes_rgb(img: Image.Image, format: str = "PNG") -> bytes:
    """Return PNG (or other format) bytes of PIL Image (RGB)."""
    buf = io.BytesIO()
    if img.mode != "RGB":
        img = img.convert("RGB")
    img.save(buf, format=format)
    return buf.getvalue()


# --- QR helpers ---


def generate_qr_png(
    data: str,
    size_px: int,
    error_correction: str = "H",
    border: int = 2,
) -> bytes:
    """
    Generate QR code as PNG bytes. size_px is the module size in pixels
    (box size). Use error_correction 'L','M','Q','H'. Border = quiet zone
    in modules. Returns PNG bytes.
    """
    level_map = {"L": qrcode.constants.ERROR_CORRECT_L, "M": qrcode.constants.ERROR_CORRECT_M,
                 "Q": qrcode.constants.ERROR_CORRECT_Q, "H": qrcode.constants.ERROR_CORRECT_H}
    ec = level_map.get(error_correction, qrcode.constants.ERROR_CORRECT_H)

    qr = qrcode.QRCode(version=None, error_correction=ec, box_size=1, border=border)
    qr.add_data(data)
    qr.make(fit=True)

    # Matrix size in modules (with border)
    mat = qr.get_matrix()
    n = len(mat) + 2 * border
    # Scale so output is at least size_px; use integer scale for sharp pixels
    module_px = max(1, size_px // n)
    out_size = n * module_px

    img = qr.make_image(fill_color="black", back_color="white")
    # qrcode returns PIL Image; resize with nearest for sharp pixels
    img = img.resize((out_size, out_size), Image.Resampling.NEAREST)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def generate_qr_to_fit(
    data: str,
    width_px: int,
    height_px: int,
    error_correction: str = "H",
) -> Image.Image:
    """
    Generate QR as PIL Image sized to fit width_px x height_px.
    Uses nearest-neighbor when resizing to keep sharp pixels.
    """
    border = 2
    qr = qrcode.QRCode(version=None, error_correction=qrcode.constants.ERROR_CORRECT_H, box_size=1, border=border)
    qr.add_data(data)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    # Resize to exact target with nearest neighbor
    img = img.resize((width_px, height_px), Image.Resampling.NEAREST)
    return img.convert("RGB")


# --- Text fitting ---


def fit_text_uppercase(
    text: str,
    max_width_pt: float,
    max_height_pt: float,
    initial_font_size_pt: float = 24,
    min_font_size_pt: float = 8,
) -> Tuple[str, float]:
    """
    Return (text_upper, font_size_pt) so that the text (uppercase) fits
    within max_width_pt and max_height_pt. Uses a conservative width
    heuristic (0.62 pt per pt per char for Helvetica) so text does not
    overflow the box. Caller should still verify with font.text_length.
    """
    if not text or not text.strip():
        return ("", initial_font_size_pt)
    upper = text.strip().upper()
    size = initial_font_size_pt
    # Conservative: width ~ 0.62 * size * len (Helvetica is wide); height ~ 1.2 * size
    while size >= min_font_size_pt:
        approx_w = 0.62 * size * len(upper)
        approx_h = 1.2 * size
        if approx_w <= max_width_pt and approx_h <= max_height_pt:
            return (upper, size)
        size -= 2
    return (upper, min_font_size_pt)


def split_name_line(
    first: str,
    last: str,
    middle: Optional[str] = None,
    suffix: Optional[str] = None,
) -> Tuple[str, str]:
    """
    Return (line1, line2) for front card: typically first name on line 1,
    last name (and optional suffix) on line 2. Middle can be appended to first.
    """
    first_part = (first or "").strip()
    if (middle or "").strip():
        first_part = f"{first_part} {(middle or '').strip()}"
    last_part = (last or "").strip()
    if (suffix or "").strip():
        last_part = f"{last_part}, {(suffix or '').strip()}"
    return (first_part, last_part)
