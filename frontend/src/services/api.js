const API_BASE_URL = (import.meta.env.VITE_API_URL || '').replace(/\/$/, '')
const USE_MOCK = String(import.meta.env.VITE_USE_MOCK ?? 'true').toLowerCase() !== 'false'

export function isMockMode() {
  return USE_MOCK || !API_BASE_URL
}

/**
 * Estima métricas básicas de calidad en navegador para el modo demo.
 */
async function estimateClientImageQuality(file) {
  return new Promise((resolve) => {
    const url = URL.createObjectURL(file)
    const img = new Image()
    img.onload = () => {
      const width = img.naturalWidth
      const height = img.naturalHeight
      const aspectRatio = Number((width / Math.max(height, 1)).toFixed(2))
      const notes = []
      if (width < 224 || height < 224) {
        notes.push('Resolución baja (< 224 px): puede afectar la precisión.')
      }

      // Muestreo rápido en canvas pequeño para brillo y contraste real
      let brightness = 118.0
      let contrast = 48.0
      try {
        const canvas = document.createElement('canvas')
        canvas.width = 64
        canvas.height = 64
        const ctx = canvas.getContext('2d')
        ctx.drawImage(img, 0, 0, 64, 64)
        const { data } = ctx.getImageData(0, 0, 64, 64)
        const lum = []
        for (let i = 0; i < data.length; i += 4) {
          lum.push(0.299 * data[i] + 0.587 * data[i + 1] + 0.114 * data[i + 2])
        }
        const mean = lum.reduce((a, b) => a + b, 0) / lum.length
        const variance = lum.reduce((a, b) => a + (b - mean) ** 2, 0) / lum.length
        brightness = Number(mean.toFixed(1))
        contrast = Number(Math.sqrt(variance).toFixed(1))
      } catch {
        // Conserva valores por defecto si canvas no está disponible
      }

      if (brightness < 32) notes.push('Imagen muy oscura: verifica la iluminación.')
      else if (brightness > 215) notes.push('Imagen sobreexpuesta: podría perder detalle.')
      if (contrast < 18) notes.push('Contraste bajo: se recomienda mejorar la captura.')

      const status = notes.length ? 'warning' : 'ok'
      if (!notes.length) notes.push('Condiciones adecuadas de resolución, brillo y contraste.')

      URL.revokeObjectURL(url)
      resolve({
        width,
        height,
        aspect_ratio: aspectRatio,
        brightness,
        contrast,
        status,
        notes,
      })
    }
    img.onerror = () => {
      URL.revokeObjectURL(url)
      resolve(null)
    }
    img.src = url
  })
}

async function simulateAnalyzeRetina(file) {
  const start = performance.now()
  const [imageQuality] = await Promise.all([
    estimateClientImageQuality(file),
    new Promise((resolve) => setTimeout(resolve, 820)),
  ])

  const seed = (file.size + file.name.length) % 100
  const raw = [
    42 + (seed % 34),
    18 + ((seed * 3) % 24),
    8 + ((seed * 7) % 16),
  ]
  const total = raw.reduce((acc, v) => acc + v, 0)
  const probs = raw.map((v) => v / total)

  const labels = [
    'Clase A (referencia)',
    'Clase B (referencia)',
    'Clase C (referencia)',
  ]

  const predictions = labels
    .map((label, i) => ({
      label,
      probability: Number(probs[i].toFixed(4)),
    }))
    .sort((a, b) => b.probability - a.probability)

  return {
    request_id: `demo-${seed.toString(16).padStart(2, '0')}${Math.floor(Math.random() * 4096).toString(16).padStart(3, '0')}`,
    model_version: 'demo-simulada',
    inference_ms: Math.round(performance.now() - start),
    top_prediction: {
      label: predictions[0].label,
      confidence: predictions[0].probability,
    },
    predictions,
    image_quality: imageQuality,
    gradcam_image_base64: null,
  }
}

async function fetchWithTimeout(url, options = {}, timeoutMs = 20000) {
  const controller = new AbortController()
  const timer = setTimeout(() => controller.abort(), timeoutMs)
  try {
    return await fetch(url, { ...options, signal: controller.signal })
  } finally {
    clearTimeout(timer)
  }
}

export async function analyzeRetinaImage(file) {
  if (isMockMode()) {
    return simulateAnalyzeRetina(file)
  }

  const formData = new FormData()
  formData.append('file', file)

  let response
  try {
    response = await fetchWithTimeout(`${API_BASE_URL}/predict`, {
      method: 'POST',
      body: formData,
    })
  } catch (err) {
    if (err.name === 'AbortError') {
      throw new Error('La solicitud tardó demasiado. Intenta nuevamente en unos segundos.')
    }
    throw new Error('No se pudo conectar con el servidor de inferencia.')
  }

  if (!response.ok) {
    let detail = `Error del servidor (${response.status})`
    try {
      const errData = await response.json()
      if (errData?.detail) detail = errData.detail
    } catch {
      // Mantiene mensaje por defecto
    }
    throw new Error(detail)
  }

  return response.json()
}

export async function checkApiHealth() {
  if (isMockMode()) {
    return { status: 'demo', model_loaded: false }
  }
  const response = await fetchWithTimeout(`${API_BASE_URL}/health`, {}, 5000)
  if (!response.ok) {
    throw new Error(`API no disponible (${response.status})`)
  }
  return response.json()
}

export async function fetchModelInfo() {
  if (isMockMode()) return null
  const response = await fetchWithTimeout(`${API_BASE_URL}/model/info`, {}, 5000)
  if (!response.ok) return null
  return response.json()
}
