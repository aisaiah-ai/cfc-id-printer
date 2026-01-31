#!/usr/bin/env python3
"""
CFC ID Card Generator — batch-generate printable ID cards from a template PNG and members CSV.
Canvas and all layout coordinates are in PIXELS. No unit conversion.
"""

import argparse
import csv
import io
import logging
import os
import re
import sys
from typing import List, Optional, Dict, Any

from PIL import Image

from layout import (
    CANVAS_WIDTH,
    CANVAS_HEIGHT,
    ROWS_PER_PAGE,
)
from renderer import draw_slot, draw_debug_overlay, draw_grid
from utils import pil_to_bytes_rgb

logging.basicConfig(level=logging.INFO, format="%(message)s")
log = logging.getLogger(__name__)

# Required CSV columns
REQUIRED_COLS = ["first_name", "last_name", "member_id", "photo_path", "qr_data"]
OPTIONAL_COLS = ["middle_name", "suffix", "role", "head_role", "head_name", "head_member_id", "area", "service"]


def load_members(csv_path: str, assets_dir: Optional[str] = None) -> List[Dict[str, Any]]:
    """Load members from CSV. Resolves photo_path relative to assets_dir."""
    if not os.path.isfile(csv_path):
        log.error("CSV file not found: %s", csv_path)
        sys.exit(1)

    with open(csv_path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames:
            log.error("CSV has no header row.")
            sys.exit(1)
        fieldnames = [c.strip() for c in reader.fieldnames]
        missing = [c for c in REQUIRED_COLS if c not in fieldnames]
        if missing:
            log.error("CSV missing required columns: %s. Found: %s", missing, fieldnames)
            sys.exit(1)
        rows = []
        for row in reader:
            r = {k.strip(): (v.strip() if isinstance(v, str) else v) for k, v in row.items() if k}
            photo = r.get("photo_path") or ""
            if photo and assets_dir and not os.path.isabs(photo):
                r["photo_path"] = os.path.normpath(os.path.join(assets_dir, photo))
            rows.append(r)
    return rows


def load_template_image(template_path: str) -> Image.Image:
    """
    Load template as PIL Image at CANVAS_WIDTH x CANVAS_HEIGHT (pixels).
    Prefer PNG (same base path as template_path). If not found, use blank canvas.
    """
    base, _ = os.path.splitext(template_path)
    png_path = base + ".png"
    if os.path.isfile(png_path):
        img = Image.open(png_path).convert("RGB")
        if img.size != (CANVAS_WIDTH, CANVAS_HEIGHT):
            img = img.resize((CANVAS_WIDTH, CANVAS_HEIGHT), Image.Resampling.LANCZOS)
        return img
    log.warning("Template PNG not found at %s; using blank canvas %sx%s", png_path, CANVAS_WIDTH, CANVAS_HEIGHT)
    return Image.new("RGB", (CANVAS_WIDTH, CANVAS_HEIGHT), (255, 255, 255))


def scale_to_height(image: Image.Image, target_height: int) -> Image.Image:
    """Scale image so height = target_height; width scales proportionally (maintain aspect ratio)."""
    w, h = image.size
    if h == 0:
        return image
    scale = target_height / h
    new_w = int(round(w * scale))
    new_h = target_height
    return image.resize((new_w, new_h), Image.Resampling.LANCZOS)


def build_output_pages(
    template_path: str,
    members: List[Dict[str, Any]],
    out_dir: str,
    debug: bool = False,
    output_height: Optional[int] = None,
) -> None:
    """Build one PNG per page. Full size CANVAS_WIDTH x CANVAS_HEIGHT; if output_height set, scale to that height (width proportional)."""
    template = load_template_image(template_path)
    total_pages = (len(members) + ROWS_PER_PAGE - 1) // ROWS_PER_PAGE
    os.makedirs(out_dir, exist_ok=True)

    for page_idx in range(total_pages):
        log.info("Generating page %d/%d…", page_idx + 1, total_pages)
        page_img = template.copy()
        draw_grid(page_img)
        for row_index in range(ROWS_PER_PAGE):
            member_idx = page_idx * ROWS_PER_PAGE + row_index
            if member_idx >= len(members):
                break
            draw_slot(page_img, members[member_idx], row_index, debug=debug)
        if output_height is not None:
            page_img = scale_to_height(page_img, output_height)
        png_path = os.path.join(out_dir, "page_%03d.png" % (page_idx + 1))
        page_img.save(png_path)
    log.info("Saved %d page(s) to %s", total_pages, out_dir)


def load_debug_base_image(template_path: str) -> Image.Image:
    """
    Load the image to use as debug background. Prefer template_with_grid.png
    (reference with grid/rulers) so our boxes overlay the same layout; else use Template.png + drawn grid.
    """
    # Look in same directory as template, then cwd
    template_dir = os.path.dirname(os.path.abspath(template_path))
    cwd = os.getcwd()
    candidates = [
        os.path.join(template_dir, "template_with_grid.png"),
        os.path.join(cwd, "template_with_grid.png"),
        "template_with_grid.png",
        os.path.join(template_dir, "Template.png"),
        os.path.join(cwd, "Template.png"),
    ]
    base, _ = os.path.splitext(template_path)
    candidates.append(base + ".png")
    for path in candidates:
        if path and os.path.isfile(path):
            img = Image.open(path).convert("RGB")
            if img.size != (CANVAS_WIDTH, CANVAS_HEIGHT):
                img = img.resize((CANVAS_WIDTH, CANVAS_HEIGHT), Image.Resampling.LANCZOS)
            return img
    img = Image.new("RGB", (CANVAS_WIDTH, CANVAS_HEIGHT), (255, 255, 255))
    return img


def run_debug(template_path: str, out_dir: str) -> None:
    """Draw layout boxes (and grid if needed) on reference image; save as debug_layout.png and debug_layout.jpg."""
    os.makedirs(out_dir, exist_ok=True)
    img = load_debug_base_image(template_path).copy()
    # Draw our grid so output always has the 25px grid (matches template_with_grid reference)
    draw_grid(img)
    draw_debug_overlay(img)
    out_png = os.path.join(out_dir, "debug_layout.png")
    out_jpg = os.path.join(out_dir, "debug_layout.jpg")
    img.save(out_png)
    img.save(out_jpg, "JPEG", quality=95)
    log.info("Debug layout saved: %s and %s", out_png, out_jpg)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Batch-generate CFC ID cards from template PNG and members CSV (pixel layout, no unit conversion).",
    )
    parser.add_argument("--input", "-i", default="assets/csv/members.csv", help="Path to members CSV")
    parser.add_argument("--assets-dir", "-a", default="assets", help="Base directory for resolving photo_path")
    parser.add_argument("--template", "-t", default="Template.pdf", help="Path to template (PNG with same base name is used)")
    parser.add_argument("--outdir", "-o", default="output", help="Output directory")
    parser.add_argument(
        "--format",
        "-f",
        choices=["png", "pdf", "both"],
        default="png",
        help="Output format: png, pdf, or both",
    )
    parser.add_argument(
        "--debug",
        action="store_true",
        help="Draw all layout boxes and labels; export debug_layout.png",
    )
    parser.add_argument(
        "--output-height",
        type=int,
        default=None,
        metavar="PIXELS",
        help="Scale output to this height (width proportional); maintains aspect ratio",
    )
    args = parser.parse_args()

    # Template: we use the PNG (same base as --template)
    base, _ = os.path.splitext(args.template)
    template_png = base + ".png"
    if not os.path.isfile(template_png):
        log.warning("Template PNG not found: %s (will use blank canvas)", template_png)

    members = load_members(args.input, assets_dir=args.assets_dir)
    log.info("Loaded %d members", len(members))

    os.makedirs(args.outdir, exist_ok=True)

    if args.debug:
        run_debug(args.template, args.outdir)

    if args.format in ("png", "both"):
        build_output_pages(args.template, members, args.outdir, debug=args.debug, output_height=args.output_height)

    if args.format in ("pdf", "both"):
        try:
            import fitz
        except ImportError:
            log.error("PDF output requires PyMuPDF. Run: pip install PyMuPDF")
            sys.exit(1)
        template = load_template_image(args.template)
        total_pages = (len(members) + ROWS_PER_PAGE - 1) // ROWS_PER_PAGE
        out_doc = fitz.open()
        for page_idx in range(total_pages):
            page_img = template.copy()
            draw_grid(page_img)
            for row_index in range(ROWS_PER_PAGE):
                member_idx = page_idx * ROWS_PER_PAGE + row_index
                if member_idx >= len(members):
                    break
                draw_slot(page_img, members[member_idx], row_index, debug=args.debug)
            if args.output_height is not None:
                page_img = scale_to_height(page_img, args.output_height)
            w, h = page_img.size
            img_bytes = pil_to_bytes_rgb(page_img, "PNG")
            new_page = out_doc.new_page(width=w, height=h)
            new_page.insert_image(fitz.Rect(0, 0, w, h), stream=img_bytes)
        pdf_path = os.path.join(args.outdir, "ids.pdf")
        out_doc.save(pdf_path, garbage=4, deflate=True)
        out_doc.close()
        log.info("Saved %s", pdf_path)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        log.error("Error: %s", e)
        import traceback
        traceback.print_exc()
        sys.exit(1)
