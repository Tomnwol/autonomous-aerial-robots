"""Score the network on freshly drawn images.

The weights are left unchanged. Each image already has the size the
network expects, so nothing is resized here. The failure preview is
rewritten at the end.

  python3 vision/evaluation/evaluate_generated_images.py
  python3 vision/evaluation/evaluate_generated_images.py -n 50
"""

import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import preview_failures
from image_generation import CLASSES, LOCATED, draw_sample
from model import detect, load_weights


def main(n_images):
    weights = load_weights()
    rng = np.random.default_rng(1)
    found = 0
    center_error = []
    for _ in range(n_images):
        image, target = draw_sample(rng)
        name, x, y = detect(image, weights)
        expected = CLASSES[int(target[0])]
        if name == expected:
            found += 1
        if expected in LOCATED and name == expected:
            center_error.append(abs(x - target[1]) + abs(y - target[2]))
    print(f"right class: {found}/{n_images}")
    if center_error:
        print(f"erreur moyenne du centre (en fraction d'image) : {np.mean(center_error):.3f}")
    preview_failures.main()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Score the network on generated images")
    parser.add_argument("-n", "--n_images", default=200, type=int, help="Number of images to draw")
    main(parser.parse_args().n_images)
