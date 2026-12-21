<script setup>
import { computed } from 'vue'
import ConfusionMatrix from './ConfusionMatrix.vue'
import TrainingCurvesChart from './TrainingCurvesChart.vue'
import RocCurveChart from './RocCurveChart.vue'
import {
  IS_ILLUSTRATIVE_DATA,
  metricsSummary,
  classMetrics,
  confusionMatrixData,
  trainingCurves,
  rocCurves,
} from '../data/projectData.js'

const totalSupport = computed(() =>
  classMetrics.reduce((sum, c) => sum + c.support, 0)
)
</script>

<template>
  <section id="metricas" class="section" aria-labelledby="metricas-title">
    <div class="container">
      <div class="section-head">
        <div>
          <span class="section-kicker">Evaluación cuantitativa</span>
          <h2 id="metricas-title" class="section-title">Métricas, gráficos y matriz de confusión</h2>
          <p class="section-desc">
            Vista completa del desempeño esperado del modelo sobre el conjunto de prueba. Diseñada
            para adaptarse dinámicamente al número final de clases.
          </p>
        </div>
        <span v-if="IS_ILLUSTRATIVE_DATA" class="data-badge">
          Datos ilustrativos (vista previa)
        </span>
      </div>

      <!-- KPIs -->
      <div class="kpi-grid">
        <article
          v-for="kpi in metricsSummary"
          :key="kpi.key"
          class="kpi-card"
          :class="{ 'is-emphasis': kpi.emphasis }"
        >
          <span class="kpi-label">{{ kpi.label }}</span>
          <strong class="kpi-value mono">{{ kpi.value }}</strong>
          <span class="kpi-note">{{ kpi.note }}</span>
        </article>
      </div>

      <!-- Fila 1: Matriz + Curvas -->
      <div class="charts-grid two-col">
        <ConfusionMatrix
          :labels="confusionMatrixData.labels"
          :matrix="confusionMatrixData.matrix"
        />
        <TrainingCurvesChart :data="trainingCurves" />
      </div>

      <!-- Fila 2: ROC + Métricas por clase -->
      <div class="charts-grid two-col">
        <RocCurveChart :curves="rocCurves" />

        <article class="panel table-card">
          <div class="chart-head">
            <div>
              <h3 class="panel-title">Desempeño y distribución por clase</h3>
              <p class="chart-sub">
                Total evaluado: <span class="mono">{{ totalSupport }}</span> imágenes (ejemplo)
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
                        :style="{ width: `${Math.round((row.support / totalSupport) * 100)}%` }"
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
            Cuando finalice el entrenamiento en <code>data/</code>, basta reemplazar
            <code>frontend/src/data/projectData.js</code> con las métricas exportadas por PyTorch.
          </p>
        </article>
      </div>
    </div>
  </section>
</template>

<style scoped>
.data-badge {
  display: inline-flex;
  align-items: center;
  padding: 6px 12px;
  border-radius: 999px;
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
  gap: 12px;
  margin-bottom: 20px;
}

.kpi-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-md);
  padding: 16px;
  display: flex;
  flex-direction: column;
  gap: 4px;
  box-shadow: var(--shadow-sm);
}

.kpi-card.is-emphasis {
  background: var(--accent-soft);
  border-color: var(--accent-border);
}

.kpi-label {
  font-size: 11.5px;
  font-weight: 600;
  color: var(--ink-muted);
  text-transform: uppercase;
  letter-spacing: 0.03em;
}

.kpi-card.is-emphasis .kpi-label {
  color: var(--accent-ink);
}

.kpi-value {
  font-size: 24px;
  font-weight: 700;
  color: var(--ink);
  letter-spacing: -0.02em;
  line-height: 1.2;
}

.kpi-card.is-emphasis .kpi-value {
  color: var(--accent-ink);
}

.kpi-note {
  font-size: 11.5px;
  color: var(--ink-muted);
  line-height: 1.35;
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
  margin-bottom: 14px;
}

.chart-sub {
  margin: 3px 0 0;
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
  font-size: 11.5px;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.03em;
  color: var(--ink-muted);
  padding: 0 8px 10px 0;
  border-bottom: 1px solid var(--border);
}

.metrics-table td {
  padding: 12px 8px 12px 0;
  border-bottom: 1px solid #eef1ee;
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
  margin-bottom: 5px;
}

.support-bar {
  width: 100%;
  max-width: 160px;
  height: 6px;
  border-radius: 99px;
  background: var(--surface-muted);
  overflow: hidden;
}

.support-fill {
  height: 100%;
  border-radius: 99px;
  background: var(--accent);
}

.metrics-table td.strong {
  font-weight: 600;
  color: var(--ink);
}

.metrics-table td.muted {
  color: var(--ink-muted);
}

.table-footnote {
  margin: 14px 0 0;
  font-size: 12px;
  color: var(--ink-muted);
  line-height: 1.45;
}

.table-footnote code {
  font-family: var(--font-mono);
  font-size: 11px;
  background: var(--surface-subtle);
  padding: 1px 5px;
  border-radius: 4px;
  border: 1px solid var(--border);
}

@media (max-width: 1060px) {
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
