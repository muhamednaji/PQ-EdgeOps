"""Tests for the label-flipping helpers (no torch needed)."""
import csv
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "ai" / "poisoning"))
from poisoning import flip_labels, update_results  # noqa: E402

LABELS = [i % 6 for i in range(1260)]       # same size as the NEU-CLS training split


def test_flips_exact_count_and_only_to_wrong_class():
    out, n = flip_labels(LABELS, 0.10, seed=42)
    assert n == 126
    assert sum(a != b for a, b in zip(LABELS, out)) == 126      # every flipped label changed
    assert set(out) <= set(range(6))


def test_five_percent_is_63_images():
    assert flip_labels(LABELS, 0.05, seed=42)[1] == 63


def test_zero_rate_changes_nothing():
    out, n = flip_labels(LABELS, 0.0, seed=42)
    assert n == 0 and out == LABELS


def test_deterministic_for_same_seed_and_input_not_modified():
    copy_before = list(LABELS)
    assert flip_labels(LABELS, 0.05, 42) == flip_labels(LABELS, 0.05, 42)
    assert flip_labels(LABELS, 0.05, 1)[0] != flip_labels(LABELS, 0.05, 2)[0]
    assert LABELS == copy_before


def test_update_results_keeps_other_rows_and_sorts(tmp_path):
    f = tmp_path / "r.csv"
    update_results(f, 10, 126, 99.63, 99.63)
    update_results(f, 0, 0, 99.63, 99.26)
    update_results(f, 5, 63, 99.26, 99.63)
    update_results(f, 10, 126, 99.00, 99.00)         # replaces the 10% row only
    rows = list(csv.DictReader(open(f, encoding="utf-8")))
    assert [r["poisoned_labels_pct"] for r in rows] == ["0", "5", "10"]
    assert rows[0]["test_acc_best_epoch_pct"] == "99.26"
    assert rows[2]["test_acc_last_epoch_pct"] == "99.00"
