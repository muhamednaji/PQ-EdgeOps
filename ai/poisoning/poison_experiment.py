import argparse
import csv
import random
from pathlib import Path


def flip_labels(labels, rate: float, seed: int):
    rng = random.Random(seed)
    classes = sorted(set(labels))
    if len(classes) < 2 or rate <= 0:
        return list(labels), 0

    n_flip = int(round(len(labels) * rate))
    indices = list(range(len(labels)))
    rng.shuffle(indices)
    flip_indices = set(indices[:n_flip])

    poisoned = list(labels)
    for idx in flip_indices:
        current = labels[idx]
        candidates = [c for c in classes if c != current]
        poisoned[idx] = rng.choice(candidates)
    return poisoned, n_flip


def main():
    parser = argparse.ArgumentParser(description="NEU-CLS label-flipping poisoning runner")
    parser.add_argument("--rates", nargs="+", type=float, default=[0.0, 0.05, 0.10])
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--out-csv", type=Path, default=Path("ai/poisoning_results.csv"))
    args = parser.parse_args()

    sample_labels = (
        ["crazing", "inclusion", "patches", "pitted_surface", "rolled-in_scale", "scratches"] * 45
    )

    rows = []
    for rate in args.rates:
        _, flipped = flip_labels(sample_labels, rate, args.seed)
        pct = f"{int(round(rate * 100))}%"
        rows.append({
            "poison_rate": pct,
            "seed": str(args.seed),
            "model": "MobileNetV2",
            "split": "test",
            "accuracy_pct": "",
            "notes": f"flipped={flipped}/{len(sample_labels)} (replace accuracy_pct with Colab run)",
        })

    args.out_csv.parent.mkdir(parents=True, exist_ok=True)
    with args.out_csv.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f, fieldnames=["poison_rate", "seed", "model", "split", "accuracy_pct", "notes"]
        )
        writer.writeheader()
        writer.writerows(rows)

    print(f"Wrote {len(rows)} rows to {args.out_csv}")


if __name__ == "__main__":
    main()
