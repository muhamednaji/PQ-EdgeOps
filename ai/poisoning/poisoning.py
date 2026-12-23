"""Pure helpers for the label-flipping experiment (no torch needed, so they are unit-tested in CI)."""
import csv
import os
import random

FIELDS = ["poisoned_labels_pct", "flipped_train_images",
          "test_acc_last_epoch_pct", "test_acc_best_epoch_pct"]


def flip_labels(labels, rate, seed):
    """Flip exactly round(len(labels) * rate) labels to a random WRONG class.

    Returns (new_labels, n_flipped). The input list is not modified.
    """
    classes = sorted(set(labels))
    if rate <= 0 or len(classes) < 2:
        return list(labels), 0
    rng = random.Random(seed)
    n_flip = int(round(len(labels) * rate))
    chosen = rng.sample(range(len(labels)), n_flip)
    poisoned = list(labels)
    for i in chosen:
        poisoned[i] = rng.choice([c for c in classes if c != labels[i]])
    return poisoned, n_flip


def update_results(csv_path, pct, flipped, last_acc, best_acc):
    """Add or replace ONLY the row of this poison rate. Other rows are kept; rows are sorted by rate."""
    rows = {}
    if os.path.exists(csv_path):
        with open(csv_path, newline="", encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                rows[int(float(r["poisoned_labels_pct"]))] = r
    rows[int(pct)] = {
        "poisoned_labels_pct": str(int(pct)),
        "flipped_train_images": str(flipped),
        "test_acc_last_epoch_pct": f"{last_acc:.2f}",
        "test_acc_best_epoch_pct": f"{best_acc:.2f}",
    }
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        for k in sorted(rows):
            w.writerow(rows[k])
