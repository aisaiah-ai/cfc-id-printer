#!/usr/bin/env python3
"""Create a minimal Template.pdf (1 page, 5 slots) if it doesn't exist."""

import os
import fitz

OUT = "Template.pdf"
if os.path.isfile(OUT):
    print(f"{OUT} already exists; skipping.")
    exit(0)

doc = fitz.open()
page = doc.new_page(width=612, height=792)
# Light gray background
page.draw_rect(page.rect, color=(0.95, 0.95, 0.95), fill=(0.98, 0.98, 0.98))
# Slot dividers (horizontal lines between 5 rows)
for i in range(1, 5):
    y = 792 * i / 5
    page.draw_line((0, y), (612, y), color=(0.7, 0.7, 0.7), width=0.5)
# Vertical line between front and back
page.draw_line((306, 0), (306, 792), color=(0.7, 0.7, 0.7), width=0.5)
# Placeholder text: "COUPLES FOR CHRIST" on front of slot 0
page.insert_text((80, 80), "COUPLES FOR CHRIST", fontsize=14, fontname="helv", color=(0.3, 0.3, 0.3))
page.insert_text((80, 400), "(Template: replace with your design)", fontsize=10, fontname="helv", color=(0.5, 0.5, 0.5))
doc.save(OUT)
doc.close()
print(f"Created {OUT}")
