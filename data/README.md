# Data & ML (Paso 3)

Pipeline de ciencia de datos y entrenamiento de CNN con **PyTorch**.

## Organización

- `raw/` — imágenes originales del dataset (ignorado en Git).
- `processed/` — imágenes preprocesadas (recorte circular, CLAHE / Ben Graham).
- `splits/` — archivos CSV de `train`, `val` y `test`.
- `notebooks/` — exploración (EDA) y análisis de errores.
- `src/` — scripts reutilizables de preprocesamiento, Dataset, modelo, entrenamiento, evaluación y Grad-CAM.
- `models/` — pesos exportados (`.pt` / `.onnx`, ignorado en Git).
