"""Training.

Reads images from image_generation, compares the network output with the
target, and updates the weights. The weights are saved to vision/weights/cross_net_weights.pt.

  python3 vision/train.py
"""

import copy

import numpy as np
import torch
from torch import nn

from image_generation import CLASSES, LOCATED, make_batch
from model import WEIGHTS, CrossNet

# Passes over a fresh set of images. Raise this when a new class is still unstable.
EPOCHS = 200
# Images drawn for one epoch. Each epoch is a new draw, not a saved album.
IMAGES_PER_EPOCH = 2048
# Images used for one weight update
BATCH_SIZE = 64
# Adam step size. Lower it if the error jumps from one epoch to the next.
LEARNING_RATE = 0.0005
# none, bar, cross. A room or a bar called a cross costs more than a missed cross.
CLASS_WEIGHT = (1.5, 1.8, 1.0)


def _batch(images, targets):
    return (
        torch.from_numpy(images).unsqueeze(1),
        torch.from_numpy(targets),
    )


def _has_center(true_class):
    ids = torch.tensor([CLASSES.index(name) for name in LOCATED], device=true_class.device)
    return torch.isin(true_class, ids)


def _scores(network, images, targets):
    logits = network(images)
    true_class = targets[:, 0].long()
    predicted = logits[:, : len(CLASSES)].argmax(dim=1)
    class_error = predicted.ne(true_class).float().mean()
    marked = _has_center(true_class)
    if not bool(marked.any()):
        return class_error.item(), 0.0
    center = torch.sigmoid(logits[marked, len(CLASSES) :])
    center_error = (center - targets[marked, 1:]).abs().mean()
    return class_error.item(), center_error.item()


def _loss(network, images, targets):
    logits = network(images)
    true_class = targets[:, 0].long()
    class_weight = torch.tensor(CLASS_WEIGHT, dtype=logits.dtype, device=logits.device)
    class_loss = nn.functional.cross_entropy(logits[:, : len(CLASSES)], true_class, weight=class_weight)
    marked = _has_center(true_class)
    if not bool(marked.any()):
        return class_loss
    center = torch.sigmoid(logits[marked, len(CLASSES) :])
    center_loss = (center - targets[marked, 1:]).pow(2).mean()
    return class_loss + center_loss


def train(epochs=EPOCHS, batch=BATCH_SIZE, seed=0):
    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)
    network = CrossNet()
    optimizer = torch.optim.Adam(network.parameters(), lr=LEARNING_RATE)
    test_images, test_targets = _batch(*make_batch(rng, 400))
    best_epoch = 0
    best_key = None
    best_state = None
    for epoch in range(epochs):
        network.train()
        images, targets = _batch(*make_batch(rng, IMAGES_PER_EPOCH))
        order = torch.randperm(images.shape[0])
        for start in range(0, images.shape[0], batch):
            index = order[start : start + batch]
            loss = _loss(network, images[index], targets[index])
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()
        network.eval()
        with torch.no_grad():
            presence_error, center_error = _scores(network, test_images, test_targets)
        print(
            f"epoch {epoch + 1:02d}  "
            f"class error {presence_error:.1%}  "
            f"center error {center_error:.3f}"
        )
        key = (presence_error, center_error)
        if best_key is None or key < best_key:
            best_key = key
            best_epoch = epoch + 1
            best_state = copy.deepcopy(network.state_dict())
    network.load_state_dict(best_state)
    WEIGHTS.parent.mkdir(parents=True, exist_ok=True)
    torch.save(best_state, WEIGHTS)
    print(
        f"meilleur modèle : epoch {best_epoch:02d}  "
        f"class error {best_key[0]:.1%}  "
        f"center error {best_key[1]:.3f}"
    )
    print(f"weights saved to {WEIGHTS}")
    return network


if __name__ == "__main__":
    train()
