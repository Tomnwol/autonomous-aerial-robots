"""Score one PNG.

The file can be a camera frame (about 324x244). classify() reduces it to the
48x64 frame the network was trained on. The weights are left unchanged.

  python3 vision/evaluation/evaluate_png.py photo.png
"""

import argparse
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from image_generation import HEIGHT, WIDTH
from model import classify, load_weights


def main(path):
    image = np.asarray(Image.open(path))
    height, width = image.shape[:2]
    print(f"{path.name}: {width}x{height} reduced to {WIDTH}x{HEIGHT}")
    name, confidence, x, y = classify(image, load_weights())
    print(f"{name}  {confidence:.2%}  center x={x:.3f}  y={y:.3f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Score one PNG with the trained network")
    parser.add_argument("png", type=Path, help="PNG to score, for example a camera frame")
    main(parser.parse_args().png)
