import json
import random
from deepface import DeepFace
from PIL import Image, ImageDraw, ImageFont
import textwrap
from pathlib import Path
import random, math
from PIL import ImageDraw
import random
from PIL import ImageDraw

# ----------------------------
# Helpers
# ----------------------------

def overlaps_face(bx, by, bw, bh, face_box):
    t, r, b, l = face_box
    return not (bx + bw < l or bx > r or by + bh < t or by > b)

def place_bubble(face_box, bubble_w, bubble_h, img_w, img_h):
    """Finds best bubble placement (above if possible, else left/right)"""
    top, right, bottom, left = face_box
    face_center_x = left + (right - left)//2
    face_center_y = top + (bottom - top)//2

    if top - bubble_h - 30 > 10:
        # Place above with slight randomness
        bx = face_center_x - bubble_w//2 + random.choice([-1, 1]) * random.randint(20, 60)
        bx = max(10, min(img_w - bubble_w - 10, bx))
        by = top - bubble_h - 30
        pos = "above"
    else:
        side = random.choice(["left", "right"])
        if side == "left":
            bx = max(10, left - bubble_w - 30)
        else:
            bx = min(img_w - bubble_w - 10, right + 30)
        by = max(10, min(img_h - bubble_h - 10, face_center_y - bubble_h//2))
        pos = side
    return bx, by, pos


# ----------------------------
# Bubble styles
# ----------------------------

def draw_speech_style(draw, bx, by, bubble_w, bubble_h, face_box, pos, font, lines, padding_x, padding_y, line_height):
    # Rounded rectangle
    draw.rounded_rectangle([bx, by, bx + bubble_w, by + bubble_h],
                           fill="white", outline="black", width=3, radius=20)

    # Tail
    top, right, bottom, left = face_box
    face_center_x = left + (right - left)//2
    face_center_y = top + (bottom - top)//2

    tail_w, tail_h = 14, 10
    if pos == "above":
        base_y = by + bubble_h
        base_x = max(bx + 15, min(bx + bubble_w - 15, face_center_x))
        tail = [(base_x - tail_w//2, base_y),
                (base_x + tail_w//2, base_y),
                (face_center_x, top)]
    elif pos == "left":
        base_x, base_y = bx + bubble_w, face_center_y
        tail = [(base_x, base_y - tail_h),
                (base_x, base_y + tail_h),
                (left, face_center_y)]
    else:  # right
        base_x, base_y = bx, face_center_y
        tail = [(base_x, base_y - tail_h),
                (base_x, base_y + tail_h),
                (right, face_center_y)]

    draw.polygon(tail, fill="white", outline="black")

    # Text
    for j, line in enumerate(lines):
        draw.text((bx + padding_x, by + padding_y + j * line_height),
                  line, font=font, fill="black")


def draw_thought_style(draw, bx, by, bubble_w, bubble_h, face_box, pos, font, lines, padding_x, padding_y, line_height):
    # Cloud-like main bubble (big overlapping circles)
    radius = 20
    for x in range(bx, bx + bubble_w, radius*2):
        for y in [by, by + bubble_h - radius]:
            draw.ellipse([x, y, x + radius*2, y + radius*2], fill="white", outline="black")
    for y in range(by, by + bubble_h, radius*2):
        for x in [bx, bx + bubble_w - radius]:
            draw.ellipse([x, y, x + radius*2, y + radius*2], fill="white", outline="black")

    # Fill center rectangle
    draw.rectangle([bx+radius, by+radius, bx + bubble_w - radius, by + bubble_h - radius],
                   fill="white", outline="black")

    # Trailing circles toward face
    top, right, bottom, left = face_box
    face_center_x = (left + right)//2
    face_center_y = (top + bottom)//2
    bubble_center_x = bx + bubble_w//2
    bubble_center_y = by + bubble_h//2

    dx = (face_center_x - bubble_center_x) / 4
    dy = (face_center_y - bubble_center_y) / 4

    for i, r in enumerate([12, 8, 5]):
        cx = bubble_center_x + dx*(i+1)
        cy = bubble_center_y + dy*(i+1)
        draw.ellipse([cx-r, cy-r, cx+r, cy+r], fill="white", outline="black")

    # Text
    for j, line in enumerate(lines):
        draw.text((bx + padding_x, by + padding_y + j * line_height),
                  line, font=font, fill="black")


# ----------------------------
# Main
# ----------------------------

def draw_speech_bubble(draw, face_box, caption, font, img_w, img_h, style="speech"):
    top, right, bottom, left = face_box

    # Wrap + measure
    lines = wrap_text(caption, font, width=25)
    text_width, text_height, line_height = measure_text(lines, font)
    padding_x, padding_y = 20, 15

    bubble_w = text_width + 2*padding_x
    bubble_h = text_height + 2*padding_y

    bx, by, pos = place_bubble(face_box, bubble_w, bubble_h, img_w, img_h)

    # Call proper style
    if style == "speech":
        draw_speech_style(draw, bx, by, bubble_w, bubble_h, face_box, pos, font, lines, padding_x, padding_y, line_height)
    elif style == "thought":
        draw_thought_style(draw, bx, by, bubble_w, bubble_h, face_box, pos, font, lines, padding_x, padding_y, line_height)
