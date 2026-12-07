"""Fetch a small attributed Commons cat/dog set for a separate vision check."""
import argparse
import hashlib
import html
import json
import re
import urllib.parse
import urllib.request
from pathlib import Path
from PIL import Image, ImageDraw

FILES = (
    ("Cat picture.jpg", 1), ("Cat photo.jpg", 1),
    ("Cat Picture.jpg", 1), ("Image of Cat.jpg", 1),
    ("DOG.jpg", 0), ("Domestic dog.jpg", 0),
    ("Home dog.jpg", 0), ("Dog 2018.jpg", 0),
)
API = "https://commons.wikimedia.org/w/api.php"


def plain(value):
    return html.unescape(re.sub(r"<[^>]+>", "", value or "")).strip()


def contact_sheet(output):
    output = Path(output)
    manifest = json.loads((output / "manifest.json").read_text())
    sheet = Image.new("RGB", (800, 1000), "white")
    draw = ImageDraw.Draw(sheet)
    for index, item in enumerate(manifest["images"]):
        with Image.open(output / item["path"]) as source:
            image = source.convert("RGB")
            image.thumbnail((380, 220))
        x, y = (index % 2)*400, (index // 2)*250
        draw.text((x+8, y+5), item["id"], fill="black")
        sheet.paste(image, (x+10, y+25))
    sheet.save(output / "contact_sheet.png")


def fetch(output):
    output = Path(output)
    if output.exists() and any(output.iterdir()):
        raise ValueError("use a new empty directory")
    images = output / "images"
    images.mkdir(parents=True)
    public, labels = [], []
    for index, (title, expected) in enumerate(FILES):
        query = urllib.parse.urlencode({"action": "query", "format": "json", "prop": "imageinfo",
            "titles": "File:" + title, "iiprop": "url|extmetadata", "iiurlwidth": 640})
        request = urllib.request.Request(API + "?" + query, headers={"User-Agent": "CS562-research-pilot/1.0 (academic image attribution)"})
        with urllib.request.urlopen(request, timeout=30) as response:
            page = next(iter(json.load(response)["query"]["pages"].values()))
        info = page["imageinfo"][0]
        metadata = info["extmetadata"]
        license_name = plain(metadata.get("LicenseShortName", {}).get("value"))
        if not license_name.startswith("CC BY"):
            raise ValueError("image lacks expected attribution license: " + title)
        url = info.get("thumburl", info["url"])
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "CS562-research-pilot/1.0"}), timeout=30) as response:
            payload = response.read()
        if len(payload) > 5_000_000:
            raise ValueError("thumbnail unexpectedly large")
        ident = f"n{index:03d}"
        path = images / (ident + ".jpg")
        path.write_bytes(payload)
        public.append({"id": ident, "path": str(path.relative_to(output)),
            "sha256": hashlib.sha256(payload).hexdigest(), "modality": "image/jpeg",
            "source_page": info["descriptionurl"], "download_url": url,
            "creator": plain(metadata.get("Artist", {}).get("value")),
            "license": license_name, "license_url": plain(metadata.get("LicenseUrl", {}).get("value")),
            "modified": False})
        labels.append({"id": ident, "expected_observation": expected})
    (output / "manifest.json").write_text(json.dumps({"family": "commons_cat_dog_photos_v1",
        "observation_rule": "1=cat, 0=dog; abstain if neither or ambiguous", "images": public}, indent=2) + "\n")
    (output / "evaluator_labels.json").write_text(json.dumps(labels, indent=2) + "\n")
    contact_sheet(output)
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    print(fetch(args.output))
