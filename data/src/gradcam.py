from typing import Optional

import cv2
import numpy as np
import torch
import torch.nn as nn


def find_last_conv_layer(model: nn.Module) -> nn.Module:
    """Encuentra automáticamente la última capa Conv2d de un modelo timm (EfficientNet/ResNet)."""
    last_conv = None
    for module in model.modules():
        if isinstance(module, nn.Conv2d):
            last_conv = module
    if last_conv is None:
        raise ValueError("No se encontró ninguna capa Conv2d para calcular Grad-CAM.")
    return last_conv


class GradCAM:
    """Implementación ligera de Grad-CAM en PyTorch sin dependencias extra."""

    def __init__(self, model: nn.Module, target_layer: Optional[nn.Module] = None) -> None:
        self.model = model
        self.target_layer = target_layer or find_last_conv_layer(model)
        self.activations = None
        self.gradients = None

        self._fwd_hook = self.target_layer.register_forward_hook(self._save_activation)
        self._bwd_hook = self.target_layer.register_full_backward_hook(self._save_gradient)

    def _save_activation(self, module, inp, out):
        self.activations = out.detach()

    def _save_gradient(self, module, grad_in, grad_out):
        self.gradients = grad_out[0].detach()

    def generate_cam(self, input_tensor: torch.Tensor, class_idx: Optional[int] = None) -> np.ndarray:
        self.model.eval()
        self.model.zero_grad(set_to_none=True)

        logits = self.model(input_tensor)
        if class_idx is None:
            class_idx = int(logits.argmax(dim=1).item())

        score = logits[:, class_idx].sum()
        score.backward()

        weights = self.gradients.mean(dim=(2, 3), keepdim=True)
        cam = (weights * self.activations).sum(dim=1).squeeze(0)
        cam = torch.relu(cam).cpu().numpy()

        cam_min, cam_max = cam.min(), cam.max()
        if cam_max - cam_min > 1e-8:
            cam = (cam - cam_min) / (cam_max - cam_min)
        else:
            cam = np.zeros_like(cam)
        return cam

    def overlay(self, rgb_image: np.ndarray, cam: np.ndarray, alpha: float = 0.42) -> np.ndarray:
        h, w = rgb_image.shape[:2]
        cam_resized = cv2.resize(cam, (w, h))
        heatmap_bgr = cv2.applyColorMap(np.uint8(255 * cam_resized), cv2.COLORMAP_JET)
        heatmap_rgb = cv2.cvtColor(heatmap_bgr, cv2.COLOR_BGR2RGB)
        blended = cv2.addWeighted(rgb_image, 1.0 - alpha, heatmap_rgb, alpha, 0)
        return np.clip(blended, 0, 255).astype(np.uint8)

    def close(self) -> None:
        self._fwd_hook.remove()
        self._bwd_hook.remove()
