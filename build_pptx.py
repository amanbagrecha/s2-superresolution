"""Build a PPTX presentation with TEC SOLUTION dark theme and client.qmd content."""

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pathlib import Path

SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)

# TEC SOLUTION dark theme colors
BG_DARK = RGBColor(0x0F, 0x11, 0x16)
BG_CARD = RGBColor(0x1A, 0x1D, 0x26)
PURPLE = RGBColor(0xB1, 0x65, 0xFB)
PURPLE_LIGHT = RGBColor(0xD6, 0xBC, 0xFA)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
GRAY_LIGHT = RGBColor(0xE2, 0xE8, 0xF0)
GRAY_MID = RGBColor(0x94, 0xA3, 0xB8)
GRAY_DIM = RGBColor(0x71, 0x80, 0x96)
GRAY_DARK = RGBColor(0x37, 0x41, 0x51)

IMG = Path("slides/images")

prs = Presentation()
prs.slide_width = SLIDE_W
prs.slide_height = SLIDE_H


def set_bg(slide, color=BG_DARK):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_textbox(slide, left, top, width, height, text, font_size=18,
                color=WHITE, bold=False, align=PP_ALIGN.LEFT, font_name="Calibri"):
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(font_size)
    p.font.color.rgb = color
    p.font.bold = bold
    p.font.name = font_name
    p.alignment = align
    return tf


def add_para(tf, text, font_size=18, color=WHITE, bold=False, space_before=Pt(6),
             font_name="Calibri", align=PP_ALIGN.LEFT):
    p = tf.add_paragraph()
    p.text = text
    p.font.size = Pt(font_size)
    p.font.color.rgb = color
    p.font.bold = bold
    p.font.name = font_name
    p.alignment = align
    if space_before:
        p.space_before = space_before
    return p


def add_bullet(tf, text, font_size=16, color=GRAY_LIGHT, level=0, font_name="Calibri"):
    p = tf.add_paragraph()
    p.text = text
    p.font.size = Pt(font_size)
    p.font.color.rgb = color
    p.font.name = font_name
    p.level = level
    p.space_before = Pt(4)
    return p


def add_image(slide, img_path, left, top, width=None, height=None):
    return slide.shapes.add_picture(str(img_path), left, top, width=width, height=height)


def add_footer(slide, text="© 2026 TEC SOLUTION. All rights reserved · Confidential"):
    add_textbox(slide, Inches(0.5), Inches(7.0), Inches(12), Inches(0.4),
                text, font_size=9, color=GRAY_DIM, align=PP_ALIGN.LEFT)


def add_slide_number(slide, num):
    add_textbox(slide, Inches(12.5), Inches(7.0), Inches(0.5), Inches(0.4),
                str(num), font_size=9, color=GRAY_DIM, align=PP_ALIGN.RIGHT)


def add_purple_accent(slide, left, top, width=Inches(0.15), height=Inches(0.5)):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = PURPLE
    shape.line.fill.background()


def add_card(slide, left, top, width, height):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = BG_CARD
    shape.line.fill.background()
    return shape


# ── Slide 1: Title ──
sl = prs.slides.add_slide(prs.slide_layouts[6])  # blank
set_bg(sl)
add_textbox(sl, Inches(1), Inches(2.0), Inches(11), Inches(1.2),
            "Enhancing Satellite Imagery with AI", font_size=40, color=WHITE, bold=True)
add_textbox(sl, Inches(1), Inches(3.4), Inches(11), Inches(0.8),
            "From 10m to 2.5m Resolution — Without Buying New Data",
            font_size=22, color=PURPLE_LIGHT)
add_textbox(sl, Inches(1), Inches(4.8), Inches(11), Inches(0.5),
            "Aman Bagrecha", font_size=16, color=GRAY_MID)
add_footer(sl)

# ── Slide 2: The Challenge ──
sl = prs.slides.add_slide(prs.slide_layouts[6])
set_bg(sl)
add_purple_accent(sl, Inches(0.5), Inches(0.5), height=Inches(0.45))
add_textbox(sl, Inches(0.85), Inches(0.45), Inches(6), Inches(0.6),
            "The Challenge", font_size=30, color=WHITE, bold=True)

tf = add_textbox(sl, Inches(0.8), Inches(1.4), Inches(5.5), Inches(4.5),
                 "Sentinel-2 is the backbone of Earth observation",
                 font_size=20, color=WHITE, bold=True)
add_bullet(tf, "Free, global coverage every 5 days")
add_bullet(tf, "But limited to 10m spatial resolution")
add_bullet(tf, "Commercial VHR imagery is expensive")
add_para(tf, "", font_size=10)
add_para(tf, "What if we could get 4x sharper imagery from the same free data?",
         font_size=18, color=PURPLE_LIGHT, bold=True)

add_image(sl, IMG / "input_10m_overview.png", Inches(7.2), Inches(1.4),
          width=Inches(5.2))
add_textbox(sl, Inches(7.2), Inches(6.0), Inches(5.2), Inches(0.4),
            "Sentinel-2 input at 10m — Riyadh, Saudi Arabia",
            font_size=11, color=GRAY_MID, align=PP_ALIGN.CENTER)
add_footer(sl)
add_slide_number(sl, 2)

# ── Slide 3: The Solution ──
sl = prs.slides.add_slide(prs.slide_layouts[6])
set_bg(sl)
add_purple_accent(sl, Inches(0.5), Inches(0.5), height=Inches(0.45))
add_textbox(sl, Inches(0.85), Inches(0.45), Inches(6), Inches(0.6),
            "The Solution: AI Super-Resolution", font_size=30, color=WHITE, bold=True)

tf = add_textbox(sl, Inches(0.8), Inches(1.4), Inches(5.5), Inches(4.5),
                 "Deep learning models can enhance spatial detail from 10m to 2.5m resolution.",
                 font_size=18, color=GRAY_LIGHT)
add_bullet(tf, "Trained on millions of satellite image pairs")
add_bullet(tf, "Learns to reconstruct fine details: buildings, roads, vegetation")
add_bullet(tf, "Runs in seconds on standard hardware")
add_bullet(tf, "No additional data acquisition cost")

add_image(sl, IMG / "sen2sr_overview.png", Inches(7.2), Inches(1.4),
          width=Inches(5.2))
add_textbox(sl, Inches(7.2), Inches(6.0), Inches(5.2), Inches(0.4),
            "AI-enhanced output at 2.5m resolution",
            font_size=11, color=GRAY_MID, align=PP_ALIGN.CENTER)
add_footer(sl)
add_slide_number(sl, 3)

# ── Slide 4: Before & After ──
sl = prs.slides.add_slide(prs.slide_layouts[6])
set_bg(sl)
add_purple_accent(sl, Inches(0.5), Inches(0.5), height=Inches(0.45))
add_textbox(sl, Inches(0.85), Inches(0.45), Inches(6), Inches(0.6),
            "Before & After", font_size=30, color=WHITE, bold=True)

# Left card
add_card(sl, Inches(0.8), Inches(1.3), Inches(5.6), Inches(5.5))
add_textbox(sl, Inches(1.0), Inches(1.4), Inches(5), Inches(0.4),
            "Original (10m)", font_size=18, color=GRAY_MID, bold=True)
add_image(sl, IMG / "patch_a_input_10m.png", Inches(1.8), Inches(2.0), width=Inches(3.6))
add_textbox(sl, Inches(1.0), Inches(5.9), Inches(5.2), Inches(0.5),
            "Buildings are indistinct blobs; road network barely visible.",
            font_size=12, color=GRAY_MID)

# Right card
add_card(sl, Inches(6.8), Inches(1.3), Inches(5.6), Inches(5.5))
add_textbox(sl, Inches(7.0), Inches(1.4), Inches(5), Inches(0.4),
            "AI-Enhanced (2.5m)", font_size=18, color=PURPLE_LIGHT, bold=True)
add_image(sl, IMG / "patch_a_sen2sr.png", Inches(7.8), Inches(2.0), width=Inches(3.6))
add_textbox(sl, Inches(7.0), Inches(5.9), Inches(5.2), Inches(0.5),
            "Individual buildings, road edges, and urban structure clearly resolved.",
            font_size=12, color=GRAY_MID)
add_footer(sl)
add_slide_number(sl, 4)

# ── Slide 5: Use Cases ──
sl = prs.slides.add_slide(prs.slide_layouts[6])
set_bg(sl)
add_purple_accent(sl, Inches(0.5), Inches(0.5), height=Inches(0.45))
add_textbox(sl, Inches(0.85), Inches(0.45), Inches(6), Inches(0.6),
            "Use Cases Unlocked", font_size=30, color=WHITE, bold=True)

cases = [
    ("Urban & Infrastructure", ["Building footprint extraction", "Road network mapping",
                                "Construction monitoring", "Informal settlement detection"]),
    ("Agriculture", ["Field boundary delineation", "Crop type mapping at parcel level",
                     "Irrigation canal monitoring"]),
    ("Environment & Disaster", ["Flood extent mapping at finer detail",
                                "Deforestation edge detection", "Coastal erosion monitoring"]),
    ("Defence & Security", ["Change detection at higher resolution",
                           "Asset monitoring", "Border area surveillance"]),
]

for i, (title, items) in enumerate(cases):
    col = i % 2
    row = i // 2
    x = Inches(0.8 + col * 6.2)
    y = Inches(1.3 + row * 2.8)
    add_card(sl, x, y, Inches(5.6), Inches(2.5))
    tf = add_textbox(sl, x + Inches(0.3), y + Inches(0.2), Inches(5), Inches(2.2),
                     title, font_size=18, color=PURPLE_LIGHT, bold=True)
    for item in items:
        add_bullet(tf, item, font_size=14, color=GRAY_LIGHT)

add_footer(sl)
add_slide_number(sl, 5)

# ── Slide 6: Models evaluated ──
sl = prs.slides.add_slide(prs.slide_layouts[6])
set_bg(sl)
add_purple_accent(sl, Inches(0.5), Inches(0.5), height=Inches(0.45))
add_textbox(sl, Inches(0.85), Inches(0.45), Inches(10), Inches(0.6),
            "We Evaluated 6 AI Models", font_size=30, color=WHITE, bold=True)
add_textbox(sl, Inches(0.85), Inches(1.1), Inches(10), Inches(0.4),
            "Tested on the same area in Riyadh to find the best fit for production use.",
            font_size=16, color=GRAY_MID)

# Table
rows_data = [
    ["Model", "Speed", "GPU Required", "Bands", "Best For"],
    ["SEN2SRLite", "9 sec", "Minimal", "RGBN", "General-purpose baseline"],
    ["EvoLand", "30 sec", "None (CPU)", "RGBN", "Easy deployment"],
    ["L1BSR", "9 sec", "Low", "RGBN", "Quick 5m output"],
    ["DiffFuSR", "83 sec", "Heavy", "RGB", "Highest visual quality"],
    ["OpenSR", "137 sec", "Heavy", "RGBN", "Research-grade diffusion"],
    ["Satlas", "35 sec", "Low", "RGB", "Multi-date fusion"],
]
tbl = sl.shapes.add_table(7, 5, Inches(0.8), Inches(1.7), Inches(11.5), Inches(4.5)).table
tbl.columns[0].width = Inches(2.2)
tbl.columns[1].width = Inches(1.8)
tbl.columns[2].width = Inches(2.5)
tbl.columns[3].width = Inches(1.5)
tbl.columns[4].width = Inches(3.5)

for r, row in enumerate(rows_data):
    for c, val in enumerate(row):
        cell = tbl.cell(r, c)
        cell.text = val
        for p in cell.text_frame.paragraphs:
            p.font.size = Pt(14)
            p.font.name = "Calibri"
            if r == 0:
                p.font.color.rgb = PURPLE_LIGHT
                p.font.bold = True
            else:
                p.font.color.rgb = GRAY_LIGHT
        cell.fill.solid()
        cell.fill.fore_color.rgb = BG_CARD if r % 2 == 1 else BG_DARK

add_footer(sl)
add_slide_number(sl, 6)

# ── Slide 7: CNN Input vs SEN2SRLite ──
sl = prs.slides.add_slide(prs.slide_layouts[6])
set_bg(sl)
add_purple_accent(sl, Inches(0.5), Inches(0.5), height=Inches(0.45))
add_textbox(sl, Inches(0.85), Inches(0.45), Inches(10), Inches(0.6),
            "CNN Models: Input vs SEN2SRLite", font_size=30, color=WHITE, bold=True)

add_card(sl, Inches(0.8), Inches(1.3), Inches(5.6), Inches(5.5))
add_textbox(sl, Inches(1.0), Inches(1.4), Inches(5), Inches(0.4),
            "Input (10m)", font_size=16, color=GRAY_MID, bold=True)
add_image(sl, IMG / "patch_a_input_10m.png", Inches(1.6), Inches(2.0), width=Inches(4.0))

add_card(sl, Inches(6.8), Inches(1.3), Inches(5.6), Inches(5.5))
add_textbox(sl, Inches(7.0), Inches(1.4), Inches(5), Inches(0.4),
            "SEN2SRLite (2.5m)", font_size=16, color=PURPLE_LIGHT, bold=True)
add_image(sl, IMG / "patch_a_sen2sr.png", Inches(7.6), Inches(2.0), width=Inches(4.0))

add_textbox(sl, Inches(1.0), Inches(6.2), Inches(11.5), Inches(0.5),
            "Clean sharpening with neutral colors; best edge definition for buildings and roads.",
            font_size=14, color=GRAY_MID)
add_footer(sl)
add_slide_number(sl, 7)

# ── Slide 8: SEN2SRLite vs EvoLand ──
sl = prs.slides.add_slide(prs.slide_layouts[6])
set_bg(sl)
add_purple_accent(sl, Inches(0.5), Inches(0.5), height=Inches(0.45))
add_textbox(sl, Inches(0.85), Inches(0.45), Inches(10), Inches(0.6),
            "CNN Models: SEN2SRLite vs EvoLand", font_size=30, color=WHITE, bold=True)

add_card(sl, Inches(0.8), Inches(1.3), Inches(5.6), Inches(5.5))
add_textbox(sl, Inches(1.0), Inches(1.4), Inches(5), Inches(0.4),
            "SEN2SRLite (2.5m)", font_size=16, color=PURPLE_LIGHT, bold=True)
add_image(sl, IMG / "patch_a_sen2sr.png", Inches(1.6), Inches(2.0), width=Inches(4.0))

add_card(sl, Inches(6.8), Inches(1.3), Inches(5.6), Inches(5.5))
add_textbox(sl, Inches(7.0), Inches(1.4), Inches(5), Inches(0.4),
            "EvoLand (2.5m, ONNX)", font_size=16, color=PURPLE_LIGHT, bold=True)
add_image(sl, IMG / "patch_a_evoland.png", Inches(7.6), Inches(2.0), width=Inches(4.0))

add_textbox(sl, Inches(1.0), Inches(6.2), Inches(11.5), Inches(0.5),
            "Very similar sharpness; EvoLand runs on CPU only (no GPU needed), easiest to deploy.",
            font_size=14, color=GRAY_MID)
add_footer(sl)
add_slide_number(sl, 8)

# ── Slide 9: DiffFuSR vs OpenSR ──
sl = prs.slides.add_slide(prs.slide_layouts[6])
set_bg(sl)
add_purple_accent(sl, Inches(0.5), Inches(0.5), height=Inches(0.45))
add_textbox(sl, Inches(0.85), Inches(0.45), Inches(10), Inches(0.6),
            "Diffusion Models: DiffFuSR vs OpenSR", font_size=30, color=WHITE, bold=True)

add_card(sl, Inches(0.8), Inches(1.3), Inches(5.6), Inches(5.5))
add_textbox(sl, Inches(1.0), Inches(1.4), Inches(5), Inches(0.4),
            "DiffFuSR (2.5m)", font_size=16, color=PURPLE_LIGHT, bold=True)
add_image(sl, IMG / "patch_a_difffusr.png", Inches(1.6), Inches(2.0), width=Inches(4.0))

add_card(sl, Inches(6.8), Inches(1.3), Inches(5.6), Inches(5.5))
add_textbox(sl, Inches(7.0), Inches(1.4), Inches(5), Inches(0.4),
            "OpenSR (2.5m)", font_size=16, color=PURPLE_LIGHT, bold=True)
add_image(sl, IMG / "patch_a_opensr.png", Inches(7.6), Inches(2.0), width=Inches(4.0))

add_textbox(sl, Inches(1.0), Inches(6.2), Inches(11.5), Inches(0.5),
            "Diffusion models add finer texture at the cost of 10-15x longer processing and heavier GPU requirements.",
            font_size=14, color=GRAY_MID)
add_footer(sl)
add_slide_number(sl, 9)

# ── Slide 10: DiffFuSR vs Satlas ──
sl = prs.slides.add_slide(prs.slide_layouts[6])
set_bg(sl)
add_purple_accent(sl, Inches(0.5), Inches(0.5), height=Inches(0.45))
add_textbox(sl, Inches(0.85), Inches(0.45), Inches(10), Inches(0.6),
            "Multi-Date Fusion: DiffFuSR vs Satlas", font_size=30, color=WHITE, bold=True)

add_card(sl, Inches(0.8), Inches(1.3), Inches(5.6), Inches(5.5))
add_textbox(sl, Inches(1.0), Inches(1.4), Inches(5), Inches(0.4),
            "DiffFuSR (single image)", font_size=16, color=PURPLE_LIGHT, bold=True)
add_image(sl, IMG / "patch_b_difffusr.png", Inches(1.6), Inches(2.0), width=Inches(4.0))

add_card(sl, Inches(6.8), Inches(1.3), Inches(5.6), Inches(5.5))
add_textbox(sl, Inches(7.0), Inches(1.4), Inches(5), Inches(0.4),
            "Satlas (8 images)", font_size=16, color=PURPLE_LIGHT, bold=True)
add_image(sl, IMG / "patch_b_satlas.png", Inches(7.6), Inches(2.0), width=Inches(4.0))

add_textbox(sl, Inches(1.0), Inches(6.2), Inches(11.5), Inches(0.5),
            "Multi-date models combine 8 revisits for real sub-pixel detail, but require a more complex pipeline.",
            font_size=14, color=GRAY_MID)
add_footer(sl)
add_slide_number(sl, 10)

# ── Slide 11: Recording GIF ──
sl = prs.slides.add_slide(prs.slide_layouts[6])
set_bg(sl)
add_purple_accent(sl, Inches(0.5), Inches(0.5), height=Inches(0.45))
add_textbox(sl, Inches(0.85), Inches(0.45), Inches(10), Inches(0.6),
            "Live Demo", font_size=30, color=WHITE, bold=True)

add_image(sl, IMG / "recording.gif", Inches(2.0), Inches(1.3), width=Inches(9.0))

add_footer(sl)
add_slide_number(sl, 11)

# ── Slide 12: Cost & Performance ──
sl = prs.slides.add_slide(prs.slide_layouts[6])
set_bg(sl)
add_purple_accent(sl, Inches(0.5), Inches(0.5), height=Inches(0.45))
add_textbox(sl, Inches(0.85), Inches(0.45), Inches(10), Inches(0.6),
            "Cost & Performance Tradeoff", font_size=30, color=WHITE, bold=True)

add_image(sl, IMG / "perf_chart.png", Inches(1.5), Inches(1.3), width=Inches(10.0))

add_textbox(sl, Inches(1.0), Inches(6.2), Inches(11.5), Inches(0.5),
            "CNN models occupy the fast + low-cost corner. Diffusion models trade speed for perceptual quality.",
            font_size=14, color=GRAY_MID)
add_footer(sl)
add_slide_number(sl, 12)

# ── Slide 13: Recommendation ──
sl = prs.slides.add_slide(prs.slide_layouts[6])
set_bg(sl)
add_purple_accent(sl, Inches(0.5), Inches(0.5), height=Inches(0.45))
add_textbox(sl, Inches(0.85), Inches(0.45), Inches(10), Inches(0.6),
            "Recommendation", font_size=30, color=WHITE, bold=True)

# Left: main recommendation card with purple border
card = add_card(sl, Inches(0.8), Inches(1.3), Inches(5.6), Inches(5.0))
# Purple left border on card
add_purple_accent(sl, Inches(0.8), Inches(1.3), width=Inches(0.1), height=Inches(5.0))
tf = add_textbox(sl, Inches(1.2), Inches(1.5), Inches(5), Inches(0.5),
                 "For most production workflows:", font_size=16, color=GRAY_MID)
add_para(tf, "", font_size=6)
add_para(tf, "SEN2SRLite is the recommended default.", font_size=22, color=PURPLE_LIGHT, bold=True)
add_para(tf, "", font_size=6)
add_bullet(tf, "9 seconds per tile", font_size=16, color=GRAY_LIGHT)
add_bullet(tf, "Minimal GPU (0.44 GB)", font_size=16, color=GRAY_LIGHT)
add_bullet(tf, "4-band output (RGB + NIR)", font_size=16, color=GRAY_LIGHT)
add_bullet(tf, "Clean, reliable results", font_size=16, color=GRAY_LIGHT)

# Right: alternatives table
add_textbox(sl, Inches(7.0), Inches(1.4), Inches(5.5), Inches(0.4),
            "Alternatives by constraint:", font_size=16, color=GRAY_MID, bold=True)

alt_data = [
    ["Constraint", "Use"],
    ["No GPU available", "EvoLand (CPU/ONNX)"],
    ["Multiple dates available", "Satlas (8-image fusion)"],
    ["Highest visual quality", "DiffFuSR"],
    ["Only need 5m resolution", "L1BSR"],
]
tbl = sl.shapes.add_table(5, 2, Inches(7.0), Inches(2.0), Inches(5.5), Inches(3.5)).table
tbl.columns[0].width = Inches(3.0)
tbl.columns[1].width = Inches(2.5)
for r, row in enumerate(alt_data):
    for c, val in enumerate(row):
        cell = tbl.cell(r, c)
        cell.text = val
        for p in cell.text_frame.paragraphs:
            p.font.size = Pt(14)
            p.font.name = "Calibri"
            if r == 0:
                p.font.color.rgb = PURPLE_LIGHT
                p.font.bold = True
            else:
                p.font.color.rgb = GRAY_LIGHT
        cell.fill.solid()
        cell.fill.fore_color.rgb = BG_CARD if r % 2 == 1 else BG_DARK

add_footer(sl)
add_slide_number(sl, 13)

# ── Slide 14: What's Next ──
sl = prs.slides.add_slide(prs.slide_layouts[6])
set_bg(sl)
add_purple_accent(sl, Inches(0.5), Inches(0.5), height=Inches(0.45))
add_textbox(sl, Inches(0.85), Inches(0.45), Inches(10), Inches(0.6),
            "What's Next", font_size=30, color=WHITE, bold=True)

steps = [
    ("01", "Pilot deployment", "on a production area of interest"),
    ("02", "Quantitative validation", "against commercial VHR reference imagery (PSNR, SSIM)"),
    ("03", "Scaling study", "processing time for national/regional coverage"),
    ("04", "Integration", "into existing data pipelines"),
]

for i, (num, title, desc) in enumerate(steps):
    y = Inches(1.5 + i * 1.3)
    add_card(sl, Inches(1.0), y, Inches(11.0), Inches(1.0))
    add_textbox(sl, Inches(1.3), y + Inches(0.15), Inches(0.6), Inches(0.5),
                num, font_size=20, color=PURPLE, bold=True)
    add_textbox(sl, Inches(2.2), y + Inches(0.1), Inches(3.5), Inches(0.4),
                title, font_size=18, color=WHITE, bold=True)
    add_textbox(sl, Inches(2.2), y + Inches(0.5), Inches(9), Inches(0.4),
                desc, font_size=14, color=GRAY_MID)

add_card(sl, Inches(1.0), Inches(6.0), Inches(11.0), Inches(0.6))
add_purple_accent(sl, Inches(1.0), Inches(6.0), width=Inches(0.1), height=Inches(0.6))
add_textbox(sl, Inches(1.4), Inches(6.05), Inches(10), Inches(0.5),
            "Ready to discuss a pilot? Let's identify a suitable AOI and validation dataset.",
            font_size=14, color=PURPLE_LIGHT)

add_footer(sl)
add_slide_number(sl, 14)

# ── Slide 15: Thank You ──
sl = prs.slides.add_slide(prs.slide_layouts[6])
set_bg(sl)
add_textbox(sl, Inches(1), Inches(2.8), Inches(11.3), Inches(1.0),
            "Thank You", font_size=44, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
add_textbox(sl, Inches(1), Inches(4.2), Inches(11.3), Inches(0.5),
            "Aman Bagrecha", font_size=20, color=GRAY_MID, align=PP_ALIGN.CENTER)
add_footer(sl)

# ── Save ──
out = Path("slides/Sentinel2_SR_TecSolution_final.pptx")
prs.save(str(out))
print(f"Saved: {out} ({out.stat().st_size / 1024 / 1024:.1f} MB)")
