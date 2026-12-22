<script setup>
import { ref } from 'vue'
import { updateSpotlight } from '../composables/useScrollReveal.js'

defineProps({
  curves: { type: Array, required: true },
})

const activeCurve = ref(null)

const W = 440
const H = 250
const PAD = { top: 18, right: 20, bottom: 34, left: 44 }
const plotW = W - PAD.left - PAD.right
const plotH = H - PAD.top - PAD.bottom

function xPos(fpr) {
  return PAD.left + fpr * plotW
}

function yPos(tpr) {
  return PAD.top + plotH - tpr * plotH
}

function buildPath(points) {
  return points
    .map(([fpr, tpr], i) => `${i === 0 ? 'M' : 'L'} ${xPos(fpr).toFixed(1)} ${yPos(tpr).toFixed(1)}`)
    .join(' ')
}

const ticks = [0, 0.25, 0.5, 0.75, 1]
</script>

<template>
  <article class="panel chart-card" @mousemove="updateSpotlight">
    <div class="chart-head">
      <div>
        <h3 class="panel-title">Curva ROC por clase</h3>
        <p class="chart-sub">Pasa el cursor por la leyenda para resaltar cada clase</p>
      </div>
    </div>

    <div class="svg-wrap">
      <svg :viewBox="`0 0 ${W} ${H}`" class="chart-svg" role="img" aria-label="Curvas ROC por clase">
        <g v-for="t in ticks" :key="`g-${t}`">
          <line :x1="PAD.left" :x2="W - PAD.right" :y1="yPos(t)" :y2="yPos(t)" stroke="rgba(255,255,255,0.08)" stroke-width="1" />
          <line :x1="xPos(t)" :x2="xPos(t)" :y1="PAD.top" :y2="PAD.top + plotH" stroke="rgba(255,255,255,0.04)" stroke-width="1" />
          <text :x="PAD.left - 8" :y="yPos(t) + 4" text-anchor="end" class="tick-text">{{ t.toFixed(2) }}</text>
          <text :x="xPos(t)" :y="H - 12" text-anchor="middle" class="tick-text">{{ t.toFixed(2) }}</text>
        </g>

        <line
          :x1="xPos(0)"
          :y1="yPos(0)"
          :x2="xPos(1)"
          :y2="yPos(1)"
          stroke="rgba(255,255,255,0.22)"
          stroke-width="1.2"
          stroke-dasharray="4 4"
        />

        <path
          v-for="curve in curves"
          :key="curve.name"
          :d="buildPath(curve.points)"
          fill="none"
          :stroke="curve.color"
          :stroke-width="activeCurve === curve.name ? 3.5 : 2.3"
          :opacity="activeCurve && activeCurve !== curve.name ? 0.24 : 1"
          stroke-linecap="round"
          stroke-linejoin="round"
          pathLength="1"
          class="roc-line"
        />
      </svg>
    </div>

    <div class="legend-row">
      <button
        v-for="curve in curves"
        :key="`leg-${curve.name}`"
        type="button"
        class="legend-item"
        :class="{ 'is-active': activeCurve === curve.name }"
        @mouseenter="activeCurve = curve.name"
        @mouseleave="activeCurve = null"
        @focus="activeCurve = curve.name"
        @blur="activeCurve = null"
      >
        <span class="swatch" :style="{ backgroundColor: curve.color }"></span>
        <span>{{ curve.name }}</span>
        <span class="auc mono">AUC {{ curve.auc.toFixed(2) }}</span>
      </button>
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
  margin-bottom: 14px;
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

.roc-line {
  stroke-dasharray: 1;
  stroke-dashoffset: 1;
  animation: draw-roc 1.1s cubic-bezier(0.22, 1, 0.36, 1) forwards;
  transition: opacity 0.2s ease, stroke-width 0.2s ease;
}

@keyframes draw-roc {
  to {
    stroke-dashoffset: 0;
  }
}

.tick-text {
  font-family: var(--font-mono);
  font-size: 10px;
  fill: #7e8a9c;
}

.legend-row {
  margin-top: 14px;
  padding-top: 14px;
  border-top: 1px solid var(--border);
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.legend-item {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  font-size: 12px;
  color: var(--ink-secondary);
  background: rgba(255, 255, 255, 0.04);
  border: 1px solid var(--border);
  border-radius: var(--radius-pill);
  padding: 5px 11px;
  cursor: pointer;
  transition: background-color 0.16s ease, border-color 0.16s ease, color 0.16s ease;
}

.legend-item:hover,
.legend-item.is-active {
  background: rgba(255, 255, 255, 0.1);
  border-color: rgba(255, 255, 255, 0.26);
  color: #ffffff;
}

.swatch {
  width: 9px;
  height: 9px;
  border-radius: 50%;
}

.auc {
  color: #ffffff;
  font-weight: 600;
}
</style>
