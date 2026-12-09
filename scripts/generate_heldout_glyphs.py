"""Create held-out font-rendered 0/1 images; labels are evaluator-only."""
import argparse
import hashlib
import json
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

SEED = 20261207


def generate(output, count=20, seed=SEED):
    if count < 2:
        raise ValueError("need at least two images")
    output = Path(output)
    if output.exists() and any(output.iterdir()):
        raise ValueError("use a new empty directory")
    images = output / "images"
    images.mkdir(parents=True)
    rng = random.Random(seed)
    values = [0, 1] * (count // 2) + ([rng.randrange(2)] if count % 2 else [])
    rng.shuffle(values)
    font = ImageFont.load_default(size=118)
    public, evaluator = [], []
    thumbnails = []
    for index, value in enumerate(values):
        ident = f"h{index:03d}"
        background = (rng.randrange(210, 250), rng.randrange(210, 250), rng.randrange(210, 250))
        ink = (rng.randrange(0, 50), rng.randrange(0, 50), rng.randrange(0, 50))
        canvas = Image.new("RGB", (280, 210), background)
        draw = ImageDraw.Draw(canvas)
        for _ in range(35):
            x, y = rng.randrange(280), rng.randrange(210)
            draw.point((x, y), fill=tuple(max(0, c-rng.randrange(0, 25)) for c in background))
        text = str(value)
        bbox = draw.textbbox((0, 0), text, font=font)
        x = (280-(bbox[2]-bbox[0]))//2 - bbox[0] + rng.randrange(-9, 10)
        y = (210-(bbox[3]-bbox[1]))//2 - bbox[1] + rng.randrange(-9, 10)
        draw.text((x, y), text, font=font, fill=ink, stroke_width=rng.randrange(0, 3))
        angle = rng.choice((-12, -7, 0, 7, 12))
        canvas = canvas.rotate(angle, resample=Image.Resampling.BICUBIC, fillcolor=background)
        path = images / (ident + ".png")
        canvas.save(path)
        payload = path.read_bytes()
        public.append({"id": ident, "path": str(path.relative_to(output)),
                       "sha256": hashlib.sha256(payload).hexdigest(), "modality": "image/png"})
        evaluator.append({"id": ident, "expected_observation": value})
        thumbnails.append(canvas)
    sheet = Image.new("RGB", (280*5, 240*((count+4)//5)), "white")
    label = ImageDraw.Draw(sheet)
    for index, image in enumerate(thumbnails):
        x, y = (index%5)*280, (index//5)*240
        sheet.paste(image, (x, y+30))
        label.text((x+8, y+5), public[index]["id"], fill="black")
    sheet.save(output / "contact_sheet.png")
    (output / "manifest.json").write_text(json.dumps({"seed": seed, "family": "heldout_font_v1",
        "count": count, "images": public}, indent=2) + "\n")
    (output / "evaluator_labels.json").write_text(json.dumps(evaluator, indent=2) + "\n")
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True)
    parser.add_argument("--count", type=int, default=20)
    args = parser.parse_args()
    print(generate(args.output, args.count))
