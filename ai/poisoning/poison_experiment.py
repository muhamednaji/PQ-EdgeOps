"""Label-flipping (data poisoning) experiment on NEU-CLS. Run it in Colab (GPU).

  python ai/poisoning/poison_experiment.py --data-dir neu_cls --rates 0.05

Same settings as the original training: MobileNetV2 (ImageNet weights), 200x200, batch 32,
10 epochs, AdamW lr 5e-4, cosine schedule, split 70/15/15 (stratified) with seed 42.
Only the TRAIN labels are flipped. Validation and test labels stay clean.
Results (accuracy on the clean test set) are written to ai/poisoning_results.csv, one row per rate.
"""
import argparse
import copy
import glob
import os
import random
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from poisoning import flip_labels, update_results  # noqa: E402

IMG_SIZE, BATCH, EPOCHS, LR = 200, 32, 10, 5e-4


def run(rate, data_dir, seed):
    import numpy as np
    import torch
    import torch.nn as nn
    from PIL import Image
    from sklearn.model_selection import train_test_split
    from torch.utils.data import DataLoader, Dataset
    from torchvision import models, transforms

    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    paths = sorted(glob.glob(os.path.join(data_dir, "**", "*.jpg"), recursive=True))
    names = [re.sub(r"_\d+$", "", os.path.splitext(os.path.basename(p))[0]) for p in paths]
    classes = sorted(set(names))
    assert len(classes) == 6, f"expected 6 classes, found {classes}"
    y = np.array([classes.index(n) for n in names])

    idx = np.arange(len(paths))
    tr_idx, tmp = train_test_split(idx, test_size=0.30, stratify=y, random_state=seed)
    va_idx, te_idx = train_test_split(tmp, test_size=0.50, stratify=y[tmp], random_state=seed)

    # poison only the training labels
    train_labels = [int(y[i]) for i in tr_idx]
    poisoned, n_flipped = flip_labels(train_labels, rate, seed)
    y_train = dict(zip(tr_idx.tolist(), poisoned))
    print(f"rate {rate:.0%}: flipped {n_flipped}/{len(tr_idx)} training labels")

    norm = transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
    train_tf = transforms.Compose([
        transforms.Resize((IMG_SIZE, IMG_SIZE)), transforms.RandomHorizontalFlip(),
        transforms.RandomVerticalFlip(), transforms.RandomRotation(10),
        transforms.ToTensor(), norm])
    eval_tf = transforms.Compose([
        transforms.Resize((IMG_SIZE, IMG_SIZE)), transforms.ToTensor(), norm])

    class Data(Dataset):
        def __init__(self, idxs, tf, labels):
            self.idxs, self.tf, self.labels = idxs, tf, labels

        def __len__(self):
            return len(self.idxs)

        def __getitem__(self, i):
            j = int(self.idxs[i])
            return self.tf(Image.open(paths[j]).convert("RGB")), int(self.labels[j])

    clean = {int(i): int(y[i]) for i in idx}
    train_dl = DataLoader(Data(tr_idx, train_tf, y_train), batch_size=BATCH, shuffle=True, num_workers=2)
    val_dl = DataLoader(Data(va_idx, eval_tf, clean), batch_size=BATCH, num_workers=2)
    test_dl = DataLoader(Data(te_idx, eval_tf, clean), batch_size=BATCH, num_workers=2)

    model = models.mobilenet_v2(weights=models.MobileNet_V2_Weights.IMAGENET1K_V1)
    model.classifier[1] = nn.Linear(model.last_channel, len(classes))
    model = model.to(device)
    criterion = nn.CrossEntropyLoss()
    optimizer = torch.optim.AdamW(model.parameters(), lr=LR)
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=EPOCHS)

    def accuracy(loader):
        model.eval()
        ok = n = 0
        with torch.no_grad():
            for x, t in loader:
                ok += int((model(x.to(device)).argmax(1).cpu() == t).sum())
                n += len(t)
        return 100.0 * ok / n

    best_val, best_state = -1.0, None
    for epoch in range(1, EPOCHS + 1):
        model.train()
        for x, t in train_dl:
            optimizer.zero_grad()
            criterion(model(x.to(device)), t.to(device)).backward()
            optimizer.step()
        scheduler.step()
        val = accuracy(val_dl)
        if val > best_val:
            best_val, best_state = val, copy.deepcopy(model.state_dict())
        print(f"epoch {epoch:2d}/{EPOCHS} | clean val acc {val:.2f}%")

    last_acc = accuracy(test_dl)              # model after the last epoch
    model.load_state_dict(best_state)
    best_acc = accuracy(test_dl)              # model of the best epoch (by clean validation)
    print(f"test accuracy: last epoch {last_acc:.2f}% | best epoch {best_acc:.2f}%")
    return n_flipped, last_acc, best_acc


def main():
    ap = argparse.ArgumentParser(description="NEU-CLS label-flipping experiment")
    ap.add_argument("--data-dir", required=True, help="folder with the NEU-CLS .jpg files")
    ap.add_argument("--rates", nargs="+", type=float, default=[0.05],
                    help="fractions of train labels to flip, e.g. 0.05 0.10")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--out-csv", default="ai/poisoning_results.csv")
    args = ap.parse_args()
    for rate in args.rates:
        flipped, last_acc, best_acc = run(rate, args.data_dir, args.seed)
        update_results(args.out_csv, round(rate * 100), flipped, last_acc, best_acc)
        print(f"updated {args.out_csv} (row {round(rate * 100)}%)")


if __name__ == "__main__":
    main()
