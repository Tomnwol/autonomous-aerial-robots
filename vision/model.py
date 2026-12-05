"""The network, without training.

Two convolutions, then one layer. Its first outputs are the class scores
from CLASSES. The last two are the center of the mark. Add a class in
image_generation and this layer grows to match.
"""

from pathlib import Path

import numpy as np
import torch
from torch import nn

from image_generation import CLASSES, HEIGHT, WIDTH

WEIGHTS = Path(__file__).resolve().parent / "weights" / "cross_net_weights.pt"


class CrossNet(nn.Module):
    def __init__(self):
        super().__init__()
        self.features = nn.Sequential(
            nn.Conv2d(1, 16, kernel_size=5),
            nn.ReLU(),
            nn.MaxPool2d(2),
            nn.Conv2d(16, 32, kernel_size=3),
            nn.ReLU(),
        )
        with torch.no_grad():
            flat = self.features(torch.zeros(1, 1, HEIGHT, WIDTH)).flatten(1).shape[1]
        # Class scores, then x and y.
        self.classifier = nn.Linear(flat, len(CLASSES) + 2)

    def forward(self, images):
        flat = self.features(images).flatten(1)
        return self.classifier(flat)


def load_weights():
    if not WEIGHTS.is_file():
        raise SystemExit("Missing weights. Train first: python3 vision/train.py")
    network = CrossNet()
    network.load_state_dict(torch.load(WEIGHTS, map_location="cpu", weights_only=True))
    network.eval()
    return network


def _resize(image):
    if image.ndim == 3 and image.shape[2] == 4:
        image = image[:, :, :3]
    if image.ndim == 3:
        image = image.mean(axis=2)
    image = image.astype(np.float32)
    if image.max() > 1.5:
        image = image / 255.0
    ys = np.linspace(0, image.shape[0] - 1, HEIGHT).astype(np.int32)
    xs = np.linspace(0, image.shape[1] - 1, WIDTH).astype(np.int32)
    return image[ys][:, xs]


def classify(image, weights=None):
    """2D image in, (class name, confidence, x, y) out.

    confidence is the probability of the guessed class, between 0 and 1.
    x and y are in [0, 1].
    """
    if weights is None:
        weights = load_weights()
    sample = torch.from_numpy(_resize(np.asarray(image, dtype=np.float32)))
    with torch.no_grad():
        logits = weights(sample[None, None, :, :])[0]
    scores = torch.softmax(logits[: len(CLASSES)], dim=0)
    class_id = int(scores.argmax())
    center = torch.sigmoid(logits[len(CLASSES) :])
    return CLASSES[class_id], float(scores[class_id]), float(center[0]), float(center[1])


def detect(image, weights=None):
    """2D image in, (class name, x, y) out. x and y are in [0, 1]."""
    name, _confidence, x, y = classify(image, weights)
    return name, x, y
