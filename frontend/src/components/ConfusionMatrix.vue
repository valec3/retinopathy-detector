<script setup>
import { ref, computed } from 'vue'
import { updateSpotlight } from '../composables/useScrollReveal.js'

const props = defineProps({
  labels: { type: Array, required: true },
  matrix: { type: Array, required: true },
})

const mode = ref('count')
const hovered = ref(null)

const rowTotals = computed(() =>
  props.matrix.map((row) => row.reduce((sum, val) => sum + val, 0))
)

const totalSamples = computed(() =>
  rowTotals.value.reduce((sum, val) => sum + val, 0)
)

const correctCount = computed(() =>
  props.matrix.reduce((sum, row, i) => sum + (row[i] || 0), 0)
)

function cellRatio(rowIdx, colIdx) {
  const rowTotal = rowTotals.value[rowIdx] || 1
  return props.matrix[rowIdx][colIdx] / rowTotal
}

function cellStyle(rowIdx, colIdx) {
  const ratio = cellRatio(rowIdx, colIdx)
  const isDiagonal = rowIdx === colIdx
  if (isDiagonal) {
    const alpha = 0.22 + ratio * 0.72
    return {
      backgroundColor: `rgba(66, 133, 244, ${alpha.toFixed(2)})`,
      borderColor: `rgba(102, 163, 255, ${(0.25 + ratio * 0.5).toFixed(2)})`,
      color: '#ffffff',
    }
  }
  const alpha = Math.min(ratio * 1.1, 0.42)
  return {
    backgroundColor: ratio > 0 ? `rgba(249, 171, 0, ${alpha.toFixed(2)})` : 'rgba(255,255,255,0.03)',
    borderColor: ratio > 0.08 ? 'rgba(249, 171, 0, 0.36)' : 'rgba(255,255,255,0.07)',
    color: ratio > 0.08 ? '#fef7e0' : '#b8c2d0',
  }
}

function displayValue(rowIdx, colIdx) {
  if (mode.value === 'count') return props.matrix[rowIdx][colIdx]
  return `${(cellRatio(rowIdx, colIdx) * 100).toFixed(1)}%`
}
</script>

<template>
  <article class="panel chart-card" @mousemove="updateSpotlight">
    <div class="chart-head">
      <div>
        <h3 class="panel-title">Matriz de confusión</h3>
        <p class="chart-sub">Filas: clase real · Columnas: predicción del modelo</p>
      </div>
      <div class="segmented" role="tablist" aria-label="Formato de matriz de confusión">
        <button
          id="cm-count-btn"
          type="button"
          class="seg-btn"
          :class="{ active: mode === 'count' }"
          @click="mode = 'count'"
        >
          Conteo
        </button>
        <button
          id="cm-norm-btn"
          type="button"
          class="seg-btn"
          :class="{ active: mode === 'norm' }"
          @click="mode = 'norm'"
        >
          % Fila
        </button>
      </div>
    </div>

    <div class="matrix-wrap">
      <div
        class="matrix-grid"
        :style="{ gridTemplateColumns: `88px repeat(${labels.length}, minmax(64px, 1fr))` }"
      >
        <div class="corner-label">Real \ Pred.</div>
        <div
          v-for="(label, cIdx) in labels"
          :key="`col-${label}`"
          class="axis-label col-label"
          :class="{ 'is-lit': hovered && hovered.c === cIdx }"
        >
          {{ label }}
        </div>

        <template v-for="(row, rIdx) in matrix" :key="`row-${rIdx}`">
          <div
            class="axis-label row-label"
            :class="{ 'is-lit': hovered && hovered.r === rIdx }"
          >
            {{ labels[rIdx] }}
          </div>
          <button
            v-for="(val, cIdx) in row"
            :key="`cell-${rIdx}-${cIdx}`"
            type="button"
            class="matrix-cell mono"
            :class="{
              'is-hovered': hovered && hovered.r === rIdx && hovered.c === cIdx,
              'is-crosshair': hovered && (hovered.r === rIdx || hovered.c === cIdx) && !(hovered.r === rIdx && hovered.c === cIdx),
            }"
            :style="cellStyle(rIdx, cIdx)"
            @mouseenter="hovered = { r: rIdx, c: cIdx }"
            @mouseleave="hovered = null"
            @focus="hovered = { r: rIdx, c: cIdx }"
            @blur="hovered = null"
          >
            {{ displayValue(rIdx, cIdx) }}
          </button>
        </template>
      </div>
    </div>

    <div class="matrix-footer">
      <span v-if="hovered" class="hover-readout">
        Real <strong>{{ labels[hovered.r] }}</strong> → Predicción
        <strong>{{ labels[hovered.c] }}</strong>:
        <span class="mono readout-accent">
          {{ matrix[hovered.r][hovered.c] }} muestras
          ({{ (cellRatio(hovered.r, hovered.c) * 100).toFixed(1) }}%)
        </span>
      </span>
      <span v-else class="hover-readout muted">
        Pasa el cursor por una celda para inspeccionar ·
        <span class="mono">{{ correctCount }}/{{ totalSamples }}</span> aciertos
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
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 20px;
  flex-wrap: wrap;
}

.chart-sub {
  margin: 4px 0 0;
  font-size: 12.5px;
  color: var(--ink-muted);
}

.matrix-wrap {
  overflow-x: auto;
  padding: 4px 0;
  flex: 1;
  display: flex;
  align-items: center;
}

.matrix-grid {
  display: grid;
  gap: 8px;
  width: 100%;
  min-width: 300px;
}

.corner-label {
  font-size: 11px;
  color: var(--ink-muted);
  display: flex;
  align-items: flex-end;
  justify-content: flex-end;
  padding: 0 6px 6px 0;
}

.axis-label {
  font-size: 12px;
  font-weight: 600;
  color: var(--ink-muted);
  display: flex;
  align-items: center;
  transition: color 0.16s ease;
}

.axis-label.is-lit {
  color: #ffffff;
}

.col-label {
  justify-content: center;
  padding-bottom: 4px;
  text-align: center;
}

.row-label {
  justify-content: flex-end;
  padding-right: 8px;
  text-align: right;
}

.matrix-cell {
  border: 1px solid transparent;
  border-radius: var(--radius-sm);
  min-height: 68px;
  font-size: 16px;
  font-weight: 600;
  cursor: default;
  transition: transform 0.18s cubic-bezier(0.22, 1, 0.36, 1),
    box-shadow 0.18s ease, opacity 0.18s ease;
}

.matrix-cell.is-crosshair {
  opacity: 0.78;
}

.matrix-cell.is-hovered {
  transform: scale(1.05);
  box-shadow: 0 0 0 2px #ffffff, 0 12px 26px rgba(0, 0, 0, 0.55);
  z-index: 2;
}

.matrix-footer {
  margin-top: 18px;
  padding-top: 14px;
  border-top: 1px solid var(--border);
  font-size: 12.5px;
  min-height: 36px;
  display: flex;
  align-items: center;
}

.hover-readout.muted {
  color: var(--ink-muted);
}

.readout-accent {
  color: var(--accent-ink);
}
</style>
