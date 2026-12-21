<script setup>
import { ref, onBeforeUnmount } from 'vue'
import ImageUploader from './components/ImageUploader.vue'
import ResultPanel from './components/ResultPanel.vue'
import MetricsSection from './components/MetricsSection.vue'
import MethodologySection from './components/MethodologySection.vue'
import ArticleSection from './components/ArticleSection.vue'
import ArchitectureSection from './components/ArchitectureSection.vue'
import { projectOverview } from './data/projectData.js'
import { analyzeRetinaImage, isMockMode } from './services/api.js'

const selectedFile = ref(null)
const previewUrl = ref('')
const result = ref(null)
const loading = ref(false)
const error = ref('')
const mockMode = isMockMode()

const navItems = [
  { href: '#demo', label: 'Demo' },
  { href: '#metricas', label: 'Métricas' },
  { href: '#metodologia', label: 'Metodología' },
  { href: '#articulo', label: 'Artículo' },
  { href: '#arquitectura', label: 'Arquitectura' },
]

function revokePreview() {
  if (previewUrl.value && previewUrl.value.startsWith('blob:')) {
    URL.revokeObjectURL(previewUrl.value)
  }
}

function handleFileSelected(file) {
  revokePreview()
  selectedFile.value = file
  previewUrl.value = URL.createObjectURL(file)
  result.value = null
  error.value = ''
}

function handleClear() {
  revokePreview()
  selectedFile.value = null
  previewUrl.value = ''
  result.value = null
  error.value = ''
}

async function handleUseSample() {
  try {
    error.value = ''
    const response = await fetch(`${import.meta.env.BASE_URL}sample-retina.jpg`)
    if (!response.ok) throw new Error('No se pudo cargar la imagen de ejemplo.')
    const blob = await response.blob()
    const file = new File([blob], 'sample-retina.jpg', { type: blob.type || 'image/jpeg' })
    handleFileSelected(file)
  } catch (err) {
    error.value = err.message || 'No se pudo cargar la imagen de ejemplo.'
  }
}

async function handleAnalyze() {
  if (!selectedFile.value || loading.value) return
  loading.value = true
  error.value = ''
  try {
    result.value = await analyzeRetinaImage(selectedFile.value)
  } catch (err) {
    result.value = null
    error.value = err.message || 'Ocurrió un error al analizar la imagen.'
  } finally {
    loading.value = false
  }
}

onBeforeUnmount(revokePreview)
</script>

<template>
  <div class="app-shell">
    <header class="app-header">
      <div class="container header-inner">
        <a href="#resumen" class="brand">
          <div class="brand-mark" aria-hidden="true">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <circle cx="12" cy="12" r="9" />
              <circle cx="12" cy="12" r="3" />
              <path d="M12 3v3M12 18v3M3 12h3M18 12h3" />
            </svg>
          </div>
          <span class="brand-name">{{ projectOverview.name }}</span>
        </a>

        <nav class="header-nav" aria-label="Secciones del proyecto">
          <a
            v-for="item in navItems"
            :key="item.href"
            :href="item.href"
            class="nav-link"
          >
            {{ item.label }}
          </a>
        </nav>

        <div class="env-indicator" :class="{ 'is-live': !mockMode }">
          <span class="env-dot" aria-hidden="true"></span>
          <span>{{ mockMode ? 'Vista previa (mock)' : 'API conectada' }}</span>
        </div>
      </div>
    </header>

    <main>
      <!-- Hero / Resumen general autocontenido -->
      <section id="resumen" class="hero-section">
        <div class="container">
          <div class="hero-grid">
            <div>
              <h1 class="hero-title">{{ projectOverview.tagline }}</h1>
              <p class="hero-summary">{{ projectOverview.summary }}</p>

              <div class="hero-actions">
                <a href="#demo" class="btn btn-primary">Probar demo interactiva</a>
                <a href="#metricas" class="btn btn-secondary">Ver métricas y matriz</a>
              </div>
            </div>

            <aside class="hero-highlights" aria-label="Puntos clave del proyecto">
              <span class="highlights-title">Resumen ejecutivo</span>
              <ul>
                <li v-for="point in projectOverview.highlights" :key="point">{{ point }}</li>
              </ul>
            </aside>
          </div>

          <dl class="specs-strip">
            <div v-for="spec in projectOverview.quickSpecs" :key="spec.label" class="spec-item">
              <dt>{{ spec.label }}</dt>
              <dd class="mono">{{ spec.value }}</dd>
            </div>
          </dl>
        </div>
      </section>

      <!-- Demo interactiva -->
      <section id="demo" class="section section-demo" aria-labelledby="demo-title">
        <div class="container">
          <div class="section-head">
            <div>
              <span class="section-kicker">Prueba en vivo</span>
              <h2 id="demo-title" class="section-title">Demo interactiva</h2>
              <p class="section-desc">
                Sube una fotografía de fondo de ojo o usa la imagen de muestra incluida para probar
                el flujo completo de predicción y comparación visual.
              </p>
            </div>
          </div>

          <div class="workspace-grid">
            <ImageUploader
              :file="selectedFile"
              :preview-url="previewUrl"
              :loading="loading"
              @file-selected="handleFileSelected"
              @clear="handleClear"
              @analyze="handleAnalyze"
              @use-sample="handleUseSample"
            />

            <ResultPanel
              :result="result"
              :loading="loading"
              :error="error"
              :preview-url="previewUrl"
            />
          </div>
        </div>
      </section>

      <!-- Métricas, gráficos y matriz de confusión -->
      <MetricsSection />

      <!-- Metodología -->
      <MethodologySection />

      <!-- Artículo / Resumen científico -->
      <ArticleSection />

      <!-- Arquitectura y despliegue gratuito -->
      <ArchitectureSection />

      <!-- Aviso médico final -->
      <section class="disclaimer-section">
        <div class="container">
          <aside class="disclaimer" style="margin-top: 0;" role="note">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
              <path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3Z" />
              <path d="M12 9v4" />
              <path d="M12 17h.01" />
            </svg>
            <p style="margin: 0;">
              <strong>Aviso importante:</strong> {{ projectOverview.name }} es un portafolio
              técnico y herramienta educativa de apoyo; <strong>no constituye un diagnóstico médico</strong>.
              Tanto las métricas como las predicciones mostradas actualmente son ilustrativas hasta
              completar el entrenamiento en PyTorch e integrar el backend real.
            </p>
          </aside>
        </div>
      </section>
    </main>

    <footer class="app-footer">
      <div class="container footer-inner">
        <span>RetinaLens · Portafolio autocontenido (Vue 3 + Vite)</span>
        <span class="mono">Frontend desplegado en GitHub Pages ($0/mes, sin tarjeta)</span>
      </div>
    </footer>
  </div>
</template>

<style scoped>
.hero-section {
  background: var(--surface);
  border-bottom: 1px solid var(--border);
  padding: 52px 0 36px;
  scroll-margin-top: 64px;
}

.hero-grid {
  display: grid;
  grid-template-columns: minmax(0, 1.35fr) minmax(0, 0.85fr);
  gap: 36px;
  align-items: center;
}

.hero-title {
  margin: 0 0 14px;
  font-size: clamp(28px, 3.6vw, 40px);
  font-weight: 700;
  letter-spacing: -0.032em;
  line-height: 1.14;
  color: var(--ink);
}

.hero-summary {
  margin: 0 0 24px;
  font-size: 15.5px;
  line-height: 1.6;
  color: var(--ink-secondary);
  max-width: 610px;
}

.hero-actions {
  display: flex;
  gap: 12px;
  flex-wrap: wrap;
}

.hero-actions .btn {
  text-decoration: none;
}

.hero-highlights {
  background: var(--surface-subtle);
  border: 1px solid var(--border);
  border-radius: var(--radius-md);
  padding: 20px 22px;
}

.highlights-title {
  display: block;
  font-size: 11.5px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  color: var(--accent-ink);
  margin-bottom: 10px;
}

.hero-highlights ul {
  margin: 0;
  padding-left: 16px;
  display: flex;
  flex-direction: column;
  gap: 8px;
  font-size: 13px;
  color: var(--ink-secondary);
  line-height: 1.48;
}

.specs-strip {
  margin: 34px 0 0;
  padding-top: 22px;
  border-top: 1px solid var(--border);
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 16px;
}

.spec-item dt {
  font-size: 11.5px;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.03em;
  color: var(--ink-muted);
  margin-bottom: 4px;
}

.spec-item dd {
  margin: 0;
  font-size: 13px;
  font-weight: 600;
  color: var(--ink);
}

.section-demo {
  background: var(--surface-subtle);
  border-bottom: 1px solid var(--border);
}

.disclaimer-section {
  padding: 28px 0 40px;
  background: var(--bg);
}

@media (max-width: 920px) {
  .hero-grid {
    grid-template-columns: 1fr;
    gap: 24px;
  }

  .specs-strip {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .header-nav {
    display: none;
  }
}

@media (max-width: 560px) {
  .hero-section {
    padding: 36px 0 28px;
  }

  .specs-strip {
    grid-template-columns: 1fr;
  }
}
</style>
