<script setup>
import { ref, computed, onMounted, onBeforeUnmount } from 'vue'
import ImageUploader from './components/ImageUploader.vue'
import ResultPanel from './components/ResultPanel.vue'
import AnalysisHistory from './components/AnalysisHistory.vue'
import MetricsSection from './components/MetricsSection.vue'
import MethodologySection from './components/MethodologySection.vue'
import ArticleSection from './components/ArticleSection.vue'
import ArchitectureSection from './components/ArchitectureSection.vue'
import { projectOverview } from './data/projectData.js'
import { analyzeRetinaImage, checkApiHealth, isMockMode } from './services/api.js'

const selectedFile = ref(null)
const previewUrl = ref('')
const result = ref(null)
const loading = ref(false)
const error = ref('')
const mockMode = isMockMode()
const apiStatus = ref(mockMode ? 'demo' : 'checking') // 'demo' | 'checking' | 'online' | 'offline'

const history = ref([])
const activeHistoryId = ref('')

const scrollProgress = ref(0)
const isScrolled = ref(false)
const activeSection = ref('resumen')
const mobileMenuOpen = ref(false)

// Interactive 3D parallax state for hero optical lens
const tiltX = ref(0)
const tiltY = ref(0)
const baseUrl = import.meta.env.BASE_URL

const navItems = [
  { id: 'demo', href: '#demo', label: 'Demo' },
  { id: 'metricas', href: '#metricas', label: 'Métricas' },
  { id: 'metodologia', href: '#metodologia', label: 'Metodología' },
  { id: 'articulo', href: '#articulo', label: 'Artículo' },
  { id: 'arquitectura', href: '#arquitectura', label: 'Arquitectura' },
]

const statusLabel = computed(() => {
  if (apiStatus.value === 'online') return 'API conectada'
  if (apiStatus.value === 'offline') return 'API sin conexión'
  if (apiStatus.value === 'checking') return 'Verificando API…'
  return 'Demo interactiva'
})

function closeMobileMenu() {
  mobileMenuOpen.value = false
}

const lensTransform = computed(() => ({
  transform: `perspective(1100px) rotateX(${tiltX.value.toFixed(2)}deg) rotateY(${tiltY.value.toFixed(2)}deg)`,
}))

function onHeroMouseMove(event) {
  const rect = event.currentTarget.getBoundingClientRect()
  const px = (event.clientX - rect.left) / rect.width - 0.5
  const py = (event.clientY - rect.top) / rect.height - 0.5
  tiltY.value = px * 16
  tiltX.value = -py * 16
}

function resetHeroTilt() {
  tiltX.value = 0
  tiltY.value = 0
}

function onScroll() {
  const doc = document.documentElement
  const scrollTop = window.scrollY || doc.scrollTop
  const maxScroll = Math.max(doc.scrollHeight - window.innerHeight, 1)
  scrollProgress.value = Math.min(100, Math.max(0, (scrollTop / maxScroll) * 100))
  isScrolled.value = scrollTop > 24

  const sectionIds = ['arquitectura', 'articulo', 'metodologia', 'metricas', 'demo', 'resumen']
  for (const id of sectionIds) {
    const el = document.getElementById(id)
    if (el) {
      const top = el.getBoundingClientRect().top
      if (top <= 220) {
        activeSection.value = id
        break
      }
    }
  }
}

function isUrlInHistory(url) {
  return history.value.some((h) => h.previewUrl === url)
}

function revokePreview() {
  if (previewUrl.value && previewUrl.value.startsWith('blob:') && !isUrlInHistory(previewUrl.value)) {
    URL.revokeObjectURL(previewUrl.value)
  }
}

function handleFileSelected(file) {
  revokePreview()
  selectedFile.value = file
  previewUrl.value = URL.createObjectURL(file)
  result.value = null
  error.value = ''
  activeHistoryId.value = ''
}

function handleClear() {
  revokePreview()
  selectedFile.value = null
  previewUrl.value = ''
  result.value = null
  error.value = ''
  activeHistoryId.value = ''
}

function handleSelectHistory(entry) {
  revokePreview()
  selectedFile.value = entry.file
  previewUrl.value = entry.previewUrl
  result.value = entry.result
  error.value = ''
  activeHistoryId.value = entry.id
}

function handleClearHistory() {
  for (const entry of history.value) {
    if (entry.previewUrl && entry.previewUrl.startsWith('blob:') && entry.previewUrl !== previewUrl.value) {
      URL.revokeObjectURL(entry.previewUrl)
    }
  }
  history.value = []
  activeHistoryId.value = ''
}

async function handleUseSample() {
  try {
    error.value = ''
    const response = await fetch(`${baseUrl}sample-retina.jpg`)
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
    const response = await analyzeRetinaImage(selectedFile.value)
    result.value = response
    if (!mockMode) apiStatus.value = 'online'

    const entryId = response.request_id || `${Date.now()}`
    const newEntry = {
      id: entryId,
      file: selectedFile.value,
      fileName: selectedFile.value.name,
      previewUrl: previewUrl.value,
      result: response,
    }
    history.value = [newEntry, ...history.value.filter((h) => h.id !== entryId)].slice(0, 5)
    activeHistoryId.value = entryId
  } catch (err) {
    result.value = null
    error.value = err.message || 'Ocurrió un error al analizar la imagen.'
    if (!mockMode && err.message?.includes('conectar')) apiStatus.value = 'offline'
  } finally {
    loading.value = false
  }
}

onMounted(async () => {
  window.addEventListener('scroll', onScroll, { passive: true })
  onScroll()
  if (!mockMode) {
    try {
      await checkApiHealth()
      apiStatus.value = 'online'
    } catch {
      apiStatus.value = 'offline'
    }
  }
})

onBeforeUnmount(() => {
  window.removeEventListener('scroll', onScroll)
  for (const entry of history.value) {
    if (entry.previewUrl && entry.previewUrl.startsWith('blob:')) {
      URL.revokeObjectURL(entry.previewUrl)
    }
  }
  revokePreview()
})
</script>

<template>
  <div class="app-shell">
    <!-- Barra de progreso de scroll -->
    <div class="scroll-progress" :style="{ width: `${scrollProgress}%` }" aria-hidden="true"></div>

    <!-- Header flotante glassmorphic -->
    <header class="app-header" :class="{ 'is-scrolled': isScrolled }">
      <div class="header-inner">
        <a href="#resumen" class="brand">
          <div class="brand-mark" aria-hidden="true">
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
              <circle cx="12" cy="12" r="8.5" />
              <circle cx="12" cy="12" r="3" />
              <path d="M12 2.5v3M12 18.5v3M2.5 12h3M18.5 12h3" />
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
            :class="{ 'is-active': activeSection === item.id }"
          >
            {{ item.label }}
          </a>
        </nav>

        <div class="header-right">
          <div class="env-indicator" :class="{ 'is-live': apiStatus === 'online', 'is-offline': apiStatus === 'offline' }">
            <span class="env-dot" aria-hidden="true"></span>
            <span class="env-text">{{ statusLabel }}</span>
          </div>

          <button
            id="mobile-menu-btn"
            type="button"
            class="mobile-menu-btn"
            :aria-expanded="mobileMenuOpen"
            aria-label="Abrir menú de navegación"
            @click="mobileMenuOpen = !mobileMenuOpen"
          >
            <svg v-if="!mobileMenuOpen" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round">
              <path d="M4 7h16M4 12h16M4 17h16" />
            </svg>
            <svg v-else width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round">
              <path d="M18 6 6 18M6 6l12 12" />
            </svg>
          </button>
        </div>
      </div>

      <transition name="mobile-nav">
        <nav v-if="mobileMenuOpen" class="mobile-drawer" aria-label="Menú móvil">
          <a
            v-for="item in navItems"
            :key="`m-${item.href}`"
            :href="item.href"
            class="mobile-nav-link"
            :class="{ 'is-active': activeSection === item.id }"
            @click="closeMobileMenu"
          >
            {{ item.label }}
          </a>
        </nav>
      </transition>
    </header>

    <main>
      <!-- Hero cinematográfico estilo lanzamiento de producto -->
      <section
        id="resumen"
        class="hero-stage"
        @mousemove="onHeroMouseMove"
        @mouseleave="resetHeroTilt"
      >
        <div class="hero-ambient" aria-hidden="true"></div>
        <div class="container hero-container">
          <div class="hero-grid">
            <div class="hero-copy">
              <h1 class="hero-title hero-enter d1">
                Precisión óptica.<br />
                <span class="hero-accent">Inteligencia retinal.</span>
              </h1>
              <p class="hero-summary hero-enter d2">
                {{ projectOverview.summary }}
              </p>

              <div class="hero-actions hero-enter d3">
                <a href="#demo" class="btn btn-primary hero-cta">
                  <span>Probar demo en vivo</span>
                  <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                    <path d="M5 12h14" />
                    <path d="m12 5 7 7-7 7" />
                  </svg>
                </a>
                <a href="#metricas" class="btn btn-secondary hero-cta">Explorar métricas</a>
              </div>

              <dl class="hero-specs hero-enter d4">
                <div v-for="spec in projectOverview.quickSpecs" :key="spec.label" class="spec-item">
                  <dt>{{ spec.label }}</dt>
                  <dd class="mono">{{ spec.value }}</dd>
                </div>
              </dl>
            </div>

            <!-- Centro óptico interactivo 3D -->
            <div class="hero-visual hero-enter d2" aria-hidden="true">
              <div class="lens-assembly" :style="lensTransform">
                <div class="lens-glow"></div>
                <div class="lens-ring ring-outer"></div>
                <div class="lens-ring ring-dashed"></div>
                <div class="lens-core">
                  <img
                    :src="`${baseUrl}sample-retina.jpg`"
                    alt=""
                    class="lens-image"
                  />
                  <div class="lens-scan-beam"></div>
                  <div class="lens-reticle"></div>
                </div>

                <!-- Etiquetas HUD minimalistas -->
                <div class="hud-chip chip-tl mono">
                  <span class="hud-dot blue"></span>
                  CNN · PyTorch
                </div>
                <div class="hud-chip chip-br mono">
                  <span class="hud-dot green"></span>
                  Grad-CAM Ready
                </div>
              </div>
            </div>
          </div>

          <a href="#demo" class="scroll-cue" aria-label="Desplazarse hacia la demo">
            <span class="scroll-mouse"><span class="scroll-wheel"></span></span>
            <span>Desliza para explorar</span>
          </a>
        </div>
      </section>

      <!-- Demo interactiva -->
      <section id="demo" class="section section-demo" aria-labelledby="demo-title">
        <div class="container">
          <div class="section-head">
            <div>
              <span class="section-kicker">Escáner en vivo</span>
              <h2 id="demo-title" class="section-title">Demo interactiva</h2>
              <p class="section-desc">
                Sube una fotografía de fondo de ojo o carga la imagen de referencia para probar la
                predicción y explorar la vista comparativa.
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
              :file-name="selectedFile?.name || ''"
            />
          </div>

          <AnalysisHistory
            :items="history"
            :active-id="activeHistoryId"
            @select="handleSelectHistory"
            @clear="handleClearHistory"
          />
        </div>
      </section>

      <!-- Métricas, gráficos y matriz de confusión -->
      <MetricsSection />

      <!-- Metodología interactiva y APTOS 2019 -->
      <MethodologySection />

      <!-- Artículo / Resumen científico -->
      <ArticleSection />

      <!-- Arquitectura tecnológica -->
      <ArchitectureSection />

      <!-- Aviso médico -->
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
              Tanto las métricas como las predicciones mostradas actualmente son ilustrativas mientras
              se consolidan los resultados finales del modelo en PyTorch.
            </p>
          </aside>
        </div>
      </section>
    </main>

    <footer class="app-footer">
      <div class="container footer-inner">
        <span>RetinaLens · Detección asistida de retinopatía</span>
        <span class="mono">Vue 3 · FastAPI · PyTorch · APTOS 2019</span>
      </div>
    </footer>
  </div>
</template>

<style scoped>
/* Hero Stage */
.hero-stage {
  position: relative;
  min-height: 100svh;
  display: flex;
  align-items: center;
  padding: 112px 0 42px;
  overflow: hidden;
  border-bottom: 1px solid var(--border);
}

.hero-ambient {
  position: absolute;
  inset: -10% -10% auto;
  height: 110%;
  pointer-events: none;
  background:
    radial-gradient(circle 480px at 72% 46%, rgba(66, 133, 244, 0.22), transparent 68%),
    radial-gradient(circle 360px at 22% 30%, rgba(36, 193, 224, 0.12), transparent 70%),
    radial-gradient(circle 300px at 80% 75%, rgba(52, 168, 83, 0.1), transparent 72%);
  filter: blur(20px);
}

.hero-container {
  position: relative;
  z-index: 2;
}

.hero-grid {
  display: grid;
  grid-template-columns: minmax(0, 1.15fr) minmax(0, 0.85fr);
  gap: 56px;
  align-items: center;
}

.hero-title {
  margin: 0 0 20px;
  font-size: clamp(42px, 5.8vw, 72px);
  font-weight: 700;
  letter-spacing: -0.042em;
  line-height: 1.03;
  color: #ffffff;
}

.hero-accent {
  color: #8ab4f8;
}

.hero-summary {
  margin: 0 0 32px;
  font-size: clamp(15.5px, 1.35vw, 18px);
  line-height: 1.62;
  color: var(--ink-secondary);
  max-width: 560px;
}

.hero-actions {
  display: flex;
  gap: 14px;
  flex-wrap: wrap;
}

.hero-cta {
  text-decoration: none;
  height: 48px;
  padding: 0 28px;
  font-size: 14.5px;
}

.hero-specs {
  margin: 44px 0 0;
  padding-top: 24px;
  border-top: 1px solid rgba(255, 255, 255, 0.1);
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 18px 24px;
  max-width: 520px;
}

.spec-item dt {
  font-size: 11px;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  color: var(--ink-muted);
  margin-bottom: 4px;
}

.spec-item dd {
  margin: 0;
  font-size: 13.5px;
  font-weight: 500;
  color: var(--ink);
}

/* Centro óptico interactivo 3D */
.hero-visual {
  display: flex;
  align-items: center;
  justify-content: center;
}

.lens-assembly {
  position: relative;
  width: min(400px, 82vw);
  aspect-ratio: 1 / 1;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: transform 0.2s cubic-bezier(0.22, 1, 0.36, 1);
  transform-style: preserve-3d;
}

.lens-glow {
  position: absolute;
  inset: 4%;
  border-radius: 50%;
  background: radial-gradient(circle, rgba(66, 133, 244, 0.35) 0%, transparent 66%);
  filter: blur(28px);
  animation: breathe 5s ease-in-out infinite;
}

@keyframes breathe {
  0%, 100% { transform: scale(0.95); opacity: 0.75; }
  50% { transform: scale(1.06); opacity: 1; }
}

.lens-ring {
  position: absolute;
  border-radius: 50%;
  pointer-events: none;
}

.ring-outer {
  inset: 0;
  border: 1px solid rgba(138, 180, 248, 0.28);
  box-shadow: inset 0 0 40px rgba(66, 133, 244, 0.1);
}

.ring-dashed {
  inset: 5.5%;
  border: 1.5px dashed rgba(66, 133, 244, 0.42);
  animation: orbit-spin 32s linear infinite;
}

@keyframes orbit-spin {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

.lens-core {
  position: relative;
  width: 78%;
  aspect-ratio: 1 / 1;
  border-radius: 50%;
  overflow: hidden;
  background: #020305;
  border: 2px solid rgba(255, 255, 255, 0.16);
  box-shadow:
    0 0 0 10px rgba(10, 14, 20, 0.72),
    0 24px 64px rgba(0, 0, 0, 0.85),
    0 0 50px rgba(66, 133, 244, 0.28);
}

.lens-image {
  width: 100%;
  height: 100%;
  object-fit: cover;
  filter: contrast(1.08) saturate(1.1);
}

.lens-scan-beam {
  position: absolute;
  left: 0;
  right: 0;
  height: 36%;
  background: linear-gradient(
    to bottom,
    transparent,
    rgba(66, 133, 244, 0.08) 65%,
    rgba(102, 163, 255, 0.42) 98%,
    rgba(255, 255, 255, 0.85) 100%
  );
  animation: hero-scan 4.2s ease-in-out infinite;
  pointer-events: none;
}

@keyframes hero-scan {
  0% { transform: translateY(-110%); opacity: 0; }
  12% { opacity: 1; }
  88% { opacity: 1; }
  100% { transform: translateY(280%); opacity: 0; }
}

.lens-reticle {
  position: absolute;
  inset: 22%;
  border-radius: 50%;
  border: 1px solid rgba(255, 255, 255, 0.18);
  pointer-events: none;
}

.hud-chip {
  position: absolute;
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 8px 14px;
  border-radius: var(--radius-pill);
  font-size: 11.5px;
  font-weight: 500;
  color: #f5f7fa;
  background: rgba(12, 16, 24, 0.82);
  backdrop-filter: blur(14px);
  border: 1px solid rgba(255, 255, 255, 0.16);
  box-shadow: 0 12px 28px rgba(0, 0, 0, 0.55);
  white-space: nowrap;
}

.chip-tl {
  top: 8%;
  left: -4%;
  animation: float-a 5.5s ease-in-out infinite;
}

.chip-br {
  bottom: 10%;
  right: -4%;
  animation: float-b 6s ease-in-out infinite;
}

@keyframes float-a {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-7px); }
}

@keyframes float-b {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(7px); }
}

.hud-dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
}

.hud-dot.blue {
  background: #4285f4;
  box-shadow: 0 0 8px #4285f4;
}

.hud-dot.green {
  background: #34a853;
  box-shadow: 0 0 8px #34a853;
}

/* Staggered hero entrance */
.hero-enter {
  opacity: 0;
  transform: translateY(22px);
  animation: hero-rise 0.85s cubic-bezier(0.22, 1, 0.36, 1) forwards;
}

.d1 { animation-delay: 0.08s; }
.d2 { animation-delay: 0.18s; }
.d3 { animation-delay: 0.28s; }
.d4 { animation-delay: 0.38s; }

@keyframes hero-rise {
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

/* Scroll cue */
.scroll-cue {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  margin-top: 48px;
  text-decoration: none;
  font-size: 12px;
  color: var(--ink-muted);
  transition: color 0.2s ease;
}

.scroll-cue:hover {
  color: var(--ink);
}

.scroll-mouse {
  width: 20px;
  height: 30px;
  border-radius: 99px;
  border: 1.5px solid rgba(255, 255, 255, 0.28);
  display: flex;
  justify-content: center;
  padding-top: 5px;
}

.scroll-wheel {
  width: 2.5px;
  height: 6px;
  border-radius: 99px;
  background: #8ab4f8;
  animation: wheel-drop 1.8s ease-in-out infinite;
}

@keyframes wheel-drop {
  0% { transform: translateY(0); opacity: 1; }
  100% { transform: translateY(8px); opacity: 0; }
}

.section-demo {
  background:
    radial-gradient(ellipse 65% 45% at 50% 0%, rgba(66, 133, 244, 0.08), transparent 70%),
    var(--bg-elevated);
  border-bottom: 1px solid var(--border);
}

.disclaimer-section {
  padding: 28px 0 48px;
  background: var(--bg);
}

.header-right {
  display: flex;
  align-items: center;
  gap: 8px;
}

.mobile-menu-btn {
  display: none;
  width: 36px;
  height: 36px;
  border-radius: 50%;
  border: 1px solid rgba(255, 255, 255, 0.14);
  background: rgba(255, 255, 255, 0.06);
  color: #f5f7fa;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  flex-shrink: 0;
}

.mobile-drawer {
  pointer-events: auto;
  max-width: 1040px;
  margin: 8px auto 0;
  padding: 10px;
  border-radius: var(--radius-md);
  background: rgba(10, 14, 20, 0.96);
  backdrop-filter: blur(22px);
  -webkit-backdrop-filter: blur(22px);
  border: 1px solid rgba(255, 255, 255, 0.14);
  box-shadow: 0 20px 44px rgba(0, 0, 0, 0.72);
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.mobile-nav-link {
  text-decoration: none;
  color: var(--ink-secondary);
  font-size: 14px;
  font-weight: 500;
  padding: 11px 14px;
  border-radius: var(--radius-sm);
  transition: background-color 0.16s ease, color 0.16s ease;
}

.mobile-nav-link:hover,
.mobile-nav-link.is-active {
  background: rgba(66, 133, 244, 0.18);
  color: #ffffff;
}

.mobile-nav-enter-active,
.mobile-nav-leave-active {
  transition: opacity 0.18s ease, transform 0.18s ease;
}

.mobile-nav-enter-from,
.mobile-nav-leave-to {
  opacity: 0;
  transform: translateY(-8px);
}

@media (max-width: 960px) {
  .mobile-menu-btn {
    display: inline-flex;
  }

  .hero-stage {
    min-height: auto;
    padding: 98px 0 48px;
  }

  .hero-grid {
    grid-template-columns: 1fr;
    gap: 40px;
    text-align: center;
  }

  .hero-title {
    font-size: clamp(36px, 7.5vw, 56px);
  }

  .hero-summary {
    margin-left: auto;
    margin-right: auto;
    font-size: 15.5px;
  }

  .hero-actions {
    justify-content: center;
  }

  .hero-specs {
    margin-left: auto;
    margin-right: auto;
    text-align: left;
    margin-top: 34px;
  }

  .lens-assembly {
    width: min(340px, 78vw);
  }

  .chip-tl {
    top: 4%;
    left: -2%;
  }

  .chip-br {
    bottom: 6%;
    right: -2%;
  }

  .scroll-cue {
    display: flex;
    justify-content: center;
    margin-top: 36px;
  }
}

@media (max-width: 600px) {
  .env-text {
    font-size: 11px;
  }

  .hero-stage {
    padding: 88px 0 40px;
  }

  .hero-title {
    font-size: clamp(32px, 8.8vw, 44px);
    line-height: 1.07;
    margin-bottom: 16px;
  }

  .hero-summary {
    font-size: 14.5px;
    margin-bottom: 24px;
  }

  .hero-actions {
    flex-direction: column;
    align-items: stretch;
    gap: 10px;
  }

  .hero-cta {
    width: 100%;
    height: 46px;
    padding: 0 20px;
  }

  .hero-specs {
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 14px 16px;
    margin-top: 28px;
    padding-top: 18px;
  }

  .spec-item dd {
    font-size: 12.5px;
  }

  .lens-assembly {
    width: min(290px, 80vw);
  }

  .hud-chip {
    font-size: 10.5px;
    padding: 6px 10px;
  }

  .chip-tl {
    top: 0;
    left: 0;
  }

  .chip-br {
    bottom: 2%;
    right: 0;
  }

  .scroll-cue {
    margin-top: 28px;
  }
}

@media (max-width: 400px) {
  .env-indicator {
    padding: 6px 8px;
  }

  .env-text {
    display: none;
  }

  .hero-specs {
    grid-template-columns: 1fr;
    text-align: center;
  }

  .lens-assembly {
    width: min(255px, 82vw);
  }

  .hud-chip {
    display: none;
  }
}
</style>
