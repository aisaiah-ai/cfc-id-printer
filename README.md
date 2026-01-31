# CFC ID Card Generator

Batch-generate printable **Couples for Christ** ID cards from a template PDF and a members list (CSV). Outputs multi-page print-ready PDF and/or high-resolution PNGs (300 DPI+).

## Features

- **5 ID slots per page**: left column = front (big name), right column = back (photo, QR, member ID, signature line).
- **Configurable layout**: coordinates for each slot in `config.json` or defaults in `layout.py`.
- **Missing photo**: gray placeholder box when `photo_path` is missing or invalid.
- **Text fitting**: first/last name on front auto-shrinks to fit the name box (bold uppercase).
- **QR codes**: high quality, error correction H, sharp pixels.
- **Debug mode**: `--debug-layout` exports red/blue overlays so you can calibrate coordinates.

## Installation

1. **Python 3.9+** required.

2. Create a virtual environment (recommended):

   ```bash
   python3 -m venv venv
   source venv/bin/activate   # Windows: venv\Scripts\activate
   ```

3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

## Inputs

| Input | Description |
|-------|-------------|
| **Template.pdf** | One-page PDF in project root. Layout: 5 slots per page (left = front, right = back). Page size should be Letter (612×792 pt) or A4; config can override. You can create a minimal placeholder with `python make_template.py`. |
| **Template.png** | Optional. If you place **Template.png** next to Template.pdf (same name, `.png` extension), it is used as the background instead of rasterizing the PDF, so the output matches your design exactly. |
| **assets/** | CSV, photos, and QR-related assets live here. Default: `assets/csv/members.csv`, `assets/photos/`, `assets/qr_code/` (optional). |
| **members.csv** | Path to members CSV (default `assets/csv/members.csv`). Required columns: `first_name`, `last_name`, `member_id`, `photo_path`, `qr_data`. Optional: `middle_name`, `suffix`. `photo_path` is relative to `--assets-dir` (e.g. `photos/IM-2019-271148.jpg`). |
| **config.json** | (Optional) Override slot rectangles and positions. See below. |

### CSV columns (exact names)

- `first_name`, `last_name`, `member_id`, `photo_path`, `qr_data` — **required**
- `middle_name`, `suffix` — optional

Example (paths relative to `assets/` when using `--assets-dir assets`):

```csv
first_name,last_name,member_id,photo_path,qr_data,middle_name,suffix
Arnold,Dajao,IM-2019-271148,photos/IM-2019-271148.jpg,https://cfc.org/verify/IM-2019-271148,,
Hope,Dajao,IM-2019-271149,photos/IM-2019-271149.jpg,https://cfc.org/verify/IM-2019-271149,,
```

## How to run

**Default (PDF + PNG pages, 300 DPI; CSV and photos from `assets/`):**

```bash
python main.py --input assets/csv/members.csv --template Template.pdf --outdir output --format both --assets-dir assets
```

**PDF only:**

```bash
python main.py -i assets/csv/members.csv -t Template.pdf -o output --format pdf -a assets
```

**PNG pages only:**

```bash
python main.py -i assets/csv/members.csv -t Template.pdf -o output --format png --dpi 300 -a assets
```

**Also export one PNG per member (front+back row):**

```bash
python main.py -i assets/csv/members.csv -t Template.pdf -o output --format both --png-cards -a assets
```

**Use custom config and debug layout:**

```bash
python main.py -i assets/csv/members.csv -t Template.pdf -o output -c config.json --debug-layout -a assets
```

### Outputs

| Output | Description |
|--------|-------------|
| `output/ids.pdf` | Multi-page print-ready PDF (when `--format pdf` or `both`). |
| `output/png_pages/page_001.png`, … | One PNG per page at 300 DPI (when `--format png` or `both`). |
| `output/png_cards/<member_id>.png` | One image per member, front+back row (when `--png-cards`). |
| `output/debug_layout.pdf` | Template with red/blue boxes and labels (when `--debug-layout`). |
| `output/debug_layout.png` | Same as above, single PNG. |

## How to debug layout and tweak coordinates

Slot positions are defined in **points** (72 points = 1 inch). Origin (0,0) is **top-left** of the page.

1. **Run debug layout** to see where the code thinks each region is:

   ```bash
   python main.py -i assets/csv/members.csv -t Template.pdf -o output --debug-layout -a assets
   ```

   This writes:
   - `output/debug_layout.pdf`
   - `output/debug_layout.png`

   **Blue** = front name area for each slot. **Red** = back photo and QR areas.

2. **Compare** `debug_layout.pdf` (or the PNG) with your actual `Template.pdf`. If boxes don’t line up with your design:
   - Open `config.json`.
   - Adjust the `slots` array: each entry is for slot index 0..4 (top to bottom).
   - For each slot you can override:
     - `front_name_rect`: `[x, y, width, height]` — front (left) name box
     - `back_photo_rect`: `[x, y, width, height]` — back photo
     - `back_qr_rect`: `[x, y, width, height]` — back QR
     - `back_name_pos`: `[x, y]` — small name on back
     - `back_member_id_pos`: `[x, y]` — “Member ID: …” on back
     - `back_signature_rect`: `[x, y, width, height]` — signature line

3. **Re-run with config** and optionally debug again:

   ```bash
   python main.py -i assets/csv/members.csv -t Template.pdf -o output -c config.json --debug-layout -a assets
   ```

4. **Defaults** live in `layout.py`: all measurements are in **inches** (canonical unit). Helpers: `inches_to_points(in)`, `get_row_top_y(row_index)`. Constants: `PAGE_WIDTH_IN`, `PAGE_HEIGHT_IN`, `ROW_HEIGHT_IN`, `LEFT_X_IN`, `FRONT_WIDTH_IN`, `RIGHT_X_IN`, `BACK_WIDTH_IN`, `PHOTO_*`, `QR_*`, `SIGNATURE_LINE_*`, `SMALL_NAME_*`, `MEMBER_ID_*`, etc. Slots are built by `_build_slot(i)` from these constants only.

## Adjusting measurements (printer scaling)

If your printer scales differently or you need to nudge elements:

1. **Run debug layout** to see where boxes fall:  
   `python main.py --debug-layout -o output`
2. Open `output/debug_layout.pdf` or `output/debug_layout.png`. Semi-transparent boxes are labeled (Front box, Back box, Photo box, QR box, Signature line) per slot.
3. **Edit `layout.py`** and change the inch constants (e.g. `PHOTO_X_IN`, `PHOTO_Y_OFFSET_IN`, `ROW_HEIGHT_IN`, `LEFT_X_IN`). All layout is derived from these; no hard-coded numbers in drawing code.
4. **Optional:** override per-slot in `config.json` with values in **points** (1 inch = 72 pt) for `front_rect`, `front_name_rect`, `back_rect`, `back_photo_rect`, `back_qr_rect`, `back_signature_rect`, `back_name_pos`, `back_member_id_pos`.
5. Re-run with `--debug-layout` to confirm before generating IDs.

## Assumptions about coordinates

- **Canonical unit:** inches in `layout.py`; converted to points (72 pt = 1 in) for PDF.
- **Page:** 8.5″ × 11″ (Letter). Row top: `get_row_top_y(row_index)` = top margin + row_index × row height (in points).
- **One template page** = one physical sheet with 5 ID slots. Each slot has a **front** (left) and **back** (right) region.
- **Left (front):** name area with header band; name auto-shrinks and is uppercase/bold.
- **Right (back):** photo box, QR box, small name, “Member ID: …”, signature line.
- Slots **0–4** top to bottom. All rects **(x, y, width, height)** in points; **y** down from top.
- To use A4 or different margins, change `PAGE_*_IN`, `TOP_MARGIN_IN`, `ROW_HEIGHT_IN` in `layout.py`, or override in `config.json` (values in points).

## Error handling

- **Missing CSV columns**: Script exits with a clear message listing required columns.
- **Missing photo file**: A warning is logged and a gray placeholder is used for that member.
- **Missing template**: Script exits with an error.

## Project layout

```
.
├── main.py          # CLI and PDF/PNG generation
├── layout.py        # Slot definitions and config loading
├── utils.py         # Image crop, QR, text fitting
├── make_template.py # Create minimal Template.pdf if missing
├── requirements.txt
├── config.json      # Optional layout overrides
├── Template.pdf     # 1 page, 5 slots (run make_template.py to create placeholder)
├── Template.png     # Optional: same design as PNG → used as background for exact match
├── assets/
│   ├── csv/         # members.csv (default --input)
│   ├── photos/      # Headshots (photo_path relative to assets)
│   └── qr_code/     # Optional pre-made QR images
└── README.md
```

## License

Use as needed for your CFC chapter.
