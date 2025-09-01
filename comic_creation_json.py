from pathlib import Path
import random
import json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import insightface

# Import your bubble-drawing utilities
from speech_bubbles import draw_speech_bubble


# -------------------------
# Helpers
# -------------------------

def load_captions(caption_file):
    with open(caption_file, "r", encoding="utf-8") as f:
        return json.load(f)


def categorize_age(age):
    """Map numeric age to category."""
    if age < 3:
        return "infant"
    elif age < 13:
        return "child"
    elif age < 20:
        return "teen"
    elif age < 35:
        return "young_adult"
    elif age < 50:
        return "adult"
    elif age < 65:
        return "middle_aged"
    else:
        return "senior"


def get_caption_for_face(face, captions):
    """Detect gender+age and pick caption accordingly."""
    breakpoint()
    try:
        age = int(face.age)
        gender = "male" if face.gender == 1 else "female"  # 0=female, 1=male
        age_group = categorize_age(age)

        if gender in captions and age_group in captions[gender]:
            return random.choice(captions[gender][age_group])
    except Exception as e:
        print("InsightFace error:", e)

    # fallback
    return random.choice(["Hmm...", "Okay", "Right!", "Sure!"])


def process_images(input_dir, output_dir, caption_file, font_path="arial.ttf", style="speech"):
    input_dir = Path(input_dir)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    captions = load_captions(caption_file)
    font = ImageFont.truetype(font_path, 24)

    # Load InsightFace model
    app = insightface.app.FaceAnalysis(providers=['CPUExecutionProvider'])
    app.prepare(ctx_id=0, det_size=(640, 640))
    imgs = list(input_dir.glob("*.jpg")) + list(input_dir.glob("*.png")) + list(input_dir.glob("*.jpeg"))


    for img_path in imgs:
        print(f"Processing {img_path.name} ...")

        pil_img = Image.open(img_path).convert("RGB")
        img_np = np.array(pil_img)

        # Detect faces
        faces = app.get(img_np)
        if not faces:
            print(f"No faces found in {img_path.name}")
            continue

        draw = ImageDraw.Draw(pil_img)
        img_w, img_h = pil_img.size
        
        for face in faces:
            # face.bbox → [x1, y1, x2, y2]
            x1, y1, x2, y2 = [int(v) for v in face.bbox]
            face_box = (y1, x2, y2, x1)  # convert to (top, right, bottom, left)
            # caption = f'{face.age} year old {("male" if face.gender == 1 else "female")}'
            caption = f'{face.age} year old {("male" if face.gender == 1 else "female")}'
            # caption = get_caption_for_face(face, captions)
            if len(caption) < 1 or "@@" in caption:
                continue
            draw_speech_bubble(draw, face_box, caption, font, img_w, img_h, style=style)

        out_fp = output_dir / img_path.name
        pil_img.save(out_fp)
        print(f"Saved {out_fp}")


# -------------------------
# Entrypoint
# -------------------------

if __name__ == "__main__":
    process_images(
        # input_dir=r"\\LAPTOP-KLC6TGKM\Hailuio\gemni_downloads",
        input_dir=r"C:\Heaven\Haven\brothel\sasur ji ki suhagraat me maine hissa liya BhartiyeNari",
        output_dir=r"D:\paradise\stuff\new\captioned_comics",
        caption_file="captions2.json",
        font_path="arial.ttf",
        style="speech"
    )
