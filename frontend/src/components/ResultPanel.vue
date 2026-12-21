<script setup>
import { computed } from 'vue'
import GradCamViewer from './GradCamViewer.vue'

const props = defineProps({
  result: { type: Object, default: null },
  loading: { type: Boolean, default: false },
  error: { type: String, default: '' },
  previewUrl: { type: String, default: '' },
})

const sortedPredictions = computed(() => {
  if (!props.result?.predictions?.length) return []
  return [...props.result.predictions].sort((a, b) => b.probability - a.probability)
})

function toPercent(value) {
  return `${(Number(value || 0) * 100).toFixed(1)}%`
}
</script>

<template>
  <section class="panel" aria-labelledby="results-title" aria-live="polite">
    <div class="panel-header">
      <h2 id="results-title" class="panel-title">Resultado del análisis</h2>
      <span v-if="result" class="panel-hint mono">
        {{ result.predictions.length }} clases
      </span>
    </div>

    <!-- Estado de error -->
    <div v-if="error" class="state-box is-error" role="alert">
      <p class="state-title">No se pudo completar el análisis</p>
      <p class="state-sub">{{ error }}</p>
    </div>

    <!-- Estado de carga -->
    <div v-else-if="loading" class="state-box">
      <div class="loader-ring" aria-hidden="true"></div>
      <p class="state-title">Evaluando imagen de retina…</p>
      <p class="state-sub">Calculando probabilidades por clase y preparando la vista de inspección.</p>
    </div>

    <!-- Estado inicial vacío -->
    <div v-else-if="!result" class="state-box">
      <div class="empty-icon" aria-hidden="true">
        <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">
          <path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7-10-7-10-7Z" />
          <circle cx="12" cy="12" r="3" />
        </svg>
      </div>
      <p class="state-title">Esperando una imagen</p>
      <p class="state-sub">
        Sube una fotografía de fondo de ojo (o carga la imagen de ejemplo) y presiona
        <strong>Analizar imagen</strong>.
      </p>
    </div>

    <!-- Estado con resultados dinámicos -->
    <div v-else class="result-body">
      <div class="top-prediction">
        <div>
          <span class="meta-label">Predicción principal</span>
          <p class="top-label">{{ result.top_prediction?.label }}</p>
        </div>
        <div class="top-score mono">
          {{ toPercent(result.top_prediction?.confidence) }}
        </div>
      </div>

      <div class="distribution">
        <span class="meta-label">Distribución de probabilidades</span>
        <ul class="prob-list">
          <li
            v-for="(item, index) in sortedPredictions"
            :key="item.label"
            class="prob-item"
          >
            <div class="prob-row">
              <span class="prob-name" :class="{ 'is-top': index === 0 }">
                {{ item.label }}
              </span>
              <span class="prob-val mono">{{ toPercent(item.probability) }}</span>
            </div>
            <div class="prob-track" role="progressbar" :aria-valuenow="Math.round(item.probability * 100)" aria-valuemin="0" aria-valuemax="100">
              <div
                class="prob-fill"
                :class="{ 'is-top': index === 0 }"
                :style="{ width: `${Math.max(item.probability * 100, 1)}%` }"
              ></div>
            </div>
          </li>
        </ul>
      </div>

      <GradCamViewer
        v-if="previewUrl"
        :original-url="previewUrl"
        :gradcam-src="result.gradcam_image_base64"
      />

      <div class="result-meta mono">
        <span>Modelo: {{ result.model_version }}</span>
        <span>Latencia: {{ result.inference_ms }} ms</span>
      </div>
    </div>
  </section>
</template>

<style scoped>
.state-box {
  min-height: 310px;
  border-radius: var(--radius-md);
  background: var(--surface-subtle);
  border: 1px solid var(--border);
  padding: 36px 24px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  text-align: center;
  gap: 8px;
}

.state-box.is-error {
  background: var(--danger-soft);
  border-color: #ebcaca;
}

.empty-icon {
  width: 44px;
  height: 44px;
  border-radius: 12px;
  background: var(--surface);
  border: 1px solid var(--border);
  color: var(--ink-secondary);
  display: grid;
  place-items: center;
  margin-bottom: 6px;
}

.loader-ring {
  width: 28px;
  height: 28px;
  border: 2.5px solid var(--border);
  border-top-color: var(--accent);
  border-radius: 50%;
  animation: spin 0.75s linear infinite;
  margin-bottom: 6px;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

.state-title {
  margin: 0;
  font-size: 14.5px;
  font-weight: 600;
  color: var(--ink);
}

.state-box.is-error .state-title {
  color: var(--danger);
}

.state-sub {
  margin: 0;
  font-size: 13px;
  color: var(--ink-muted);
  max-width: 310px;
}

.top-prediction {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 16px;
  padding: 16px 18px;
  border-radius: var(--radius-sm);
  background: var(--accent-soft);
  border: 1px solid var(--accent-border);
}

.meta-label {
  display: block;
  font-size: 11.5px;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  color: var(--ink-muted);
  margin-bottom: 4px;
}

.top-prediction .meta-label {
  color: var(--accent-ink);
}

.top-label {
  margin: 0;
  font-size: 18px;
  font-weight: 600;
  letter-spacing: -0.015em;
  color: var(--ink);
}

.top-score {
  font-size: 28px;
  font-weight: 600;
  line-height: 1;
  color: var(--accent-ink);
}

.distribution {
  margin-top: 20px;
}

.prob-list {
  list-style: none;
  padding: 0;
  margin: 10px 0 0;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.prob-row {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 5px;
}

.prob-name {
  font-size: 13.5px;
  color: var(--ink-secondary);
}

.prob-name.is-top {
  font-weight: 600;
  color: var(--ink);
}

.prob-val {
  font-size: 12.5px;
  color: var(--ink-secondary);
}

.prob-track {
  width: 100%;
  height: 8px;
  border-radius: 999px;
  background: var(--surface-muted);
  overflow: hidden;
}

.prob-fill {
  height: 100%;
  border-radius: 999px;
  background: #9aa0a6;
  transition: width 0.35s ease;
}

.prob-fill.is-top {
  background: var(--accent);
}

.result-meta {
  margin-top: 16px;
  padding-top: 12px;
  border-top: 1px solid var(--border);
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  font-size: 11.5px;
  color: var(--ink-muted);
  flex-wrap: wrap;
}
</style>
