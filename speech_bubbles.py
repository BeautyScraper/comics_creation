import json
import random
from PIL import Image, ImageDraw, ImageFont
import textwrap
from pathlib import Path

# ------------------ Text Utilities ------------------
def wrap_text(text, font, width=25):
    """Wrap text into lines that fit a certain number of characters."""
    words = text.split()
    lines = []
    line = ""
    for word in words:
        test_line = f"{line} {word}".strip()
        if len(test_line) > width:
            lines.append(line)
            line = word
        else:
            line = test_line
    if line:
        lines.append(line)
    return lines

def measure_text(lines, font):
    """Measure wrapped text dimensions."""
    line_heights = [font.getbbox(line)[3] - font.getbbox(line)[1] for line in lines]
    line_height = max(line_heights) if line_heights else 0
    text_height = line_height * len(lines)
    text_width = max([font.getbbox(line)[2] - font.getbbox(line)[0] for line in lines]) if lines else 0
    return text_width, text_height, line_height

# ------------------ Bubble Helpers ------------------
def draw_text_in_bubble(draw, lines, font, bx, by, padding_x, padding_y, line_height):
    """Draw text inside the bubble box."""
    for j, line in enumerate(lines):
        text_x = bx + padding_x
        text_y = by + padding_y + j * line_height
        draw.text((text_x, text_y), line, font=font, fill="black")

def draw_tail(draw, bubble_position, bx, by, bubble_w, bubble_h, face_box, tail_width=14, tail_height=10):
    """Draw the speech bubble tail pointing towards the face."""
    top, right, bottom, left = face_box
    face_center_x = left + (right - left)//2
    face_center_y = top + (bottom - top)//2

    if bubble_position == "above":
        base_y = by + bubble_h
        base_x = max(bx + 15, min(bx + bubble_w - 15, face_center_x))
        tail = [
            (base_x - tail_width//2, base_y),
            (base_x + tail_width//2, base_y),
            (face_center_x, top)
        ]
    elif bubble_position == "left":
        base_x = bx + bubble_w
        base_y = max(by + 15, min(by + bubble_h - 15, face_center_y))
        tail = [
            (base_x, base_y - tail_height//2),
            (base_x, base_y + tail_height//2),
            (left, face_center_y)
        ]
    else:  # right
        base_x = bx
        base_y = max(by + 15, min(by + bubble_h - 15, face_center_y))
        tail = [
            (base_x, base_y - tail_height//2),
            (base_x, base_y + tail_height//2),
            (right, face_center_y)
        ]
    draw.polygon(tail, fill="white", outline="black")

def draw_speech_style(draw, bx, by, bubble_w, bubble_h, style):
    """Draw bubble shape depending on style."""
    if style == "speech":
        draw.rounded_rectangle([bx, by, bx + bubble_w, by + bubble_h],
                               fill="white", outline="black", width=3, radius=20)
    elif style == "thought":
        # Big rounded rectangle
        draw.rounded_rectangle([bx, by, bx + bubble_w, by + bubble_h],
                               fill="white", outline="black", width=3, radius=40)
        # Small trailing circles (like comic thought bubbles)
        for i in range(3):
            r = 10 - i * 2
            offset_x = bubble_w // 2 + (i * 15)
            offset_y = bubble_h + (i * 15)
            draw.ellipse([bx + offset_x - r, by + offset_y - r,
                          bx + offset_x + r, by + offset_y + r],
                         fill="white", outline="black")

# ------------------ Main Function ------------------
def draw_speech_bubble(draw, face_box, caption, font, img_w, img_h, style="speech"):
    top, right, bottom, left = face_box

    # Wrap caption
    lines = wrap_text(caption, font, width=25)
    text_width, text_height, line_height = measure_text(lines, font)

    # Bubble size
    padding_x = 20
    padding_y = 15
    bubble_w = text_width + 2 * padding_x
    bubble_h = text_height + 2 * padding_y

    face_center_x = left + (right - left)//2
    face_center_y = top + (bottom - top)//2

    # Decide placement
    if top - bubble_h - 30 > 10:  
        bx = face_center_x - bubble_w//2 + random.choice([-1, 1]) * random.randint(20, 60)
        bx = max(10, min(img_w - bubble_w - 10, bx))
        by = top - bubble_h - 30
        bubble_position = "above"
    else:
        side = random.choice(["left", "right"])
        if side == "left":
            bx = max(10, left - bubble_w - 30)
        else:
            bx = min(img_w - bubble_w - 10, right + 30)
        by = max(10, min(img_h - bubble_h - 10, face_center_y - bubble_h//2))
        bubble_position = side

    # Avoid overlap with face
    if not (bx + bubble_w < left or bx > right or by + bubble_h < top or by > bottom):
        if bubble_position == "left":
            bx = max(10, left - bubble_w - 40)
        elif bubble_position == "right":
            bx = min(img_w - bubble_w - 10, right + 40)
        else:
            by = max(10, top - bubble_h - 40)

    # Draw bubble
    draw_speech_style(draw, bx, by, bubble_w, bubble_h, style)

    # Draw tail (only for speech style, not thought)
    if style == "speech":
        draw_tail(draw, bubble_position, bx, by, bubble_w, bubble_h, face_box)

    # Draw text
    draw_text_in_bubble(draw, lines, font, bx, by, padding_x, padding_y, line_height)
