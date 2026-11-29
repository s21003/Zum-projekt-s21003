import os
import json
import time
import numpy as np
import pandas as pd
from datasets import load_dataset
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, GridSearchCV
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import (
    f1_score,
    accuracy_score,
    classification_report,
    confusion_matrix
)

SEED = 42
os.makedirs("results/validation", exist_ok=True)


class HSVHistogramExtractor(BaseEstimator, TransformerMixin):
    """Ekstrahuje znormalizowane 1D histogramy dla kanałów H, S, V obrazu RGB."""
    def __init__(self, bins_h=16, bins_s=8, bins_v=8):
        self.bins_h = bins_h
        self.bins_s = bins_s
        self.bins_v = bins_v

    def fit(self, X, y=None):
        # Bezstanowy ekstraktor cech - nie uczy się parametrów ze zbioru
        return self

    def transform(self, X):
        features = []
        for img in X:
            hsv = np.asarray(img.convert("HSV"), dtype=np.float32)
            hist_h, _ = np.histogram(hsv[:, :, 0], bins=self.bins_h, range=(0, 256))
            hist_s, _ = np.histogram(hsv[:, :, 1], bins=self.bins_s, range=(0, 256))
            hist_v, _ = np.histogram(hsv[:, :, 2], bins=self.bins_v, range=(0, 256))

            feat = np.concatenate([hist_h, hist_s, hist_v]).astype(np.float32)
            feat /= (feat.sum() + 1e-8)  # Normalizacja L1 (niezależność od rozmiaru)
            features.append(feat)
        return np.array(features)


def load_split_by_ids(ds, split_name, id_file_path, label_names):
    with open(id_file_path, "r", encoding="utf-8") as f:
        expected_ids = [line.strip() for line in f if line.strip()]

    split_data = ds[split_name]
    images, labels, sample_ids = [], [], []

    for sid in expected_ids:
        idx = int(sid.split("_")[-1])
        item = split_data[idx]
        images.append(item["image"])
        labels.append(item["labels"])
        sample_ids.append(sid)

    return sample_ids, images, np.array(labels)


def evaluate_and_save(name, y_true, y_pred, sample_ids, label_names, train_time_sec, extra_info=None):
    macro_f1 = float(f1_score(y_true, y_pred, average="macro"))
    acc = float(accuracy_score(y_true, y_pred))
    report = classification_report(y_true, y_pred, target_names=label_names, output_dict=True, zero_division=0)
    cm = confusion_matrix(y_true, y_pred)

    metrics = {
        "model": name,
        "split": "validation",
        "seed": SEED,
        "macro_f1": round(macro_f1, 4),
        "accuracy": round(acc, 4),
        "f1_per_class": {
            cls: round(float(report[cls]["f1-score"]), 4) for cls in label_names
        },
        "train_time_sec": round(train_time_sec, 4)
    }
    if extra_info:
        metrics.update(extra_info)

    with open(f"results/validation/metrics_{name}.json", "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2, ensure_ascii=False)

    preds_df = pd.DataFrame({
        "sample_id": sample_ids,
        "true_label_id": y_true,
        "true_class": [label_names[i] for i in y_true],
        "pred_label_id": y_pred,
        "pred_class": [label_names[i] for i in y_pred],
        "correct": y_true == y_pred
    })
    preds_df.to_csv(f"results/validation/preds_{name}.csv", index=False)

    cm_df = pd.DataFrame(cm, index=[f"true_{c}" for c in label_names], columns=[f"pred_{c}" for c in label_names])
    cm_df.to_csv(f"results/validation/cm_{name}.csv")

    return metrics, cm_df, preds_df


if __name__ == "__main__":
    print("Wczytywanie zbioru Beans oraz zamrożonych podziałów train i validation...")
    ds = load_dataset("AI-Lab-Makerere/beans")
    label_names = ds["train"].features["labels"].names

    # Wczytujemy WYŁĄCZNIE train i validation (final_test pozostaje nienaruszony!)
    train_ids, X_train, y_train = load_split_by_ids(ds, "train", "splits/train_ids.txt", label_names)
    val_ids, X_val, y_val = load_split_by_ids(ds, "validation", "splits/validation_ids.txt", label_names)

    print(f"Załadowano: train={len(X_train)}, validation={len(X_val)} (final_test nietknięty).\n")

    # ---------------------------------------------------------
    # 1. TRIVIAL BASELINE (DummyClassifier - most_frequent)
    # ---------------------------------------------------------
    trivial_pipe = Pipeline([
        ("clf", DummyClassifier(strategy="most_frequent", random_state=SEED))
    ])
    t0 = time.perf_counter()
    trivial_pipe.fit(X_train, y_train)
    trivial_time = time.perf_counter() - t0

    y_val_pred_trivial = trivial_pipe.predict(X_val)
    trivial_metrics, trivial_cm, _ = evaluate_and_save(
        "trivial_baseline", y_val, y_val_pred_trivial, val_ids, label_names, trivial_time
    )

    print("=== 1. TRIVIAL BASELINE (DummyClassifier: most_frequent) ===")
    print(json.dumps(trivial_metrics, indent=2, ensure_ascii=False))

    # ---------------------------------------------------------
    # 2. BASELINE POZIOM A (Histogramy HSV + StandardScaler + LogisticRegression)
    # ---------------------------------------------------------
    base_pipe = Pipeline([
        ("hsv", HSVHistogramExtractor(bins_h=16, bins_s=8, bins_v=8)),
        ("scaler", StandardScaler()),
        ("clf", LogisticRegression(max_iter=1000, random_state=SEED))
    ])

    # Strojenie parametru regularyzacji C wyłącznie przez 5-fold CV na zbiorze train
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)
    grid = GridSearchCV(
        base_pipe,
        param_grid={"clf__C": [0.01, 0.1, 1.0, 10.0]},
        scoring="f1_macro",
        cv=cv,
        n_jobs=-1
    )

    t0 = time.perf_counter()
    grid.fit(X_train, y_train)
    baseline_time = time.perf_counter() - t0

    best_model = grid.best_estimator_
    y_val_pred_base = best_model.predict(X_val)
    y_val_proba_base = best_model.predict_proba(X_val)

    base_metrics, base_cm, base_preds_df = evaluate_and_save(
        "baseline_hsv_logreg",
        y_val,
        y_val_pred_base,
        val_ids,
        label_names,
        baseline_time,
        extra_info={
            "best_params": grid.best_params_,
            "cv_train_macro_f1": round(float(grid.best_score_), 4)
        }
    )

    print("\n=== 2. BASELINE POZIOM A (HSV Histogram + LogisticRegression) ===")
    print(json.dumps(base_metrics, indent=2, ensure_ascii=False))

    print("\nMacierz pomyłek (validation):")
    print(base_cm)

    # ---------------------------------------------------------
    # 3. ANALIZA BŁĘDÓW (5 błędnych predykcji z validation)
    # ---------------------------------------------------------
    for idx, cls_name in enumerate(label_names):
        base_preds_df[f"prob_{cls_name}"] = np.round(y_val_proba_base[:, idx], 4)

    errors_df = base_preds_df[~base_preds_df["correct"]].copy()
    errors_df["max_prob"] = errors_df[[f"prob_{c}" for c in label_names]].max(axis=1)
    # Sortujemy po najbardziej pewnych błędach modelu (najciekawsze do analizy)
    top_errors = errors_df.sort_values(by="max_prob", ascending=False).head(5)

    print(f"\nLiczba wszystkich błędów na validation: {len(errors_df)} / {len(y_val)}")
    print("\nTop 5 najbardziej pewnych błędów do analizy:")
    print(top_errors[["sample_id", "true_class", "pred_class", "prob_angular_leaf_spot", "prob_bean_rust", "prob_healthy"]].to_string(index=False))