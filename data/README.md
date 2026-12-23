# RetinaLens — Módulo `data/` (PyTorch + APTOS 2019)

Pipeline modular de ciencia de datos, entrenamiento y evaluación en **PyTorch** preparado para ejecutarse en **Kaggle Notebooks (GPU gratuita)** sin necesidad de descargar datos ni entrenar en tu máquina local.

## Estructura

```text
data/
├── notebooks/
│   └── train_aptos_kaggle.ipynb   # Notebook listo para importar/ejecutar en Kaggle
├── src/
│   ├── config.py                  # TrainConfig y esquemas de clases (multiclass / binary / referable)
│   ├── preprocessing.py           # Recorte circular, Ben Graham y CLAHE opcional
│   ├── dataset.py                 # Split estratificado, Dataset PyTorch y Albumentations
│   ├── model.py                   # Factory CNN con timm + exportación .pt y .onnx
│   ├── train.py                   # Loop de entrenamiento (AMP, class weights, cosine LR, QWK)
│   ├── evaluate.py                # Métricas clínicas + exportación metrics.json / labels.json
│   └── gradcam.py                 # Mapas de atención visual Grad-CAM en PyTorch
├── raw/                           # Ignorado en Git
├── processed/                     # Ignorado en Git
├── splits/                        # Ignorado en Git
├── models/                        # Ignorado en Git (coloca aquí los pesos descargados de Kaggle)
└── requirements.txt
```

## Cómo ejecutarlo en Kaggle (GPU gratis)

1. Ve a **Kaggle → Code → New Notebook**.
2. En el panel derecho (**Settings → Accelerator**), activa **GPU T4 x2** (o **P100**).
3. Haz clic en **Add Input → Competitions** y añade **`APTOS 2019 Blindness Detection`**.
4. Importa [train_aptos_kaggle.ipynb](notebooks/train_aptos_kaggle.ipynb) (`File → Import Notebook`) o copia sus celdas en orden.
5. En la celda de configuración elige `class_mode`:
   - `"multiclass"` — 5 clases estándar (`0–4`)
   - `"binary"` — 2 clases (`Sin retinopatía` vs `Con retinopatía`)
   - `"referable"` — 2 clases clínicas (`No referible 0-1` vs `Referible 2-4`)
6. Ejecuta todas las celdas. Al finalizar, descarga de `/kaggle/working/outputs/`:
   - `best_model.pt` / `best_model.onnx` → para conectar en `backend/`
   - `labels.json` → nombres de las clases activas
   - `metrics.json` → métricas reales, matriz de confusión y curvas listas para el portafolio (`frontend/`)
   - `gradcam_sample.png` → ejemplo visual de explicabilidad
