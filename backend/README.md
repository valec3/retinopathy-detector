# RetinaLens — Backend API (FastAPI)

API REST de inferencia construida con una **arquitectura en capas estándar de la industria** para servicios de visión por computadora / ML, lista para desplegarse gratis en **Hugging Face Spaces (Docker · CPU Basic: 2 vCPU, 16 GB RAM)**.

## Arquitectura de carpetas

```text
backend/
├── app/
│   ├── main.py                      # Factory FastAPI, lifespan (carga del modelo una vez), CORS
│   ├── dependencies.py              # Inyección de dependencias (get_inference_service)
│   ├── core/
│   │   ├── config.py                # Variables de entorno validadas con Pydantic BaseSettings
│   │   └── logging.py               # Logging estructurado hacia stdout
│   ├── api/v1/
│   │   ├── router.py                # Agrupación de rutas v1
│   │   └── endpoints/
│   │       ├── health.py            # GET /api/v1/health (y alias /health)
│   │       └── predict.py           # POST /api/v1/predict (y alias /predict)
│   ├── schemas/
│   │   └── prediction.py            # Contratos Pydantic v2 (N clases dinámicas)
│   └── services/
│       ├── preprocessing.py         # Decodificación, validación RGB y resize base
│       ├── inference.py             # Patrón Strategy: MockRetinaModel ↔ PyTorchRetinaModel
│       └── explainability.py        # Interfaz Grad-CAM lista para el Paso 3
├── tests/
│   └── test_api.py                  # Pruebas automatizadas con pytest
├── Dockerfile                       # Usuario no-root + puerto 7860 (Hugging Face Spaces)
├── requirements.txt                 # Base ligera (FastAPI, Pydantic, Pillow, pytest)
├── requirements-ml.txt              # Dependencias pesadas (PyTorch, timm, OpenCV) para Paso 3
└── .env.example
```

## Ejecutar en local

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --port 7860
```

- Documentación interactiva Swagger: `http://localhost:7860/docs`
- Health check: `http://localhost:7860/api/v1/health`

## Ejecutar pruebas

```bash
pytest -v
```

## Conectar con el Frontend (Vue 3)

En `frontend/.env`:

```env
VITE_USE_MOCK=false
VITE_API_URL=http://localhost:7860
```

## Despliegue gratuito en Hugging Face Spaces

1. Crea un Space nuevo con SDK **Docker** y hardware **CPU Basic (FREE)**.
2. Sube el contenido de `backend/` (`app/`, `Dockerfile`, `requirements.txt`).
3. Configura en *Variables and secrets* del Space: `CORS_ORIGINS=https://tu-app.amplifyapp.com`.
4. Copia la URL pública del Space (`https://usuario-espacio.hf.space`) y úsala como `VITE_API_URL` en AWS Amplify.
