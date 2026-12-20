import json
import time
import tracemalloc
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from datasets import load_dataset
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from torchvision.models import MobileNet_V3_Small_Weights, mobilenet_v3_small

SEED = 42
RESULTS_DIR = Path("results/validation")
SPLITS_DIR = Path("splits")


def load_ids(path: Path) -> list[str]:
    return [line.strip() for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def build_index(ds_split, split_prefix: str, label_names: list[str]) -> dict[str, tuple[int, int]]:
    mapping = {}
    for idx, row in enumerate(ds_split):
        label_name = label_names[row["labels"]]
        # Obsługa typowych formatów ID w splits/ (np. train_0000_healthy lub 0000 / indeks)
        candidates = [
            f"{split_prefix}_{idx:04d}_{label_name}",
            f"{split_prefix}_{idx}_{label_name}",
            f"{idx:04d}",
            str(idx),
        ]
        for c in candidates:
            mapping.setdefault(c, (idx, row["labels"]))
    return mapping


def extract_features(ds_split, indices: list[int], model, preprocess, device: str, batch_size: int = 32) -> np.ndarray:
    feats = []
    batch_tensors = []

    def flush():
        if not batch_tensors:
            return
        x = torch.stack(batch_tensors).to(device)
        with torch.inference_mode():
            emb = model(x)
        feats.append(emb.cpu().numpy())
        batch_tensors.clear()

    for i in indices:
        img = ds_split[i]["image"].convert("RGB")
        batch_tensors.append(preprocess(img))
        if len(batch_tensors) == batch_size:
            flush()
    flush()
    return np.vstack(feats)


def main() -> None:
    torch.manual_seed(SEED)
    np.random.seed(SEED)
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    tracemalloc.start()
    t0 = time.perf_counter()

    ds = load_dataset("AI-Lab-Makerere/beans")
    label_names = ds["train"].features["labels"].names

    train_ids = load_ids(SPLITS_DIR / "train_ids.txt")
    val_ids = load_ids(SPLITS_DIR / "validation_ids.txt")

    train_map = build_index(ds["train"], "train", label_names)
    val_map = build_index(ds["validation"], "validation", label_names)

    train_indices, y_train = [], []
    for item_id in train_ids:
        if item_id not in train_map:
            raise KeyError(f"Nie dopasowano train ID z splits/: {item_id}")
        idx, lbl = train_map[item_id]
        train_indices.append(idx)
        y_train.append(lbl)

    val_indices, y_val = [], []
    for item_id in val_ids:
        if item_id not in val_map:
            raise KeyError(f"Nie dopasowano validation ID z splits/: {item_id}")
        idx, lbl = val_map[item_id]
        val_indices.append(idx)
        y_val.append(lbl)

    y_train = np.array(y_train)
    y_val = np.array(y_val)

    device = "cuda" if torch.cuda.is_available() else "cpu"
    weights = MobileNet_V3_Small_Weights.DEFAULT
    preprocess = weights.transforms()

    encoder = mobilenet_v3_small(weights=weights)
    encoder.classifier = torch.nn.Identity()  # zamrożony encoder -> wektor po avgpool (576 cech)
    encoder.eval().to(device)
    for p in encoder.parameters():
        p.requires_grad = False

    X_train = extract_features(ds["train"], train_indices, encoder, preprocess, device)
    X_val = extract_features(ds["validation"], val_indices, encoder, preprocess, device)

    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)
    best_c, best_cv = None, -1.0
    for c in [0.01, 0.05, 0.1, 0.5, 1.0, 5.0]:
        pipe = Pipeline([
            ("scaler", StandardScaler()),
            ("clf", LogisticRegression(C=c, max_iter=1000, random_state=SEED)),
        ])
        scores = cross_val_score(pipe, X_train, y_train, cv=cv, scoring="f1_macro", n_jobs=-1)
        mean_score = float(scores.mean())
        if mean_score > best_cv:
            best_cv = mean_score
            best_c = c

    final_pipe = Pipeline([
        ("scaler", StandardScaler()),
        ("clf", LogisticRegression(C=best_c, max_iter=1000, random_state=SEED)),
    ])
    final_pipe.fit(X_train, y_train)

    y_pred = final_pipe.predict(X_val)
    y_proba = final_pipe.predict_proba(X_val)

    macro_f1 = float(f1_score(y_val, y_pred, average="macro"))
    acc = float(accuracy_score(y_val, y_pred))
    per_class_f1 = {
        name: float(score)
        for name, score in zip(label_names, f1_score(y_val, y_pred, average=None))
    }
    cm = confusion_matrix(y_val, y_pred)

    elapsed = time.perf_counter() - t0
    _, peak_bytes = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    metrics = {
        "model": "mobilenet_v3_small_frozen_logreg",
        "device": device,
        "best_C": best_c,
        "cv_macro_f1_train": best_cv,
        "val_macro_f1": macro_f1,
        "val_accuracy": acc,
        "per_class_f1": per_class_f1,
        "elapsed_seconds": round(elapsed, 2),
        "peak_python_ram_mb": round(peak_bytes / (1024 ** 2), 1),
    }

    (RESULTS_DIR / "metrics_pretrained_mobilenet_v3_small.json").write_text(
        json.dumps(metrics, indent=2), encoding="utf-8"
    )
    pd.DataFrame(cm, index=label_names, columns=label_names).to_csv(
        RESULTS_DIR / "cm_pretrained_mobilenet_v3_small.csv"
    )
    preds_df = pd.DataFrame({
        "id": val_ids,
        "y_true": [label_names[i] for i in y_val],
        "y_pred": [label_names[i] for i in y_pred],
        "max_prob": y_proba.max(axis=1),
        "correct": y_val == y_pred,
    })
    preds_df.to_csv(RESULTS_DIR / "preds_pretrained_mobilenet_v3_small.csv", index=False)

    print(json.dumps(metrics, indent=2))
    print("\nTop 5 najbardziej pewnych błędów:")
    errors = preds_df[~preds_df["correct"]].sort_values("max_prob", ascending=False).head(5)
    print(errors.to_string(index=False))


if __name__ == "__main__":
    main()