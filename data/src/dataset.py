from pathlib import Path
from typing import Tuple

import albumentations as A
import numpy as np
import pandas as pd
import torch
from albumentations.pytorch import ToTensorV2
from sklearn.model_selection import train_test_split
from torch.utils.data import DataLoader, Dataset

from .config import TrainConfig
from .preprocessing import load_rgb_image, preprocess_retina

IMAGENET_MEAN = (0.485, 0.456, 0.406)
IMAGENET_STD = (0.229, 0.224, 0.225)


def build_transforms(image_size: int = 224) -> Tuple[A.Compose, A.Compose]:
    """Augmentations suaves pensadas para no distorsionar lesiones retinianas."""
    train_tfms = A.Compose(
        [
            A.HorizontalFlip(p=0.5),
            A.VerticalFlip(p=0.5),
            A.RandomRotate90(p=0.5),
            A.Affine(
                scale=(0.92, 1.08),
                translate_percent=(-0.04, 0.04),
                rotate=(-20, 20),
                p=0.5,
            ),
            A.RandomBrightnessContrast(brightness_limit=0.12, contrast_limit=0.12, p=0.4),
            A.Normalize(mean=IMAGENET_MEAN, std=IMAGENET_STD),
            ToTensorV2(),
        ]
    )

    eval_tfms = A.Compose(
        [
            A.Normalize(mean=IMAGENET_MEAN, std=IMAGENET_STD),
            ToTensorV2(),
        ]
    )
    return train_tfms, eval_tfms


def prepare_splits(cfg: TrainConfig) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Carga train.csv de APTOS 2019, mapea etiquetas y genera split estratificado."""
    df = pd.read_csv(cfg.train_csv)
    img_dir = Path(cfg.train_images_dir)

    df["image_path"] = df["id_code"].apply(lambda code: str(img_dir / f"{code}.png"))
    df["target"] = df["diagnosis"].apply(cfg.map_diagnosis)

    # Mantiene solo registros cuya imagen exista en disco
    df = df[df["image_path"].apply(lambda p: Path(p).exists())].reset_index(drop=True)

    train_df, temp_df = train_test_split(
        df,
        test_size=cfg.val_size + cfg.test_size,
        stratify=df["target"],
        random_state=cfg.seed,
    )

    relative_test = cfg.test_size / (cfg.val_size + cfg.test_size)
    val_df, test_df = train_test_split(
        temp_df,
        test_size=relative_test,
        stratify=temp_df["target"],
        random_state=cfg.seed,
    )

    return (
        train_df.reset_index(drop=True),
        val_df.reset_index(drop=True),
        test_df.reset_index(drop=True),
    )


class RetinaDataset(Dataset):
    """Dataset PyTorch para imágenes de fondo de ojo."""

    def __init__(
        self,
        df: pd.DataFrame,
        image_size: int = 224,
        use_ben_graham: bool = True,
        transform: A.Compose = None,
    ) -> None:
        self.paths = df["image_path"].tolist()
        self.targets = df["target"].astype(int).tolist()
        self.image_size = image_size
        self.use_ben_graham = use_ben_graham
        self.transform = transform

    def __len__(self) -> int:
        return len(self.paths)

    def __getitem__(self, idx: int) -> Tuple[torch.Tensor, int]:
        img = load_rgb_image(self.paths[idx])
        img = preprocess_retina(
            img,
            image_size=self.image_size,
            use_ben_graham=self.use_ben_graham,
        )
        if self.transform is not None:
            img = self.transform(image=img)["image"]
        return img, int(self.targets[idx])


def compute_class_weights(targets: np.ndarray, num_classes: int, device: torch.device) -> torch.Tensor:
    """Calcula pesos inversamente proporcionales a la frecuencia para CrossEntropyLoss."""
    counts = np.bincount(targets, minlength=num_classes).astype(np.float32)
    counts = np.maximum(counts, 1.0)
    weights = counts.sum() / (num_classes * counts)
    return torch.tensor(weights, dtype=torch.float32, device=device)


def build_dataloaders(
    cfg: TrainConfig,
) -> Tuple[DataLoader, DataLoader, DataLoader, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    train_df, val_df, test_df = prepare_splits(cfg)
    train_tfms, eval_tfms = build_transforms(cfg.image_size)

    train_ds = RetinaDataset(train_df, cfg.image_size, cfg.use_ben_graham, train_tfms)
    val_ds = RetinaDataset(val_df, cfg.image_size, cfg.use_ben_graham, eval_tfms)
    test_ds = RetinaDataset(test_df, cfg.image_size, cfg.use_ben_graham, eval_tfms)

    loader_kwargs = dict(num_workers=cfg.num_workers, pin_memory=torch.cuda.is_available())
    train_loader = DataLoader(train_ds, batch_size=cfg.batch_size, shuffle=True, **loader_kwargs)
    val_loader = DataLoader(val_ds, batch_size=cfg.batch_size, shuffle=False, **loader_kwargs)
    test_loader = DataLoader(test_ds, batch_size=cfg.batch_size, shuffle=False, **loader_kwargs)

    return train_loader, val_loader, test_loader, train_df, val_df, test_df
