/**
 * Datos centralizados del portafolio RetinaLens.
 *
 * Nota: mientras se consolidan los resultados finales sobre APTOS 2019,
 * las métricas, curvas y matriz son valores de referencia ilustrativos.
 * El esquema está preparado para cualquier número de clases.
 */
export const IS_ILLUSTRATIVE_DATA = true

export const projectOverview = {
  name: 'RetinaLens',
  tagline: 'Detección asistida de retinopatía a partir de imágenes de fondo de ojo',
  summary:
    'Proyecto integral de visión por computadora orientado al apoyo en el tamizaje de retinopatía diabética mediante redes neuronales convolucionales (PyTorch), explicabilidad visual (Grad-CAM) y una arquitectura web modular.',
  quickSpecs: [
    { label: 'Modelado ML', value: 'PyTorch · timm · Grad-CAM' },
    { label: 'Dataset', value: 'APTOS 2019 (Kaggle)' },
    { label: 'API e Inferencia', value: 'FastAPI · Docker · ONNX' },
    { label: 'Interfaz Web', value: 'Vue 3 · Vite · MD3' },
  ],
  highlights: [
    'Arquitectura adaptable a distintos esquemas de clasificación (binario o multiclase).',
    'Preprocesamiento específico para fondo de ojo (recorte circular y contraste CLAHE).',
    'Interpretabilidad visual mediante mapas de calor Grad-CAM sobre regiones de interés.',
    'Separación limpia en tres módulos: Frontend, Backend y Data/ML.',
  ],
}

export const datasetInfo = {
  name: 'APTOS 2019 Blindness Detection',
  source: 'Kaggle · Aravind Eye Hospital (India)',
  url: 'https://www.kaggle.com/competitions/aptos2019-blindness-detection',
  description:
    'Conjunto público de fotografías de fondo de ojo capturadas en entornos clínicos con distintas cámaras y condiciones de iluminación. Constituye una referencia estándar para evaluar modelos de detección y graduación de retinopatía diabética.',
  facts: [
    { label: 'Modalidad', value: 'Fotografía de retina (RGB)' },
    { label: 'Origen', value: 'Clínicas oftalmológicas reales' },
    { label: 'Desafío clave', value: 'Desbalanceo de clases y ruido' },
    { label: 'Validación', value: 'Partición estratificada' },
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
  { id: 'c0', label: 'Clase A (referencia)', precision: 0.91, recall: 0.94, f1: 0.92, support: 360 },
  { id: 'c1', label: 'Clase B (referencia)', precision: 0.78, recall: 0.74, f1: 0.76, support: 210 },
  { id: 'c2', label: 'Clase C (referencia)', precision: 0.76, recall: 0.79, f1: 0.77, support: 150 },
]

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
    color: '#1a73e8',
    points: [
      [0.0, 0.0], [0.02, 0.58], [0.05, 0.79], [0.10, 0.89],
      [0.18, 0.94], [0.30, 0.97], [0.55, 0.99], [1.0, 1.0],
    ],
  },
  {
    name: 'Clase B',
    auc: 0.92,
    color: '#1e8e3e',
    points: [
      [0.0, 0.0], [0.04, 0.42], [0.09, 0.65], [0.16, 0.78],
      [0.28, 0.87], [0.45, 0.93], [0.70, 0.97], [1.0, 1.0],
    ],
  },
  {
    name: 'Clase C',
    auc: 0.95,
    color: '#f9ab00',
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
      'Inspección exploratoria (EDA) sobre APTOS 2019, limpieza de muestras defectuosas y división estratificada en entrenamiento, validación y prueba.',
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
      'Conversión del mejor checkpoint a formato ligero (PyTorch/ONNX) servido mediante FastAPI y Docker para inferencia reproducible en producción.',
  },
]

export const experimentConfig = [
  { param: 'Dataset principal', value: 'APTOS 2019 (Kaggle)' },
  { param: 'Framework ML', value: 'PyTorch + timm' },
  { param: 'Arquitecturas candidatas', value: 'EfficientNet-B0 / B3 · ResNet50' },
  { param: 'Tamaño de entrada', value: 'Configurable (224×224 – 512×512 px)' },
  { param: 'Esquema de clases', value: 'Dinámico (adaptable desde el modelo)' },
  { param: 'Función de pérdida', value: 'Cross-Entropy ponderada / Focal Loss' },
  { param: 'Explicabilidad', value: 'Grad-CAM (última capa convolucional)' },
  { param: 'Métrica principal', value: 'QWK · Macro F1 · AUC-ROC' },
]

export const articleSection = {
  status: 'En preparación',
  title: 'Sistema explicable basado en redes neuronales convolucionales para el tamizaje asistido de retinopatía',
  authors: 'RetinaLens Research',
  abstract:
    'La detección temprana de alteraciones retinianas es fundamental para prevenir la pérdida visual irreversible. Este trabajo presenta el diseño y evaluación de un pipeline modular de visión por computadora capaz de clasificar fotografías de fondo de ojo del conjunto APTOS 2019 y generar mapas de atención visual (Grad-CAM) que apoyan la interpretación clínica. La arquitectura prioriza la reproducibilidad, la interpretabilidad y el desacoplamiento entre la capa web y el motor de inferencia.',
  keyFindings: [
    'El preprocesamiento enfocado en contraste local (canal verde / CLAHE) permite destacar estructuras finas como microaneurismas y exudados.',
    'La combinación de métricas ordinales (QWK) junto con sensibilidad por clase evita conclusiones engañosas en conjuntos desbalanceados.',
    'Separar la capa de presentación (Vue 3) del motor de inferencia (FastAPI + Docker) facilita iterar y evaluar nuevos modelos sin modificar la interfaz.',
  ],
  limitations: [
    'Los resultados numéricos visibles actualmente son ilustrativos mientras se consolidan las métricas finales del entrenamiento.',
    'El prototipo no ha sido sometido a validación clínica prospectiva y no sustituye el diagnóstico de un oftalmólogo certificado.',
    'El rendimiento puede variar frente a cámaras de fondo de ojo distintas o imágenes con artefactos severos de iluminación.',
  ],
  references: [
    'APTOS 2019 Blindness Detection Dataset — Kaggle / Aravind Eye Hospital.',
    'Selvaraju, R. R. et al. (2017). Grad-CAM: Visual Explanations from Deep Networks via Gradient-based Localization. ICCV.',
    'Tan, M. & Le, Q. (2019). EfficientNet: Rethinking Model Scaling for Convolutional Neural Networks. ICML.',
    'Graham, B. (2015). Kaggle Diabetic Retinopathy Detection Competition Report.',
    'Gulshan, V. et al. (2016). Development and Validation of a Deep Learning Algorithm for Detection of Diabetic Retinopathy. JAMA.',
  ],
  bibtex: `@misc{retinalens2026,
  title  = {RetinaLens: Sistema explicable basado en CNN para deteccion asistida de retinopatia},
  author = {RetinaLens},
  year   = {2026},
  note   = {Evaluacion basada en APTOS 2019}
}`,
}

export const architectureLayers = [
  {
    layer: 'Frontend',
    platform: 'Vue 3 · Vite · Material Design 3',
    stack: 'HTML · CSS · JavaScript · SVG',
    details:
      'Interfaz web responsiva que integra el resumen técnico, visualizaciones interactivas (matriz de confusión, ROC, curvas de entrenamiento) y demo de predicción.',
  },
  {
    layer: 'Backend & API',
    platform: 'FastAPI · Docker · ONNX Runtime',
    stack: 'REST API · Pydantic v2 · Pillow',
    details:
      'Servicio desacoplado de inferencia con validación de imágenes, arquitectura en capas, contrato dinámico de clases y generación de mapas de atención Grad-CAM.',
  },
  {
    layer: 'Data & ML',
    platform: 'PyTorch · timm · OpenCV',
    stack: 'Albumentations · scikit-learn · APTOS 2019',
    details:
      'Pipeline reproducible de exploración, preprocesamiento retiniano, entrenamiento con transfer learning, evaluación clínica y exportación de pesos.',
  },
]
