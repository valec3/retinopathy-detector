import json
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np
import torch
import torch.nn as nn
from sklearn.metrics import (
    accuracy_score,
    cohen_kappa_score,
    confusion_matrix,
    f1_score,
    precision_recall_fscore_support,
    roc_auc_score,
    roc_curve,
)
from torch.utils.data import DataLoader

GOOGLE_COLORS = ["#4285f4", "#34a853", "#f9ab00", "#ea4335", "#24c1e0"]


@torch.no_grad()
def predict_loader(
    model: nn.Module,
    loader: DataLoader,
    device: torch.device,
) -> Tuple[np.ndarray, np.ndarray]:
    """Obtiene etiquetas reales y probabilidades softmax para todo un DataLoader."""
    model.eval()
    all_targets = []
    all_probs = []

    for images, targets in loader:
        images = images.to(device, non_blocking=True)
        logits = model(images)
        probs = torch.softmax(logits, dim=1).cpu().numpy()
        all_probs.append(probs)
        all_targets.append(targets.numpy())

    return np.concatenate(all_targets), np.concatenate(all_probs)


def _compute_specificity_macro(cm: np.ndarray) -> float:
    total = cm.sum()
    specs = []
    for i in range(cm.shape[0]):
        tp = cm[i, i]
        fp = cm[:, i].sum() - tp
        fn = cm[i, :].sum() - tp
        tn = total - tp - fp - fn
        denom = tn + fp
        specs.append(tn / denom if denom > 0 else 0.0)
    return float(np.mean(specs))


def _build_roc_curves(y_true: np.ndarray, y_probs: np.ndarray, labels: List[str]) -> List[Dict]:
    num_classes = len(labels)
    curves = []
    for idx, label in enumerate(labels):
        y_bin = (y_true == idx).astype(int)
        if y_bin.sum() == 0 or y_bin.sum() == len(y_bin):
            continue
        fpr, tpr, _ = roc_curve(y_bin, y_probs[:, idx])
        auc_val = float(roc_auc_score(y_bin, y_probs[:, idx]))
        # Submuestreo a ~16 puntos para mantener el JSON ligero en el portafolio
        step = max(1, len(fpr) // 16)
        pts = [[round(float(fpr[i]), 4), round(float(tpr[i]), 4)] for i in range(0, len(fpr), step)]
        if pts[-1] != [1.0, 1.0]:
            pts.append([1.0, 1.0])
        curves.append(
            {
                "name": label,
                "auc": round(auc_val, 4),
                "color": GOOGLE_COLORS[idx % len(GOOGLE_COLORS)],
                "points": pts,
            }
        )
    return curves


def evaluate_predictions(
    y_true: np.ndarray,
    y_probs: np.ndarray,
    labels: List[str],
    training_history: List[Dict],
    model_version: str,
) -> Dict:
    """Construye el reporte completo compatible con el portafolio RetinaLens (Vue 3)."""
    y_pred = y_probs.argmax(axis=1)
    num_classes = len(labels)

    qwk = float(cohen_kappa_score(y_true, y_pred, weights="quadratic"))
    acc = float(accuracy_score(y_true, y_pred))
    f1_macro = float(f1_score(y_true, y_pred, average="macro", zero_division=0))

    if num_classes == 2:
        auc_macro = float(roc_auc_score(y_true, y_probs[:, 1]))
    else:
        auc_macro = float(roc_auc_score(y_true, y_probs, multi_class="ovr", average="macro"))

    cm = confusion_matrix(y_true, y_pred, labels=list(range(num_classes)))
    prec, rec, f1_cls, sup = precision_recall_fscore_support(
        y_true,
        y_pred,
        labels=list(range(num_classes)),
        zero_division=0,
    )
    sensitivity = float(np.mean(rec))
    specificity = _compute_specificity_macro(cm)

    return {
        "model_version": model_version,
        "metrics_summary": [
            {"key": "qwk", "label": "QWK (Kappa)", "value": f"{qwk:.3f}", "raw": round(qwk, 4), "note": "Acuerdo ordinal (estándar clínico)", "emphasis": True},
            {"key": "auc", "label": "AUC-ROC Macro", "value": f"{auc_macro:.3f}", "raw": round(auc_macro, 4), "note": "Capacidad de discriminación global"},
            {"key": "f1", "label": "F1-Score Macro", "value": f"{f1_macro:.3f}", "raw": round(f1_macro, 4), "note": "Balance precisión / sensibilidad"},
            {"key": "sensitivity", "label": "Sensibilidad", "value": f"{sensitivity * 100:.1f}%", "raw": round(sensitivity, 4), "note": "Tasa de verdaderos positivos"},
            {"key": "specificity", "label": "Especificidad", "value": f"{specificity * 100:.1f}%", "raw": round(specificity, 4), "note": "Tasa de verdaderos negativos"},
            {"key": "accuracy", "label": "Exactitud", "value": f"{acc * 100:.1f}%", "raw": round(acc, 4), "note": "Aciertos sobre el set de prueba"},
        ],
        "class_metrics": [
            {
                "id": f"c{i}",
                "label": labels[i],
                "precision": round(float(prec[i]), 4),
                "recall": round(float(rec[i]), 4),
                "f1": round(float(f1_cls[i]), 4),
                "support": int(sup[i]),
            }
            for i in range(num_classes)
        ],
        "confusion_matrix": {
            "labels": labels,
            "matrix": cm.tolist(),
        },
        "training_curves": training_history,
        "roc_curves": _build_roc_curves(y_true, y_probs, labels),
    }


def save_json(payload: Dict, path: Path) -> None:
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
