"""Preview of images the network gets wrong.

Draws fresh images, keeps up to eight mistakes, and writes
vision/images/failure_preview.png. A second file,
vision/images/false_cross_preview.png, keeps eight images where the
network says cross above 90% and the true class is something else.
Under each image, a small frame shows the guessed class, how sure the
network was, and the true class.

  python3 vision/evaluation/preview_failures.py

Also called at the end of evaluate_generated_images.py.
"""

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from image_generation import CLASSES, HEIGHT, WIDTH, draw_sample
from model import classify, load_weights

PREVIEW = Path(__file__).resolve().parent.parent / "images" / "failure_preview.png"
FALSE_CROSS = Path(__file__).resolve().parent.parent / "images" / "false_cross_preview.png"
LIMIT = 8
SCAN = 4000
FALSE_CROSS_SCAN = 8000
FALSE_CROSS_CONFIDENCE = 0.90
SCALE = 4
GAP = 6
CAPTION = 46
FONT_PATH = "/usr/share/fonts/google-carlito-fonts/Carlito-Regular.ttf"


def collect_failures(weights, limit=LIMIT, scan=SCAN, seed=1):
    rng = np.random.default_rng(seed)
    failures = []
    for seen in range(1, scan + 1):
        image, target = draw_sample(rng)
        name, confidence, _x, _y = classify(image, weights)
        expected = CLASSES[int(target[0])]
        if name != expected:
            failures.append((image, name, confidence, expected))
            if len(failures) == limit:
                return failures, seen
    return failures, scan


def collect_false_crosses(weights, limit=LIMIT, scan=FALSE_CROSS_SCAN, seed=2):
    """Cross guessed above 90% when the true class is not cross."""
    rng = np.random.default_rng(seed)
    caught = []
    for seen in range(1, scan + 1):
        image, target = draw_sample(rng)
        name, confidence, _x, _y = classify(image, weights)
        expected = CLASSES[int(target[0])]
        if name == "cross" and expected != "cross" and confidence > FALSE_CROSS_CONFIDENCE:
            caught.append((image, name, confidence, expected))
            if len(caught) == limit:
                return caught, seen
    return caught, scan


def _font(size):
    if Path(FONT_PATH).is_file():
        return ImageFont.truetype(FONT_PATH, size)
    return ImageFont.load_default()


def save_preview(failures, path=PREVIEW):
    columns = 4
    rows = 2
    cell_w = WIDTH * SCALE
    cell_h = HEIGHT * SCALE + CAPTION
    canvas_w = columns * cell_w + (columns - 1) * GAP
    canvas_h = rows * cell_h + (rows - 1) * GAP
    canvas = Image.new("RGB", (canvas_w, canvas_h), (38, 38, 38))
    draw = ImageDraw.Draw(canvas)
    font = _font(16)
    for index in range(LIMIT):
        row, column = divmod(index, columns)
        x = column * (cell_w + GAP)
        y = row * (cell_h + GAP)
        if index >= len(failures):
            continue
        image, guessed, confidence, expected = failures[index]
        gray = np.clip(np.repeat(np.repeat(image, SCALE, axis=0), SCALE, axis=1) * 255, 0, 255).astype(np.uint8)
        picture = Image.fromarray(gray, mode="L").convert("RGB")
        canvas.paste(picture, (x, y))
        top = y + HEIGHT * SCALE
        draw.rectangle((x, top, x + cell_w - 1, y + cell_h - 1), fill=(20, 20, 20), outline=(180, 60, 60))
        draw.text((x + 6, top + 2), f"deviné {guessed}  {confidence:.0%}", fill=(240, 240, 240), font=font)
        draw.text((x + 6, top + 22), f"vrai {expected}", fill=(240, 240, 240), font=font)
    path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(path)
    print(f"aperçu écrit dans {path}")


def main():
    weights = load_weights()
    failures, seen = collect_failures(weights)
    print(f"{len(failures)} échec(s) sur {seen} images")
    if failures:
        save_preview(failures)
    else:
        print(f"aucun échec dans ces {seen} images, pas d'aperçu")
    false_crosses, scanned = collect_false_crosses(weights)
    print(f"{len(false_crosses)} faux cross au-dessus de {FALSE_CROSS_CONFIDENCE:.0%} sur {scanned} images")
    if false_crosses:
        save_preview(false_crosses, FALSE_CROSS)
    else:
        print(f"aucun faux cross au-dessus de {FALSE_CROSS_CONFIDENCE:.0%} dans ces {scanned} images")


if __name__ == "__main__":
    main()
