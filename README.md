# RetinaLens — Detección de Retinopatía con CNN

Monorepo dividido en tres módulos independientes para facilitar el desarrollo por fases y el despliegue **100% gratuito**:

| Módulo | Tecnología | Despliegue gratuito | Estado |
| :--- | :--- | :--- | :--- |
| **`frontend/`** | Vue 3 + Vite + CSS | AWS Amplify Básico (\$0/mes) | En desarrollo (Paso 1) |
| **`backend/`** | FastAPI + PyTorch/ONNX (Docker) | Hugging Face Spaces CPU Basic (\$0/mes) | Pendiente (Paso 2) |
| **`data/`** | PyTorch + `timm` + OpenCV + Albumentations | Entrenamiento en Kaggle / Colab (GPU gratis) | Pendiente (Paso 3) |

## Estructura

```text
retinopathy-detector/
├── frontend/     # Interfaz web Vue 3 (actualmente con API mock dinámica)
├── backend/      # API REST FastAPI (lista para implementar en Paso 2)
└── data/         # Datasets, preprocesamiento, notebooks y entrenamiento PyTorch (Paso 3)
```

## Ejecutar el Frontend en local

```bash
cd frontend
npm install
npm run dev
```

Por defecto corre en **modo mock** (sin necesitar el backend). Para conectar al backend real cuando esté listo:

```bash
cp .env.example .env
# Define VITE_USE_MOCK=false y VITE_API_URL=https://tu-space.hf.space
```

## Nota importante

Esta aplicación es una herramienta de apoyo y demostración técnica. **No reemplaza el criterio ni el diagnóstico de un profesional oftalmológico.**
