<script setup>
import { ref, computed } from 'vue'

const props = defineProps({
  originalUrl: { type: String, required: true },
  gradcamSrc: { type: String, default: null },
})

const mode = ref('original')
const sliderPos = ref(50)

const formattedGradcam = computed(() => {
  if (!props.gradcamSrc) return null
  if (props.gradcamSrc.startsWith('data:')) return props.gradcamSrc
  return `data:image/png;base64,${props.gradcamSrc}`
})
</script>

<template>
  <div class="viewer">
    <div class="viewer-bar">
      <span class="viewer-label">Inspección visual</span>
      <div class="segmented" role="tablist" aria-label="Modo de visualización">
        <button
          id="view-original-tab"
          type="button"
          role="tab"
          :aria-selected="mode === 'original'"
          class="seg-btn"
          :class="{ active: mode === 'original' }"
          @click="mode = 'original'"
        >
          Original
        </button>
        <button
          id="view-gradcam-tab"
          type="button"
          role="tab"
          :aria-selected="mode === 'gradcam'"
          class="seg-btn"
          :class="{ active: mode === 'gradcam' }"
          @click="mode = 'gradcam'"
        >
          Grad-CAM
        </button>
        <button
          id="view-compare-tab"
          type="button"
          role="tab"
          :aria-selected="mode === 'compare'"
          class="seg-btn"
          :class="{ active: mode === 'compare' }"
          @click="mode = 'compare'"
        >
          Comparar
        </button>
      </div>
    </div>

    <div v-if="mode === 'original'" class="frame single">
      <img :src="originalUrl" alt="Imagen original de la retina" />
    </div>

    <div v-else-if="mode === 'gradcam'" class="frame single">
      <img
        v-if="formattedGradcam"
        :src="formattedGradcam"
        alt="Mapa de calor Grad-CAM sobre la retina"
      />
      <div v-else class="gradcam-empty">
        <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
          <circle cx="12" cy="12" r="9" />
          <path d="M12 8v4" />
          <path d="M12 16h.01" />
        </svg>
        <p class="gradcam-empty-title">Mapa Grad-CAM no disponible</p>
        <p class="gradcam-empty-sub">
          El mapa de calor se genera junto con la inferencia del modelo CNN en el servidor.
        </p>
      </div>
    </div>

    <!-- Comparador interactivo con cortina deslizante -->
    <div v-else-if="formattedGradcam" class="slider-compare">
      <div class="slider-stage">
        <img :src="originalUrl" alt="Imagen original" class="slider-img" />
        <div class="slider-overlay" :style="{ clipPath: `inset(0 ${100 - sliderPos}% 0 0)` }">
          <img :src="formattedGradcam" alt="Mapa de atención Grad-CAM" class="slider-img" />
        </div>
        <div class="slider-divider" :style="{ left: `${sliderPos}%` }">
          <span class="slider-handle" aria-hidden="true">↔</span>
        </div>
        <input
          v-model="sliderPos"
          type="range"
          min="0"
          max="100"
          class="slider-input"
          aria-label="Deslizar para comparar Original y Grad-CAM"
        />
      </div>
      <div class="slider-labels">
        <span>Grad-CAM</span>
        <span>Original</span>
      </div>
    </div>

    <div v-else class="compare-grid">
      <figure class="compare-item">
        <div class="frame">
          <img :src="originalUrl" alt="Imagen original" />
        </div>
        <figcaption>Original</figcaption>
      </figure>
      <figure class="compare-item">
        <div class="frame">
          <div class="gradcam-empty compact">
            <p class="gradcam-empty-title">Grad-CAM</p>
            <p class="gradcam-empty-sub">Disponible con inferencia real</p>
          </div>
        </div>
        <figcaption>Grad-CAM</figcaption>
      </figure>
    </div>
  </div>
</template>

<style scoped>
.viewer {
  margin-top: 20px;
  padding-top: 18px;
  border-top: 1px solid var(--border);
}

.viewer-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 12px;
  flex-wrap: wrap;
}

.viewer-label {
  font-size: 13px;
  font-weight: 600;
  color: var(--ink);
}

.frame {
  background: var(--surface-optical);
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  overflow: hidden;
  display: flex;
  align-items: center;
  justify-content: center;
  aspect-ratio: 4 / 3;
}

.frame.single {
  aspect-ratio: 16 / 10;
}

.frame img {
  max-width: 100%;
  max-height: 100%;
  width: auto;
  height: auto;
  object-fit: contain;
}

.compare-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 10px;
}

.compare-item {
  margin: 0;
}

.compare-item figcaption {
  margin-top: 6px;
  font-size: 12px;
  color: var(--ink-muted);
  text-align: center;
}

/* Interactive Curtain Slider */
.slider-stage {
  position: relative;
  border-radius: var(--radius-sm);
  overflow: hidden;
  background: var(--surface-optical);
  border: 1px solid var(--border);
  aspect-ratio: 16 / 10;
}

.slider-img {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  object-fit: contain;
}

.slider-overlay {
  position: absolute;
  inset: 0;
}

.slider-divider {
  position: absolute;
  top: 0;
  bottom: 0;
  width: 2px;
  background: #4285f4;
  box-shadow: 0 0 12px rgba(66, 133, 244, 0.9);
  pointer-events: none;
  transform: translateX(-50%);
}

.slider-handle {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  width: 30px;
  height: 30px;
  border-radius: 50%;
  background: #4285f4;
  color: #fff;
  font-size: 13px;
  font-weight: 700;
  display: grid;
  place-items: center;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.6);
}

.slider-input {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  opacity: 0;
  cursor: ew-resize;
}

.slider-labels {
  display: flex;
  justify-content: space-between;
  font-size: 11.5px;
  color: var(--ink-muted);
  margin-top: 6px;
}

.gradcam-empty {
  padding: 20px;
  text-align: center;
  color: var(--ink-secondary);
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 6px;
}

.gradcam-empty.compact {
  padding: 12px;
}

.gradcam-empty-title {
  margin: 0;
  font-size: 13px;
  font-weight: 600;
  color: var(--ink);
}

.gradcam-empty-sub {
  margin: 0;
  font-size: 12px;
  color: var(--ink-muted);
  max-width: 260px;
}

@media (max-width: 520px) {
  .compare-grid {
    grid-template-columns: 1fr;
  }
}
</style>
