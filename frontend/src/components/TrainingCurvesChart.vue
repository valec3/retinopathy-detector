<script setup>
import { ref, computed } from 'vue'

const props = defineProps({
  data: { type: Array, required: true },
})

const mode = ref('loss') // 'loss' | 'score'
const hoveredIndex = ref(null)

const W = 520
const H = 250
const PAD = { top: 20, right: 20, bottom: 34, left: 44 }
const plotW = W - PAD.left - PAD.right
const plotH = H - PAD.top - PAD.bottom

const seriesKeys = computed(() =>
  mode.value === 'loss'
    ? { train: 'trainLoss', val: 'valLoss', trainLabel: 'Entrenamiento', valLabel: 'Validación', maxY: 1.2, minY: 0.2 }
    : { train: 'trainScore', val: 'valScore', trainLabel: 'Entrenamiento', valLabel: 'Validación', maxY: 1.0, minY: 0.45 }
)

const yTicks = computed(() => {
  const { minY, maxY } = seriesKeys.value
  const steps = 4
  const ticks = []
  for (let i = 0; i <= steps; i++) {
    const val = minY + ((maxY - minY) * i) / steps
    ticks.push(val)
  }
  return ticks
})

function xPos(idx) {
  if (props.data.length <= 1) return PAD.left
  return PAD.left + (idx / (props.data.length - 1)) * plotW
}

function yPos(val) {
  const { minY, maxY } = seriesKeys.value
  const t = (val - minY) / (maxY - minY || 1)
  return PAD.top + plotH - t * plotH
}

function buildPath(key) {
  return props.data
    .map((d, i) => `${i === 0 ? 'M' : 'L'} ${xPos(i).toFixed(1)} ${yPos(d[key]).toFixed(1)}`)
    .join(' ')
}

const trainPath = computed(() => buildPath(seriesKeys.value.train))
const valPath = computed(() => buildPath(seriesKeys.value.val))

const activePoint = computed(() => {
  if (hoveredIndex.value === null) return null
  return props.data[hoveredIndex.value]
})
</script>

<template>
  <article class="panel chart-card">
    <div class="chart-head">
      <div>
        <h3 class="panel-title">Curvas de entrenamiento</h3>
        <p class="chart-sub">Evolución por época en entrenamiento vs validación</p>
      </div>
      <div class="segmented" role="tablist" aria-label="Tipo de curva">
        <button
          id="curve-loss-btn"
          type="button"
          class="seg-btn"
          :class="{ active: mode === 'loss' }"
          @click="mode = 'loss'"
        >
          Pérdida
        </button>
        <button
          id="curve-score-btn"
          type="button"
          class="seg-btn"
          :class="{ active: mode === 'score' }"
          @click="mode = 'score'"
        >
          QWK / Score
        </button>
      </div>
    </div>

    <div class="svg-wrap" @mouseleave="hoveredIndex = null">
      <svg :viewBox="`0 0 ${W} ${H}`" class="chart-svg" role="img" aria-label="Gráfico de curvas de entrenamiento por época">
        <!-- Líneas horizontales de referencia -->
        <g v-for="tick in yTicks" :key="`y-${tick}`">
          <line
            :x1="PAD.left"
            :x2="W - PAD.right"
            :y1="yPos(tick)"
            :y2="yPos(tick)"
            stroke="#e6ebe7"
            stroke-width="1"
          />
          <text
            :x="PAD.left - 8"
            :y="yPos(tick) + 4"
            text-anchor="end"
            class="tick-text"
          >
            {{ tick.toFixed(2) }}
          </text>
        </g>

        <!-- Etiquetas eje X -->
        <g v-for="(d, i) in data" :key="`x-${d.epoch}`">
          <text
            v-if="i % 2 === 0 || i === data.length - 1"
            :x="xPos(i)"
            :y="H - 10"
            text-anchor="middle"
            class="tick-text"
          >
            E{{ d.epoch }}
          </text>
        </g>

        <!-- Guía vertical al hacer hover -->
        <line
          v-if="hoveredIndex !== null"
          :x1="xPos(hoveredIndex)"
          :x2="xPos(hoveredIndex)"
          :y1="PAD.top"
          :y2="PAD.top + plotH"
          stroke="#9aa8ad"
          stroke-width="1"
          stroke-dasharray="3 3"
        />

        <!-- Curvas -->
        <path :d="trainPath" fill="none" stroke="#1a73e8" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" />
        <path :d="valPath" fill="none" stroke="#ea4335" stroke-width="2.5" stroke-dasharray="5 4" stroke-linecap="round" stroke-linejoin="round" />

        <!-- Puntos interactivos -->
        <g v-for="(d, i) in data" :key="`pt-${d.epoch}`">
          <circle
            :cx="xPos(i)"
            :cy="yPos(d[seriesKeys.train])"
            :r="hoveredIndex === i ? 5 : 2.8"
            fill="#1a73e8"
          />
          <circle
            :cx="xPos(i)"
            :cy="yPos(d[seriesKeys.val])"
            :r="hoveredIndex === i ? 5 : 2.8"
            fill="#ea4335"
          />
          <rect
            :x="xPos(i) - plotW / (data.length * 2)"
            :y="PAD.top"
            :width="plotW / data.length"
            :height="plotH"
            fill="transparent"
            @mouseenter="hoveredIndex = i"
          />
        </g>
      </svg>
    </div>

    <div class="chart-footer">
      <div class="legend">
        <span class="legend-item">
          <span class="swatch" style="background: #1a73e8"></span>
          Entrenamiento
        </span>
        <span class="legend-item">
          <span class="swatch is-dashed" style="border-color: #ea4335"></span>
          Validación
        </span>
      </div>
      <div class="readout mono">
        <template v-if="activePoint">
          Época {{ activePoint.epoch }} ·
          Train {{ activePoint[seriesKeys.train].toFixed(2) }} ·
          Val {{ activePoint[seriesKeys.val].toFixed(2) }}
        </template>
        <template v-else>
          Pasa el cursor por una época
        </template>
      </div>
    </div>
  </article>
</template>

<style scoped>
.chart-card {
  display: flex;
  flex-direction: column;
  height: 100%;
}

.chart-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 12px;
  flex-wrap: wrap;
}

.chart-sub {
  margin: 3px 0 0;
  font-size: 12.5px;
  color: var(--ink-muted);
}

.segmented {
  display: inline-flex;
  background: var(--surface-subtle);
  border: 1px solid var(--border);
  border-radius: var(--radius-pill);
  padding: 2px;
  gap: 2px;
}

.seg-btn {
  border: none;
  background: transparent;
  color: var(--ink-muted);
  font-size: 12px;
  font-weight: 500;
  padding: 5px 12px;
  border-radius: var(--radius-pill);
  cursor: pointer;
  transition: background-color 0.15s ease, color 0.15s ease;
}

.seg-btn.active {
  background: var(--accent-soft);
  color: var(--accent-ink);
  font-weight: 600;
}

.svg-wrap {
  flex: 1;
  display: flex;
  align-items: center;
}

.chart-svg {
  width: 100%;
  height: auto;
  display: block;
}

.tick-text {
  font-family: var(--font-mono);
  font-size: 10.5px;
  fill: #76878c;
}

.chart-footer {
  margin-top: 12px;
  padding-top: 12px;
  border-top: 1px solid var(--border);
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  flex-wrap: wrap;
  font-size: 12px;
}

.legend {
  display: flex;
  align-items: center;
  gap: 14px;
  color: var(--ink-secondary);
}

.legend-item {
  display: inline-flex;
  align-items: center;
  gap: 6px;
}

.swatch {
  width: 14px;
  height: 3px;
  border-radius: 99px;
}

.swatch.is-dashed {
  height: 0;
  border-top: 2.5px dashed;
  background: transparent;
}

.readout {
  color: var(--ink-muted);
  font-size: 11.5px;
}
</style>
