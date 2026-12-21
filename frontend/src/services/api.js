const API_BASE_URL = (import.meta.env.VITE_API_URL || '').replace(/\/$/, '')
const USE_MOCK = String(import.meta.env.VITE_USE_MOCK ?? 'true').toLowerCase() !== 'false'

export function isMockMode() {
  return USE_MOCK || !API_BASE_URL
}

/**
 * Simula la respuesta del backend con un contrato dinámico
 * (compatible con cualquier número de clases cuando se entrene el modelo).
 */
async function mockAnalyzeRetina(file) {
  const start = performance.now()
  await new Promise((resolve) => setTimeout(resolve, 950))

  // Distribución reproducible basada en el tamaño/nombre del archivo
  const seed = (file.size + file.name.length) % 100
  const raw = [
    42 + (seed % 34),
    18 + ((seed * 3) % 24),
    8 + ((seed * 7) % 16),
  ]
  const total = raw.reduce((acc, v) => acc + v, 0)
  const probs = raw.map((v) => v / total)

  const labels = [
    'Clase A (provisional)',
    'Clase B (provisional)',
    'Clase C (provisional)',
  ]

  const predictions = labels
    .map((label, i) => ({
      label,
      probability: Number(probs[i].toFixed(4)),
    }))
    .sort((a, b) => b.probability - a.probability)

  return {
    model_version: 'mock-v0 (sin entrenar)',
    inference_ms: Math.round(performance.now() - start),
    top_prediction: {
      label: predictions[0].label,
      confidence: predictions[0].probability,
    },
    predictions,
    gradcam_image_base64: null,
  }
}

/**
 * Envía la imagen al backend FastAPI (POST /predict) o usa modo mock.
 * @param {File} file
 */
export async function analyzeRetinaImage(file) {
  if (isMockMode()) {
    return mockAnalyzeRetina(file)
  }

  const formData = new FormData()
  formData.append('file', file)

  const response = await fetch(`${API_BASE_URL}/predict`, {
    method: 'POST',
    body: formData,
  })

  if (!response.ok) {
    let detail = `Error del servidor (${response.status})`
    try {
      const errData = await response.json()
      if (errData?.detail) detail = errData.detail
    } catch {
      // Mantiene mensaje por defecto si la respuesta no es JSON
    }
    throw new Error(detail)
  }

  return response.json()
}

/**
 * Verifica el estado del backend real (GET /health).
 */
export async function checkApiHealth() {
  if (isMockMode()) {
    return { status: 'mock', model_loaded: false }
  }
  const response = await fetch(`${API_BASE_URL}/health`)
  if (!response.ok) {
    throw new Error(`API no disponible (${response.status})`)
  }
  return response.json()
}
