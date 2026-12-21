/**
 * Fuente centralizada de datos para el portafolio RetinaLens.
 *
 * IMPORTANTE:
 * Mientras no se haya entrenado el modelo real en PyTorch (Paso 3),
 * estos valores son ILUSTRATIVOS para mostrar el funcionamiento completo
 * de la interfaz, los gráficos y la matriz de confusión.
 *
 * Cuando tengas el modelo entrenado, solo reemplaza este objeto con
 * el JSON exportado por `data/src/evaluate.py` (funciona con cualquier
 * número de clases).
 */
export const IS_ILLUSTRATIVE_DATA = true

export const projectOverview = {
  name: 'RetinaLens',
  tagline: 'Detección asistida de retinopatía a partir de imágenes de fondo de ojo',
  summary:
    'Proyecto integral de visión por computadora orientado al apoyo en el tamizaje de retinopatía mediante redes neuronales convolucionales (PyTorch), explicabilidad visual (Grad-CAM) y una arquitectura web desplegable sin costo.',
  quickSpecs: [
    { label: 'Modelado ML', value: 'PyTorch · timm · Grad-CAM' },
    { label: 'API e Inferencia', value: 'FastAPI · Docker · ONNX' },
    { label: 'Interfaz Web', value: 'Vue 3 · Vite · CSS' },
    { label: 'Costo de Hosting', value: '$0 / mes (AWS + HF)' },
  ],
  highlights: [
    'Diseño independiente del número de clases (configurable desde el backend).',
    'Preprocesamiento específico para fondo de ojo (recorte circular y contraste CLAHE).',
    'Interpretabilidad clínica mediante mapas de calor Grad-CAM sobre lesiones.',
    'Separación clara en tres módulos: Frontend, Backend y Data/ML.',
  ],
}

export const metricsSummary = [
  {
    key: 'qwk',
    label: 'QWK (Kappa)',
    value: '0.842',
    raw: 0.842,
    note: 'Acuerdo ordinal (estándar clínico)',
    emphasis: true,
  },
  {
    key: 'auc',
    label: 'AUC-ROC Macro',
    value: '0.946',
    raw: 0.946,
    note: 'Capacidad de discriminación global',
  },
  {
    key: 'f1',
    label: 'F1-Score Macro',
    value: '0.818',
    raw: 0.818,
    note: 'Balance precisión / sensibilidad',
  },
  {
    key: 'sensitivity',
    label: 'Sensibilidad',
    value: '83.4%',
    raw: 0.834,
    note: 'Tasa de verdaderos positivos',
  },
  {
    key: 'specificity',
    label: 'Especificidad',
    value: '93.1%',
    raw: 0.931,
    note: 'Tasa de verdaderos negativos',
  },
  {
    key: 'accuracy',
    label: 'Exactitud',
    value: '85.2%',
    raw: 0.852,
    note: 'Aciertos sobre el set de prueba',
  },
]

export const classMetrics = [
  { id: 'c0', label: 'Clase A (ej. Sin hallazgos)', precision: 0.91, recall: 0.94, f1: 0.92, support: 360 },
  { id: 'c1', label: 'Clase B (ej. Leve / Moderada)', precision: 0.78, recall: 0.74, f1: 0.76, support: 210 },
  { id: 'c2', label: 'Clase C (ej. Severa / Referible)', precision: 0.76, recall: 0.79, f1: 0.77, support: 150 },
]

/**
 * Matriz de confusión:
 * Filas = etiqueta real, Columnas = predicción del modelo.
 */
export const confusionMatrixData = {
  labels: ['Clase A', 'Clase B', 'Clase C'],
  matrix: [
    [338, 17, 5],
    [26, 155, 29],
    [7, 25, 118],
  ],
}

export const trainingCurves = [
  { epoch: 1, trainLoss: 1.08, valLoss: 1.02, trainScore: 0.52, valScore: 0.56 },
  { epoch: 2, trainLoss: 0.89, valLoss: 0.84, trainScore: 0.63, valScore: 0.65 },
  { epoch: 3, trainLoss: 0.76, valLoss: 0.74, trainScore: 0.69, valScore: 0.69 },
  { epoch: 4, trainLoss: 0.65, valLoss: 0.66, trainScore: 0.74, valScore: 0.73 },
  { epoch: 5, trainLoss: 0.57, valLoss: 0.60, trainScore: 0.78, valScore: 0.76 },
  { epoch: 6, trainLoss: 0.51, valLoss: 0.55, trainScore: 0.80, valScore: 0.78 },
  { epoch: 7, trainLoss: 0.46, valLoss: 0.51, trainScore: 0.82, valScore: 0.80 },
  { epoch: 8, trainLoss: 0.42, valLoss: 0.48, trainScore: 0.84, valScore: 0.81 },
  { epoch: 9, trainLoss: 0.38, valLoss: 0.46, trainScore: 0.86, valScore: 0.82 },
  { epoch: 10, trainLoss: 0.35, valLoss: 0.45, trainScore: 0.87, valScore: 0.83 },
  { epoch: 11, trainLoss: 0.32, valLoss: 0.44, trainScore: 0.89, valScore: 0.84 },
  { epoch: 12, trainLoss: 0.30, valLoss: 0.44, trainScore: 0.90, valScore: 0.84 },
]

export const rocCurves = [
  {
    name: 'Clase A',
    auc: 0.97,
    color: '#0f6b6b',
    points: [
      [0.0, 0.0], [0.02, 0.58], [0.05, 0.79], [0.10, 0.89],
      [0.18, 0.94], [0.30, 0.97], [0.55, 0.99], [1.0, 1.0],
    ],
  },
  {
    name: 'Clase B',
    auc: 0.92,
    color: '#3c7a99',
    points: [
      [0.0, 0.0], [0.04, 0.42], [0.09, 0.65], [0.16, 0.78],
      [0.28, 0.87], [0.45, 0.93], [0.70, 0.97], [1.0, 1.0],
    ],
  },
  {
    name: 'Clase C',
    auc: 0.95,
    color: '#c27b2b',
    points: [
      [0.0, 0.0], [0.03, 0.50], [0.07, 0.74], [0.13, 0.85],
      [0.24, 0.92], [0.40, 0.96], [0.65, 0.99], [1.0, 1.0],
    ],
  },
]

export const methodologySteps = [
  {
    step: '01',
    title: 'Datos y partición sin fuga',
    description:
      'Inspección exploratoria (EDA), limpieza de imágenes defectuosas y división estratificada en entrenamiento, validación y prueba respetando IDs de paciente cuando existan.',
  },
  {
    step: '02',
    title: 'Preprocesamiento retiniano',
    description:
      'Recorte automático del círculo ocular para eliminar bordes negros y mejora de contraste local (Ben Graham / CLAHE en canal verde) para resaltar lesiones vasculares.',
  },
  {
    step: '03',
    title: 'Aumento de datos controlado',
    description:
      'Transformaciones geométricas y fotométricas suaves (rotación, flips, brillo/contraste) con Albumentations para mejorar la generalización sin distorsionar microaneurismas.',
  },
  {
    step: '04',
    title: 'CNN con Transfer Learning',
    description:
      'Ajuste fino progresivo de arquitecturas preentrenadas en PyTorch/timm (ej. EfficientNet o ResNet), incorporando pesos por clase o Focal Loss ante el desbalanceo.',
  },
  {
    step: '05',
    title: 'Evaluación y explicabilidad',
    description:
      'Validación con QWK, AUC-ROC, F1, sensibilidad y especificidad. Generación de mapas Grad-CAM para verificar que el modelo atiende regiones retinianas relevantes.',
  },
  {
    step: '06',
    title: 'Exportación y API REST',
    description:
      'Conversión del mejor checkpoint a formato ligero (PyTorch/ONNX) servido mediante FastAPI y Docker para inferencia confiable en CPU sin costos de servidor.',
  },
]

export const experimentConfig = [
  { param: 'Framework ML', value: 'PyTorch + timm' },
  { param: 'Arquitectura candidata', value: 'EfficientNet-B0 / B3 · ResNet50' },
  { param: 'Tamaño de entrada', value: 'Por definir (224×224 – 512×512 px)' },
  { param: 'Número de clases', value: 'Dinámico (aún por definir)' },
  { param: 'Función de pérdida', value: 'Cross-Entropy ponderada / Focal Loss' },
  { param: 'Explicabilidad', value: 'Grad-CAM sobre la última capa conv' },
  { param: 'Métrica principal', value: 'QWK · Macro F1 · AUC-ROC' },
  { param: 'Entorno de entrenamiento', value: 'Kaggle Notebooks / Google Colab (GPU)' },
]

export const articleSection = {
  status: 'Borrador en preparación',
  title: 'Sistema explicable basado en redes neuronales convolucionales para el tamizaje asistido de retinopatía',
  authors: 'Equipo / Autor — RetinaLens',
  abstract:
    'La detección temprana de alteraciones retinianas es fundamental para prevenir la pérdida visual irreversible. Este trabajo presenta el diseño y evaluación de un pipeline modular de visión por computadora capaz de clasificar fotografías de fondo de ojo y generar mapas de atención visual (Grad-CAM) que apoyan la interpretación clínica. El sistema prioriza la reproducibilidad, la independencia respecto al esquema de clases y la accesibilidad mediante despliegue web en infraestructura gratuita.',
  keyFindings: [
    'El preprocesamiento enfocado en contraste local (canal verde / CLAHE) permite destacar estructuras finas como microaneurismas y exudados.',
    'La combinación de métricas ordinales (QWK) junto con sensibilidad por clase evita conclusiones engañosas en conjuntos desbalanceados.',
    'Separar la capa de presentación (Vue 3) del motor de inferencia (FastAPI + Docker) facilita actualizar modelos sin modificar la interfaz.',
  ],
  limitations: [
    'Los resultados numéricos visibles actualmente en esta página son ilustrativos hasta completar el entrenamiento con datos reales.',
    'El prototipo no ha sido sometido a validación clínica prospectiva y no sustituye el diagnóstico de un oftalmólogo certificado.',
    'El rendimiento puede variar frente a cámaras de fondo de ojo distintas o imágenes con artefactos severos de iluminación.',
  ],
  references: [
    'Selvaraju, R. R. et al. (2017). Grad-CAM: Visual Explanations from Deep Networks via Gradient-based Localization. ICCV.',
    'Tan, M. & Le, Q. (2019). EfficientNet: Rethinking Model Scaling for Convolutional Neural Networks. ICML.',
    'Graham, B. (2015). Kaggle Diabetic Retinopathy Detection Competition Report.',
    'Gulshan, V. et al. (2016). Development and Validation of a Deep Learning Algorithm for Detection of Diabetic Retinopathy. JAMA.',
  ],
  bibtex: `@misc{retinalens2026,
  title  = {RetinaLens: Sistema explicable basado en CNN para deteccion asistida de retinopatia},
  author = {Autor RetinaLens},
  year   = {2026},
  note   = {Borrador en preparacion}
}`,
}

export const architectureLayers = [
  {
    layer: 'Frontend · Paso 1',
    platform: 'GitHub Pages ($0/mes, sin tarjeta)',
    stack: 'Vue 3 · Vite · GitHub Actions',
    details: 'SPA estática publicada automáticamente desde la rama main con HTTPS incluido. Contiene el portafolio completo y la demo interactiva.',
    status: 'Completado',
  },
  {
    layer: 'Backend · Paso 2',
    platform: 'Hugging Face Spaces ($0/mes)',
    stack: 'FastAPI · Docker · Puerto 7860',
    details: 'CPU Basic con 2 vCPU y 16 GB de RAM gratuitos. Ejecuta el preprocesamiento, la inferencia PyTorch/ONNX y la generación de Grad-CAM.',
    status: 'Próximo',
  },
  {
    layer: 'Data & ML · Paso 3',
    platform: 'Kaggle / Google Colab (GPU gratis)',
    stack: 'PyTorch · timm · Albumentations · OpenCV',
    details: 'Pipeline reproducible de EDA, partición sin fuga, entrenamiento, métricas clínicas y exportación de pesos hacia el backend.',
    status: 'Planificado',
  },
]
