<script setup>
const props = defineProps({
  curves: { type: Array, required: true },
})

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
  <article class="panel chart-card">
    <div class="chart-head">
      <div>
        <h3 class="panel-title">Curva ROC por clase</h3>
        <p class="chart-sub">Sensibilidad (TPR) vs Tasa de falsos positivos (FPR)</p>
      </div>
    </div>

    <div class="svg-wrap">
      <svg :viewBox="`0 0 ${W} ${H}`" class="chart-svg" role="img" aria-label="Curvas ROC por clase con área bajo la curva AUC">
        <g v-for="t in ticks" :key="`g-${t}`">
          <line :x1="PAD.left" :x2="W - PAD.right" :y1="yPos(t)" :y2="yPos(t)" stroke="#e6ebe7" stroke-width="1" />
          <line :x1="xPos(t)" :x2="xPos(t)" :y1="PAD.top" :y2="PAD.top + plotH" stroke="#eef1ee" stroke-width="1" />
          <text :x="PAD.left - 8" :y="yPos(t) + 4" text-anchor="end" class="tick-text">{{ t.toFixed(2) }}</text>
          <text :x="xPos(t)" :y="H - 12" text-anchor="middle" class="tick-text">{{ t.toFixed(2) }}</text>
        </g>

        <!-- Línea aleatoria de referencia -->
        <line
          :x1="xPos(0)"
          :y1="yPos(0)"
          :x2="xPos(1)"
          :y2="yPos(1)"
          stroke="#b8c4c7"
          stroke-width="1.3"
          stroke-dasharray="4 4"
        />

        <!-- Curvas por clase -->
        <path
          v-for="curve in curves"
          :key="curve.name"
          :d="buildPath(curve.points)"
          fill="none"
          :stroke="curve.color"
          stroke-width="2.2"
          stroke-linecap="round"
          stroke-linejoin="round"
        />
      </svg>
    </div>

    <div class="legend-row">
      <span v-for="curve in curves" :key="`leg-${curve.name}`" class="legend-item">
        <span class="swatch" :style="{ backgroundColor: curve.color }"></span>
        <span>{{ curve.name }}</span>
        <span class="auc mono">AUC {{ curve.auc.toFixed(2) }}</span>
      </span>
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
  margin-bottom: 12px;
}

.chart-sub {
  margin: 3px 0 0;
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

.tick-text {
  font-family: var(--font-mono);
  font-size: 10px;
  fill: #76878c;
}

.legend-row {
  margin-top: 12px;
  padding-top: 12px;
  border-top: 1px solid var(--border);
  display: flex;
  flex-wrap: wrap;
  gap: 14px;
  font-size: 12px;
  color: var(--ink-secondary);
}

.legend-item {
  display: inline-flex;
  align-items: center;
  gap: 6px;
}

.swatch {
  width: 10px;
  height: 10px;
  border-radius: 3px;
}

.auc {
  color: var(--ink);
  font-weight: 600;
}
</style>
