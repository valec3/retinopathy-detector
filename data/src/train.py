import random
from pathlib import Path
from typing import Dict, List

import numpy as np
import torch
import torch.nn as nn
from sklearn.metrics import cohen_kappa_score

from .config import TrainConfig
from .dataset import build_dataloaders, compute_class_weights
from .evaluate import evaluate_predictions, predict_loader, save_json
from .model import build_model, export_model_onnx, save_checkpoint


def seed_everything(seed: int = 42) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)


def run_training(cfg: TrainConfig) -> Dict:
    """Entrena el modelo en PyTorch y exporta pesos, etiquetas y metrics.json."""
    seed_everything(cfg.seed)
    out_dir = cfg.ensure_output_dir()
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Dispositivo: {device} | Modo de clases: {cfg.class_mode} ({cfg.num_classes}) | Backbone: {cfg.backbone}")

    train_loader, val_loader, test_loader, train_df, val_df, test_df = build_dataloaders(cfg)
    print(f"Splits -> train: {len(train_df)} | val: {len(val_df)} | test: {len(test_df)}")

    model = build_model(
        backbone=cfg.backbone,
        num_classes=cfg.num_classes,
        pretrained=True,
        dropout=cfg.dropout,
    ).to(device)

    class_weights = None
    if cfg.use_class_weights:
        class_weights = compute_class_weights(train_df["target"].values, cfg.num_classes, device)
    criterion = nn.CrossEntropyLoss(weight=class_weights)

    optimizer = torch.optim.AdamW(
        model.parameters(),
        lr=cfg.learning_rate,
        weight_decay=cfg.weight_decay,
    )
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=cfg.epochs)
    scaler = torch.amp.GradScaler("cuda", enabled=(device.type == "cuda"))

    best_qwk = -1.0
    best_path = out_dir / "best_model.pt"
    history: List[Dict] = []

    for epoch in range(1, cfg.epochs + 1):
        model.train()
        train_loss_sum = 0.0
        train_targets, train_preds = [], []

        for images, targets in train_loader:
            images = images.to(device, non_blocking=True)
            targets = targets.to(device, non_blocking=True)

            optimizer.zero_grad(set_to_none=True)
            with torch.amp.autocast("cuda", enabled=(device.type == "cuda")):
                logits = model(images)
                loss = criterion(logits, targets)

            scaler.scale(loss).backward()
            scaler.step(optimizer)
            scaler.update()

            train_loss_sum += loss.item() * images.size(0)
            train_preds.append(logits.argmax(dim=1).detach().cpu().numpy())
            train_targets.append(targets.detach().cpu().numpy())

        scheduler.step()

        train_loss = train_loss_sum / max(len(train_df), 1)
        train_qwk = float(
            cohen_kappa_score(
                np.concatenate(train_targets),
                np.concatenate(train_preds),
                weights="quadratic",
            )
        )

        # Validación
        model.eval()
        val_loss_sum = 0.0
        with torch.no_grad():
            for images, targets in val_loader:
                images = images.to(device, non_blocking=True)
                targets = targets.to(device, non_blocking=True)
                with torch.amp.autocast("cuda", enabled=(device.type == "cuda")):
                    logits = model(images)
                    loss = criterion(logits, targets)
                val_loss_sum += loss.item() * images.size(0)

        val_loss = val_loss_sum / max(len(val_df), 1)
        y_val_true, y_val_probs = predict_loader(model, val_loader, device)
        val_qwk = float(
            cohen_kappa_score(y_val_true, y_val_probs.argmax(axis=1), weights="quadratic")
        )

        history.append(
            {
                "epoch": epoch,
                "trainLoss": round(train_loss, 4),
                "valLoss": round(val_loss, 4),
                "trainScore": round(train_qwk, 4),
                "valScore": round(val_qwk, 4),
            }
        )
        print(
            f"Época {epoch:02d}/{cfg.epochs} | "
            f"train_loss={train_loss:.4f} val_loss={val_loss:.4f} | "
            f"train_qwk={train_qwk:.4f} val_qwk={val_qwk:.4f}"
        )

        if val_qwk > best_qwk:
            best_qwk = val_qwk
            save_checkpoint(
                model,
                best_path,
                metadata={
                    "backbone": cfg.backbone,
                    "class_mode": cfg.class_mode,
                    "labels": cfg.labels,
                    "image_size": cfg.image_size,
                    "use_ben_graham": cfg.use_ben_graham,
                    "best_val_qwk": round(best_qwk, 4),
                    "model_version": cfg.model_version,
                },
            )
            print(f"  -> Nuevo mejor checkpoint guardado (val_qwk={best_qwk:.4f})")

    # Cargar mejor modelo y evaluar en test
    checkpoint = torch.load(str(best_path), map_location=device, weights_only=False)
    model.load_state_dict(checkpoint["state_dict"])

    y_test_true, y_test_probs = predict_loader(model, test_loader, device)
    report = evaluate_predictions(
        y_true=y_test_true,
        y_probs=y_test_probs,
        labels=cfg.labels,
        training_history=history,
        model_version=cfg.model_version,
    )

    save_json({"labels": cfg.labels, "class_mode": cfg.class_mode}, out_dir / "labels.json")
    save_json(report, out_dir / "metrics.json")

    if cfg.export_onnx:
        onnx_path = out_dir / "best_model.onnx"
        export_model_onnx(model, onnx_path, image_size=cfg.image_size, device=torch.device("cpu"))
        print(f"Modelo ONNX exportado en: {onnx_path}")

    print(f"Listo. Archivos generados en {out_dir}")
    return report


if __name__ == "__main__":
    config = TrainConfig()
    run_training(config)
