from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List


CLASS_SCHEMES: Dict[str, Dict] = {
    # 5 clases clínicas estándar de APTOS 2019
    "multiclass": {
        "labels": [
            "0 · Sin retinopatía",
            "1 · Leve",
            "2 · Moderada",
            "3 · Severa",
            "4 · Proliferativa",
        ],
        "map_fn": lambda d: int(d),
    },
    # Binaria: Sano (0) vs Con retinopatía (1-4)
    "binary": {
        "labels": [
            "Sin retinopatía",
            "Con retinopatía",
        ],
        "map_fn": lambda d: 0 if int(d) == 0 else 1,
    },
    # Binaria clínica: No referible (0-1) vs Referible (2-4)
    "referable": {
        "labels": [
            "No referible (0-1)",
            "Referible (2-4)",
        ],
        "map_fn": lambda d: 0 if int(d) <= 1 else 1,
    },
}


@dataclass
class TrainConfig:
    """Configuración centralizada para entrenar RetinaLens en Kaggle o local."""

    # Rutas (por defecto preparadas para Kaggle Notebooks)
    data_dir: str = "/kaggle/input/aptos2019-blindness-detection"
    train_csv: str = "/kaggle/input/aptos2019-blindness-detection/train.csv"
    train_images_dir: str = "/kaggle/input/aptos2019-blindness-detection/train_images"
    output_dir: str = "/kaggle/working/outputs"

    # Esquema de clasificación: "multiclass" | "binary" | "referable"
    class_mode: str = "multiclass"

    # Modelo y entrenamiento
    backbone: str = "efficientnet_b0"
    image_size: int = 224
    batch_size: int = 32
    epochs: int = 12
    learning_rate: float = 3e-4
    weight_decay: float = 1e-4
    dropout: float = 0.25
    use_class_weights: bool = True
    use_ben_graham: bool = True
    num_workers: int = 2
    seed: int = 42

    # Partición train / val / test
    val_size: float = 0.15
    test_size: float = 0.15

    # Exportación
    export_onnx: bool = True
    model_version: str = field(default="efficientnet_b0-aptos2019-v1")

    @property
    def labels(self) -> List[str]:
        if self.class_mode not in CLASS_SCHEMES:
            valid = ", ".join(CLASS_SCHEMES.keys())
            raise ValueError(f"class_mode '{self.class_mode}' no válido. Usa: {valid}")
        return list(CLASS_SCHEMES[self.class_mode]["labels"])

    @property
    def num_classes(self) -> int:
        return len(self.labels)

    def map_diagnosis(self, diagnosis: int) -> int:
        return CLASS_SCHEMES[self.class_mode]["map_fn"](diagnosis)

    def ensure_output_dir(self) -> Path:
        out = Path(self.output_dir)
        out.mkdir(parents=True, exist_ok=True)
        return out
