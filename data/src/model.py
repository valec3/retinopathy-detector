from pathlib import Path

import timm
import torch
import torch.nn as nn


def build_model(
    backbone: str = "efficientnet_b0",
    num_classes: int = 5,
    pretrained: bool = True,
    dropout: float = 0.25,
) -> nn.Module:
    """Crea una CNN preentrenada con timm lista para fine-tuning."""
    return timm.create_model(
        backbone,
        pretrained=pretrained,
        num_classes=num_classes,
        drop_rate=dropout,
    )


def save_checkpoint(model: nn.Module, path: Path, metadata: dict) -> None:
    """Guarda pesos del modelo y metadatos mínimos para reproducibilidad."""
    payload = {
        "state_dict": model.state_dict(),
        "metadata": metadata,
    }
    torch.save(payload, str(path))


def export_model_onnx(
    model: nn.Module,
    output_path: Path,
    image_size: int = 224,
    device: torch.device = torch.device("cpu"),
) -> None:
    """Exporta el modelo entrenado a formato ONNX ligero para inferencia en CPU."""
    model_eval = model.to(device).eval()
    dummy = torch.randn(1, 3, image_size, image_size, device=device)
    torch.onnx.export(
        model_eval,
        dummy,
        str(output_path),
        input_names=["input"],
        output_names=["logits"],
        dynamic_axes={"input": {0: "batch_size"}, "logits": {0: "batch_size"}},
        opset_version=17,
    )
