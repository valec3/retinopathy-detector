<script setup>
import { computed, watch } from 'vue'
import ConfusionMatrix from './ConfusionMatrix.vue'
import TrainingCurvesChart from './TrainingCurvesChart.vue'
import RocCurveChart from './RocCurveChart.vue'
import { useScrollReveal, useCountUp, updateSpotlight } from '../composables/useScrollReveal.js'
import {
  IS_ILLUSTRATIVE_DATA,
  metricsSummary,
  classMetrics,
  confusionMatrixData,
  trainingCurves,
  rocCurves,
} from '../data/projectData.js'

const { targetRef: sectionRef, isVisible } = useScrollReveal({ threshold: 0.1 })

const kpiCounters = metricsSummary.map((kpi) => {
  const isPercent = kpi.value.includes('%')
  const num = isPercent ? kpi.raw * 100 : kpi.raw
  const decimals = isPercent ? 1 : 3
  const counter = useCountUp(num, decimals, 1050)
  return { ...kpi, isPercent, counter }
})

watch(isVisible, (visible) => {
  if (visible) {
    kpiCounters.forEach((k) => k.counter.start())
  }
})

const totalSupport = computed(() =>
  classMetrics.reduce((sum, c) => sum + c.support, 0)
)
</script>

<template>
  <section id="metricas" ref="sectionRef" class="section section-metrics" aria-labelledby="metricas-title">
    <div class="container">
      <div class="section-head reveal" :class="{ 'is-visible': isVisible }">
        <div>
          <span class="section-kicker">Evaluación cuantitativa</span>
          <h2 id="metricas-title" class="section-title">Métricas, gráficos y matriz de confusión</h2>
          <p class="section-desc">
            Indicadores clínicos y visualizaciones interactivas diseñadas para adaptarse
            dinámicamente al número final de clases.
          </p>
        </div>
        <span v-if="IS_ILLUSTRATIVE_DATA" class="data-badge">
          Datos ilustrativos de referencia
        </span>
      </div>

      <!-- KPIs con count-up animado -->
      <div class="kpi-grid reveal" :class="{ 'is-visible': isVisible }">
        <article
          v-for="kpi in kpiCounters"
          :key="kpi.key"
          class="kpi-card"
          :class="{ 'is-emphasis': kpi.emphasis }"
          @mousemove="updateSpotlight"
        >
          <span class="kpi-label">{{ kpi.label }}</span>
          <strong class="kpi-value mono">
            {{ kpi.counter.display.value }}{{ kpi.isPercent ? '%' : '' }}
          </strong>
          <span class="kpi-note">{{ kpi.note }}</span>
        </article>
      </div>

      <!-- Fila 1: Matriz + Curvas -->
      <div class="charts-grid two-col reveal" :class="{ 'is-visible': isVisible }">
        <ConfusionMatrix
          :labels="confusionMatrixData.labels"
          :matrix="confusionMatrixData.matrix"
        />
        <TrainingCurvesChart :data="trainingCurves" />
      </div>

      <!-- Fila 2: ROC + Métricas por clase -->
      <div class="charts-grid two-col reveal" :class="{ 'is-visible': isVisible }">
        <RocCurveChart :curves="rocCurves" />

        <article class="panel table-card" @mousemove="updateSpotlight">
          <div class="chart-head">
            <div>
              <h3 class="panel-title">Desempeño y distribución por clase</h3>
              <p class="chart-sub">
                Total evaluado: <span class="mono">{{ totalSupport }}</span> imágenes de referencia
              </p>
            </div>
          </div>

          <div class="table-wrap">
            <table class="metrics-table">
              <thead>
                <tr>
                  <th>Clase</th>
                  <th class="num">Precisión</th>
                  <th class="num">Recall</th>
                  <th class="num">F1</th>
                  <th class="num">Soporte</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="row in classMetrics" :key="row.id">
                  <td>
                    <span class="row-name">{{ row.label }}</span>
                    <div class="support-bar">
                      <div
                        class="support-fill"
                        :style="{ width: isVisible ? `${Math.round((row.support / totalSupport) * 100)}%` : '0%' }"
                      ></div>
                    </div>
                  </td>
                  <td class="num mono">{{ (row.precision * 100).toFixed(1) }}%</td>
                  <td class="num mono">{{ (row.recall * 100).toFixed(1) }}%</td>
                  <td class="num mono strong">{{ (row.f1 * 100).toFixed(1) }}%</td>
                  <td class="num mono muted">{{ row.support }}</td>
                </tr>
              </tbody>
            </table>
          </div>
          <p class="table-footnote">
            Los valores presentados corresponden a métricas ilustrativas de referencia mientras se
            consolidan los experimentos finales sobre APTOS 2019.
          </p>
        </article>
      </div>
    </div>
  </section>
</template>

<style scoped>
.section-metrics {
  background: var(--bg);
}

.data-badge {
  display: inline-flex;
  align-items: center;
  padding: 6px 14px;
  border-radius: var(--radius-pill);
  font-size: 12px;
  font-weight: 600;
  background: var(--warning-bg);
  border: 1px solid var(--warning-border);
  color: var(--warning-ink);
  white-space: nowrap;
}

.kpi-grid {
  display: grid;
  grid-template-columns: repeat(6, minmax(0, 1fr));
  gap: 14px;
  margin-bottom: 24px;
}

.kpi-card {
  position: relative;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-md);
  padding: 18px 16px;
  display: flex;
  flex-direction: column;
  gap: 6px;
  overflow: hidden;
  transition: transform 0.2s ease, border-color 0.2s ease;
}

.kpi-card::before {
  content: '';
  position: absolute;
  inset: 0;
  pointer-events: none;
  background: radial-gradient(
    200px circle at var(--mx, 50%) var(--my, 0%),
    rgba(66, 133, 244, 0.16),
    transparent 65%
  );
  opacity: 0;
  transition: opacity 0.22s ease;
}

.kpi-card:hover {
  transform: translateY(-2px);
  border-color: rgba(255, 255, 255, 0.22);
}

.kpi-card:hover::before {
  opacity: 1;
}

.kpi-card.is-emphasis {
  background: linear-gradient(155deg, rgba(66, 133, 244, 0.24) 0%, rgba(16, 22, 30, 0.92) 100%);
  border-color: rgba(66, 133, 244, 0.45);
  box-shadow: 0 12px 32px -18px rgba(66, 133, 244, 0.7);
}

.kpi-label {
  font-size: 11px;
  font-weight: 600;
  color: var(--ink-muted);
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.kpi-card.is-emphasis .kpi-label {
  color: #8ab4f8;
}

.kpi-value {
  font-size: 26px;
  font-weight: 700;
  color: #ffffff;
  letter-spacing: -0.025em;
  line-height: 1.15;
}

.kpi-note {
  font-size: 11.5px;
  color: var(--ink-muted);
  line-height: 1.38;
}

.charts-grid {
  display: grid;
  gap: 20px;
  margin-bottom: 20px;
}

.charts-grid.two-col {
  grid-template-columns: repeat(2, minmax(0, 1fr));
}

.table-card {
  display: flex;
  flex-direction: column;
  height: 100%;
}

.chart-head {
  margin-bottom: 16px;
}

.chart-sub {
  margin: 4px 0 0;
  font-size: 12.5px;
  color: var(--ink-muted);
}

.table-wrap {
  overflow-x: auto;
  flex: 1;
}

.metrics-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 13px;
}

.metrics-table th {
  text-align: left;
  font-size: 11px;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: var(--ink-muted);
  padding: 0 8px 10px 0;
  border-bottom: 1px solid var(--border);
}

.metrics-table td {
  padding: 13px 8px 13px 0;
  border-bottom: 1px solid rgba(255, 255, 255, 0.06);
  vertical-align: middle;
}

.metrics-table th.num,
.metrics-table td.num {
  text-align: right;
  white-space: nowrap;
}

.row-name {
  display: block;
  font-weight: 500;
  color: var(--ink);
  margin-bottom: 6px;
}

.support-bar {
  width: 100%;
  max-width: 160px;
  height: 6px;
  border-radius: 99px;
  background: rgba(255, 255, 255, 0.08);
  overflow: hidden;
}

.support-fill {
  height: 100%;
  border-radius: 99px;
  background: linear-gradient(90deg, #4285f4 0%, #24c1e0 100%);
  transition: width 1s cubic-bezier(0.22, 1, 0.36, 1);
}

.metrics-table td.strong {
  font-weight: 600;
  color: #8ab4f8;
}

.metrics-table td.muted {
  color: var(--ink-muted);
}

.table-footnote {
  margin: 14px 0 0;
  font-size: 12px;
  color: var(--ink-muted);
  line-height: 1.5;
}

@media (max-width: 1080px) {
  .kpi-grid {
    grid-template-columns: repeat(3, minmax(0, 1fr));
  }
}

@media (max-width: 900px) {
  .charts-grid.two-col {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 560px) {
  .kpi-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}
</style>
