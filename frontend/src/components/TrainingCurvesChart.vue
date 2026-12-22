<script setup>
import { ref, computed } from 'vue'
import { updateSpotlight } from '../composables/useScrollReveal.js'

const props = defineProps({
  data: { type: Array, required: true },
})

const mode = ref('loss')
const hoveredIndex = ref(null)
const animKey = ref(0)

const W = 520
const H = 250
const PAD = { top: 20, right: 20, bottom: 34, left: 46 }
const plotW = W - PAD.left - PAD.right
const plotH = H - PAD.top - PAD.bottom

function switchMode(next) {
  if (mode.value === next) return
  mode.value = next
  animKey.value += 1
}

const seriesKeys = computed(() =>
  mode.value === 'loss'
    ? { train: 'trainLoss', val: 'valLoss', maxY: 1.2, minY: 0.2 }
    : { train: 'trainScore', val: 'valScore', maxY: 1.0, minY: 0.45 }
)

const yTicks = computed(() => {
  const { minY, maxY } = seriesKeys.value
  return Array.from({ length: 5 }, (_, i) => minY + ((maxY - minY) * i) / 4)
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

function buildAreaPath(key) {
  const line = buildPath(key)
  const lastX = xPos(props.data.length - 1).toFixed(1)
  const firstX = xPos(0).toFixed(1)
  const baseY = (PAD.top + plotH).toFixed(1)
  return `${line} L ${lastX} ${baseY} L ${firstX} ${baseY} Z`
}

const trainPath = computed(() => buildPath(seriesKeys.value.train))
const valPath = computed(() => buildPath(seriesKeys.value.val))
const trainArea = computed(() => buildAreaPath(seriesKeys.value.train))

const activePoint = computed(() =>
  hoveredIndex.value === null ? null : props.data[hoveredIndex.value]
)
</script>

<template>
  <article class="panel chart-card" @mousemove="updateSpotlight">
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
          @click="switchMode('loss')"
        >
          Pérdida
        </button>
        <button
          id="curve-score-btn"
          type="button"
          class="seg-btn"
          :class="{ active: mode === 'score' }"
          @click="switchMode('score')"
        >
          QWK / Score
        </button>
      </div>
    </div>

    <div class="svg-wrap" @mouseleave="hoveredIndex = null">
      <svg :key="animKey" :viewBox="`0 0 ${W} ${H}`" class="chart-svg" role="img" aria-label="Gráfico animado de curvas de entrenamiento">
        <defs>
          <linearGradient id="trainFillGrad" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stop-color="#4285f4" stop-opacity="0.28" />
            <stop offset="100%" stop-color="#4285f4" stop-opacity="0" />
          </linearGradient>
        </defs>

        <g v-for="tick in yTicks" :key="`y-${tick}`">
          <line
            :x1="PAD.left"
            :x2="W - PAD.right"
            :y1="yPos(tick)"
            :y2="yPos(tick)"
            stroke="rgba(255,255,255,0.08)"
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

        <line
          v-if="hoveredIndex !== null"
          :x1="xPos(hoveredIndex)"
          :x2="xPos(hoveredIndex)"
          :y1="PAD.top"
          :y2="PAD.top + plotH"
          stroke="rgba(138, 180, 248, 0.5)"
          stroke-width="1.2"
          stroke-dasharray="3 3"
        />

        <!-- Área degradada y curvas animadas -->
        <path :d="trainArea" fill="url(#trainFillGrad)" class="area-fade" />
        <path
          :d="trainPath"
          fill="none"
          stroke="#4285f4"
          stroke-width="2.6"
          stroke-linecap="round"
          stroke-linejoin="round"
          pathLength="1"
          class="draw-line"
        />
        <path
          :d="valPath"
          fill="none"
          stroke="#f28b82"
          stroke-width="2.4"
          stroke-dasharray="5 4"
          stroke-linecap="round"
          stroke-linejoin="round"
          class="area-fade"
        />

        <g v-for="(d, i) in data" :key="`pt-${d.epoch}`">
          <circle
            :cx="xPos(i)"
            :cy="yPos(d[seriesKeys.train])"
            :r="hoveredIndex === i ? 6 : 3"
            fill="#4285f4"
            :class="{ 'glow-pt': hoveredIndex === i }"
          />
          <circle
            :cx="xPos(i)"
            :cy="yPos(d[seriesKeys.val])"
            :r="hoveredIndex === i ? 6 : 3"
            fill="#f28b82"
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
          <span class="swatch" style="background: #4285f4"></span>
          Entrenamiento
        </span>
        <span class="legend-item">
          <span class="swatch is-dashed" style="border-color: #f28b82"></span>
          Validación
        </span>
      </div>
      <div class="readout mono">
        <template v-if="activePoint">
          E{{ activePoint.epoch }} ·
          Train <strong style="color: #8ab4f8">{{ activePoint[seriesKeys.train].toFixed(2) }}</strong> ·
          Val <strong style="color: #f28b82">{{ activePoint[seriesKeys.val].toFixed(2) }}</strong>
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
  margin-bottom: 14px;
  flex-wrap: wrap;
}

.chart-sub {
  margin: 4px 0 0;
  font-size: 12.5px;
  color: var(--ink-muted);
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

.draw-line {
  stroke-dasharray: 1;
  stroke-dashoffset: 1;
  animation: draw-stroke 1.1s cubic-bezier(0.22, 1, 0.36, 1) forwards;
}

@keyframes draw-stroke {
  to {
    stroke-dashoffset: 0;
  }
}

.area-fade {
  opacity: 0;
  animation: fade-in 0.8s ease 0.15s forwards;
}

@keyframes fade-in {
  to {
    opacity: 1;
  }
}

.glow-pt {
  filter: drop-shadow(0 0 8px rgba(66, 133, 244, 0.9));
}

.tick-text {
  font-family: var(--font-mono);
  font-size: 10.5px;
  fill: #7e8a9c;
}

.chart-footer {
  margin-top: 14px;
  padding-top: 14px;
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
