"""Synthetic dataset.

Each image is drawn by this program, with the expected answer beside it:
a class name from CLASSES, and the center of the mark. Add a name to
CLASSES to teach another shape. This is not the network.

  python3 vision/image_generation.py

writes vision/images/cross_train_preview.png
"""

import struct
import zlib
from pathlib import Path

import numpy as np
from PIL import Image

# Same 4:3 frame as the AI-deck (324x244), with enough pixels for a thin stroke.
HEIGHT = 48
WIDTH = 64
# "none" is an empty sheet or a blob. Append a name here and draw it in
# draw_sample to teach the network a new mark.
CLASSES = ("none", "bar", "cross")
# Classes whose (x, y) is the center of a real mark.
LOCATED = ("bar", "cross")
PREVIEW = Path(__file__).resolve().parent / "images" / "cross_train_preview.png"
PHOTO_DIR = Path(__file__).resolve().parent / "random_photos"
# Share of images whose paper is a real room photo. The mark, when there is
# one, is drawn on a light sheet so it stays visible.
PHOTO_CHANCE = 0.33


def _blur(image, radius):
    if radius <= 0:
        return image
    kernel = np.ones(radius * 2 + 1, dtype=np.float32)
    kernel /= kernel.sum()
    padded = np.pad(image, ((0, 0), (radius, radius)), mode="edge")
    horizontal = np.apply_along_axis(lambda row: np.convolve(row, kernel, mode="valid"), 1, padded)
    padded = np.pad(horizontal, ((radius, radius), (0, 0)), mode="edge")
    return np.apply_along_axis(lambda col: np.convolve(col, kernel, mode="valid"), 0, padded)


def _paint_bar(image, center, angle, length, thickness, ink, rng):
    """Paint a bar that keeps part of the paper noise.

    The edge fades over about one pixel. One end of the stroke can sink
    back toward the noisy paper. The fade does not repeat along the bar.
    """
    height, width = image.shape
    ys, xs = np.mgrid[0:height, 0:width]
    dx = xs - center[0]
    dy = ys - center[1]
    cosine = np.cos(angle)
    sine = np.sin(angle)
    along = cosine * dx + sine * dy
    across = -sine * dx + cosine * dy
    outside = np.maximum(np.abs(along) - length / 2, np.abs(across) - thickness / 2)
    edge = rng.uniform(0.8, 1.8)
    mask = np.clip(1.0 - outside / edge, 0.0, 1.0)
    # 0 at one end of the bar, 1 at the other. A random sign picks which end fades.
    signed = along * rng.choice([-1.0, 1.0])
    ramp = np.clip((signed / max(length, 1.0) + 0.5), 0.0, 1.0)
    fade = rng.uniform(0.25, 0.6)
    cover = mask * (1.0 - fade * ramp)
    image += (ink - image) * cover.astype(np.float32)
    image += rng.normal(0.0, 0.035, image.shape).astype(np.float32) * mask


def _paint_parallel_lines(image, angle, spacing, thickness, ink, rng):
    """One family of lines across the whole frame. Soft edges, not a diagram."""
    height, width = image.shape
    ys, xs = np.mgrid[0:height, 0:width]
    coord = np.cos(angle) * xs + np.sin(angle) * ys
    offset = np.mod(coord + rng.uniform(0, spacing), spacing)
    dist = np.minimum(offset, spacing - offset)
    mask = np.clip(1.0 - dist / (thickness / 2 + 0.8), 0.0, 1.0)
    image += (ink - image) * (mask * rng.uniform(0.7, 1.0)).astype(np.float32)


def _paint_floor(image, rng):
    """Plain paper, stripes, or a grid. The label stays the mark's class."""
    floor = rng.choice(["plain", "stripes", "grid"], p=[0.4, 0.3, 0.3])
    if floor == "plain":
        return
    ink = float(np.median(image)) - rng.uniform(0.12, 0.4)
    spacing = rng.uniform(6.0, 14.0)
    thickness = rng.uniform(0.8, 1.8)
    angle = rng.uniform(-0.6, 0.6)
    _paint_parallel_lines(image, angle, spacing, thickness, ink, rng)
    if floor == "grid":
        _paint_parallel_lines(
            image,
            angle + np.pi / 2,
            spacing * rng.uniform(0.85, 1.15),
            thickness,
            ink,
            rng,
        )


def _stroke_width(rng):
    """One pixel up to a thick bar. Half the strokes are the thin ones."""
    if rng.random() < 0.5:
        return float(rng.uniform(1.0, 2.2))
    return float(rng.uniform(0.08, 0.22) * min(HEIGHT, WIDTH))


def _photo_bank():
    if getattr(_photo_bank, "images", None) is None:
        images = []
        if PHOTO_DIR.is_dir():
            for path in sorted(PHOTO_DIR.glob("*.png")):
                image = np.asarray(Image.open(path).convert("L"), dtype=np.float32) / 255.0
                if image.ndim == 2 and min(image.shape) >= 48:
                    images.append(image)
        _photo_bank.images = images
    return _photo_bank.images


def _photo_view(image, rng):
    """A 4:3 window. A small window is the camera up close, the whole frame is far."""
    height, width = image.shape
    aspect = WIDTH / HEIGHT
    frac = float(rng.uniform(0.35, 1.0))
    crop_h = max(int(round(height * frac)), 8)
    crop_w = max(int(round(crop_h * aspect)), 8)
    if crop_w > width:
        crop_w = width
        crop_h = max(int(round(crop_w / aspect)), 8)
    if crop_h > height:
        crop_h = height
        crop_w = max(int(round(crop_h * aspect)), 8)
    crop_h = min(crop_h, height)
    crop_w = min(crop_w, width)
    y0 = int(rng.integers(0, height - crop_h + 1))
    x0 = int(rng.integers(0, width - crop_w + 1))
    crop = image[y0 : y0 + crop_h, x0 : x0 + crop_w]
    picture = Image.fromarray((np.clip(crop, 0, 1) * 255).astype(np.uint8), mode="L")
    picture = picture.resize((WIDTH, HEIGHT), Image.Resampling.BOX)
    return np.asarray(picture, dtype=np.float32) / 255.0


def _paint_sheet(image, center, half, rng):
    """A soft light patch with no straight edge, so it cannot complete a bar into a cross."""
    height, width = image.shape
    ys, xs = np.mgrid[0:height, 0:width]
    radius_x = max(half * float(rng.uniform(0.85, 1.15)), 1.0)
    radius_y = max(half * float(rng.uniform(0.85, 1.15)), 1.0)
    dist = np.hypot((xs - center[0]) / radius_x, (ys - center[1]) / radius_y)
    cover = np.clip(1.0 - dist, 0.0, 1.0).astype(np.float32) ** 2
    paper = rng.uniform(0.82, 1.0)
    image += (paper - image) * cover


def _project_floor_mark(rng):
    """A flat mark seen from above, or from an oblique camera.

    The mark is rotated freely on the floor. squash = 1 is a top-down view,
    so the arms stay perpendicular. A smaller squash shortens the depth
    axis: on screen the arms leave 90 degrees and one of them looks shorter.
    """
    theta = rng.uniform(0, np.pi)
    squash = rng.uniform(0.4, 1.0)

    def project(direction):
        horizontal = np.cos(direction)
        depth = np.sin(direction) * squash
        return float(np.arctan2(depth, horizontal)), float(np.hypot(horizontal, depth))

    return project(theta), project(theta + np.pi / 2)


def draw_sample(rng):
    """One image and its target (class index, x, y)."""
    bank = _photo_bank()
    use_photo = bool(bank) and rng.random() < PHOTO_CHANCE
    if use_photo:
        image = _photo_view(bank[int(rng.integers(len(bank)))], rng)
    else:
        paper = rng.uniform(0.72, 1.0)
        image = np.full((HEIGHT, WIDTH), paper, dtype=np.float32)
        image += rng.normal(0.0, 0.03, image.shape).astype(np.float32)
        _paint_floor(image, rng)
    # A real scene with no mark is the case the drone must refuse. Most photos stay empty.
    if use_photo and rng.random() < 0.6:
        kind = "empty"
    else:
        kind = rng.choice(["cross", "bar", "blob", "empty"], p=[0.4, 0.3, 0.15, 0.15])
    class_index = float(CLASSES.index("none"))
    x = 0.5
    y = 0.5
    ink = rng.uniform(0.0, 0.5)  # 0 is black, 1 is white

    if kind in ("cross", "bar"):
        x = rng.uniform(0.28, 0.72)
        y = rng.uniform(0.28, 0.72)
        center = (x * WIDTH, y * HEIGHT)
        (angle, scale), (other_angle, other_scale) = _project_floor_mark(rng)
        if use_photo:
            length = rng.uniform(0.28, 0.5) * min(HEIGHT, WIDTH)
        else:
            length = rng.uniform(0.45, 0.75) * min(HEIGHT, WIDTH)
        thickness = _stroke_width(rng)
        if use_photo:
            _paint_sheet(image, center, length / 2 + rng.uniform(3, 7), rng)
        _paint_bar(image, center, angle, length * scale, thickness, ink, rng)
        if kind == "cross":
            _paint_bar(
                image,
                center,
                other_angle,
                length * other_scale * rng.uniform(0.85, 1.0),
                thickness,
                ink,
                rng,
            )
        class_index = float(CLASSES.index(kind))
    elif kind == "blob":
        x = rng.uniform(0.3, 0.7)
        y = rng.uniform(0.3, 0.7)
        center = (x * WIDTH, y * HEIGHT)
        if use_photo:
            _paint_sheet(image, center, rng.uniform(8, 14), rng)
        _paint_bar(
            image,
            center,
            rng.uniform(0, np.pi),
            rng.uniform(3, 8),
            rng.uniform(3, 8),
            ink,
            rng,
        )

    dark = float((image < 0.45).mean())
    if dark > 0.03 and rng.random() < 0.7:
        image = _blur(image, 1)
    return np.clip(image, 0.0, 1.0), np.array([class_index, x, y], dtype=np.float32)


def make_batch(rng, count):
    images = np.empty((count, HEIGHT, WIDTH), dtype=np.float32)
    targets = np.empty((count, 3), dtype=np.float32)
    for index in range(count):
        images[index], targets[index] = draw_sample(rng)
    return images, targets


def _write_png(path, gray):
    height, width = gray.shape
    raw = b"".join(b"\x00" + gray[y].tobytes() for y in range(height))

    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    header = struct.pack(">IIBBBBB", width, height, 8, 0, 0, 0, 0)
    payload = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b"")
    path.write_bytes(payload)


def save_preview(path=PREVIEW, seed=7):
    """Huit images agrandies, pour regarder le jeu de données."""
    rng = np.random.default_rng(seed)
    cells = [draw_sample(rng)[0] for _ in range(8)]
    scale = 4
    gap = 4
    height, width = cells[0].shape
    canvas = np.full((2 * height * scale + gap, 4 * width * scale + 3 * gap), 0.15, dtype=np.float32)
    for index, image in enumerate(cells):
        big = np.repeat(np.repeat(image, scale, axis=0), scale, axis=1)
        row, column = divmod(index, 4)
        y = row * (height * scale + gap)
        x = column * (width * scale + gap)
        canvas[y : y + height * scale, x : x + width * scale] = big
    path.parent.mkdir(parents=True, exist_ok=True)
    _write_png(path, np.clip(canvas * 255, 0, 255).astype(np.uint8))
    print(f"aperçu écrit dans {path}")


if __name__ == "__main__":
    save_preview()
