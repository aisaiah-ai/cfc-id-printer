#!/usr/bin/env python3
"""Compare Template.pdf with output/ids.pdf page 1 - check size and sample pixels."""
import os
import sys
import fitz

def pixel_at(pix, x, y):
    """Get RGB at (x,y) for fitz Pixmap."""
    if x < 0 or x >= pix.width or y < 0 or y >= pix.height:
        return None
    i = (y * pix.width + x) * pix.n
    if pix.n >= 3:
        return (pix.samples[i], pix.samples[i+1], pix.samples[i+2])
    return (pix.samples[i], pix.samples[i], pix.samples[i])

def main():
    template_path = "Template.pdf"
    output_path = "output/ids.pdf"
    if not os.path.isfile(template_path):
        print("Missing", template_path)
        sys.exit(1)
    if not os.path.isfile(output_path):
        print("Missing", output_path)
        sys.exit(1)

    t_doc = fitz.open(template_path)
    o_doc = fitz.open(output_path)
    t_page = t_doc[0]
    o_page = o_doc[0]

    tr = t_page.rect
    or_ = o_page.rect
    print("Template page size (pt):", tr.width, "x", tr.height)
    print("Output  page size (pt):", or_.width, "x", or_.height)
    if abs(tr.width - or_.width) > 0.1 or abs(tr.height - or_.height) > 0.1:
        print("MISMATCH: page sizes differ")
    else:
        print("Page sizes match.")

    # Render both at 150 DPI for comparison
    scale = 150 / 72.0
    t_pix = t_page.get_pixmap(matrix=fitz.Matrix(scale, scale), alpha=False)
    o_pix = o_page.get_pixmap(matrix=fitz.Matrix(scale, scale), alpha=False)
    print("Template pix size:", t_pix.width, "x", t_pix.height)
    print("Output  pix size:", o_pix.width, "x", o_pix.height)

    # Save for visual comparison
    os.makedirs("output", exist_ok=True)
    t_pix.save("output/compare_template_only.png")
    o_pix.save("output/compare_output_page1.png")
    print("Saved output/compare_template_only.png and output/compare_output_page1.png")

    # Sample background regions (template-only: left/right margins, not over our content)
    # scale 150/72: 612pt->1275px, 792pt->1650px. Margins: (10,10), (10, 400), (10, 800), (1265, 400)
    samples = [(10, 10), (10, 400), (10, 800), (1265, 10)]
    all_ok = True
    for x, y in samples:
        t_rgb = pixel_at(t_pix, x, y)
        o_rgb = pixel_at(o_pix, x, y)
        if t_rgb is None or o_rgb is None:
            continue
        # Allow small diff (antialiasing)
        diff = sum(abs(a - b) for a, b in zip(t_rgb, o_rgb))
        ok = diff <= 15
        if not ok:
            all_ok = False
            print("MISMATCH at (%d,%d): template %s vs output %s" % (x, y, t_rgb, o_rgb))
        else:
            print("OK at (%d,%d): template %s output %s" % (x, y, t_rgb, o_rgb))
    if all_ok:
        print("All sampled background regions match template.")
    else:
        print("Some regions differ - output may not match template.")

    t_doc.close()
    o_doc.close()

if __name__ == "__main__":
    main()
