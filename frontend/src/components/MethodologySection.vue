<script setup>
import { datasetInfo, methodologySteps, experimentConfig } from '../data/projectData.js'
</script>

<template>
  <section id="metodologia" class="section section-tinted" aria-labelledby="metodologia-title">
    <div class="container">
      <div class="section-head">
        <div>
          <span class="section-kicker">Diseño experimental</span>
          <h2 id="metodologia-title" class="section-title">Metodología, datos y pipeline de ML</h2>
          <p class="section-desc">
            Recorrido completo desde las imágenes clínicas de fondo de ojo hasta la inferencia con
            explicabilidad visual.
          </p>
        </div>
      </div>

      <!-- Tarjeta del dataset principal -->
      <article class="panel dataset-card">
        <div class="dataset-main">
          <div>
            <span class="dataset-kicker">{{ datasetInfo.source }}</span>
            <h3 class="dataset-title">{{ datasetInfo.name }}</h3>
            <p class="dataset-desc">{{ datasetInfo.description }}</p>
          </div>
          <a
            :href="datasetInfo.url"
            target="_blank"
            rel="noopener noreferrer"
            class="btn btn-secondary dataset-link"
          >
            Ver dataset en Kaggle
          </a>
        </div>

        <dl class="dataset-facts">
          <div v-for="fact in datasetInfo.facts" :key="fact.label" class="fact-item">
            <dt>{{ fact.label }}</dt>
            <dd>{{ fact.value }}</dd>
          </div>
        </dl>
      </article>

      <div class="steps-grid">
        <article v-for="item in methodologySteps" :key="item.step" class="step-card">
          <span class="step-number mono">{{ item.step }}</span>
          <h3 class="step-title">{{ item.title }}</h3>
          <p class="step-desc">{{ item.description }}</p>
        </article>
      </div>

      <div class="panel config-panel">
        <div class="panel-header">
          <h3 class="panel-title">Configuración técnica del experimento</h3>
          <span class="panel-hint">Referencia reproducible</span>
        </div>
        <dl class="config-grid">
          <div v-for="row in experimentConfig" :key="row.param" class="config-item">
            <dt>{{ row.param }}</dt>
            <dd class="mono">{{ row.value }}</dd>
          </div>
        </dl>
      </div>
    </div>
  </section>
</template>

<style scoped>
.section-tinted {
  background: var(--surface-subtle);
  border-top: 1px solid var(--border);
  border-bottom: 1px solid var(--border);
}

.dataset-card {
  margin-bottom: 20px;
}

.dataset-main {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 20px;
  flex-wrap: wrap;
}

.dataset-kicker {
  display: block;
  font-size: 11.5px;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  color: var(--accent);
  margin-bottom: 4px;
}

.dataset-title {
  margin: 0 0 8px;
  font-size: 18px;
  font-weight: 600;
  color: var(--ink);
  letter-spacing: -0.015em;
}

.dataset-desc {
  margin: 0;
  font-size: 14px;
  color: var(--ink-muted);
  line-height: 1.55;
  max-width: 720px;
}

.dataset-link {
  text-decoration: none;
  flex-shrink: 0;
}

.dataset-facts {
  margin: 18px 0 0;
  padding-top: 16px;
  border-top: 1px solid var(--border);
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 14px 20px;
}

.fact-item dt {
  font-size: 11px;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.03em;
  color: var(--ink-muted);
  margin-bottom: 3px;
}

.fact-item dd {
  margin: 0;
  font-size: 13px;
  font-weight: 500;
  color: var(--ink);
}

.steps-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 16px;
  margin-bottom: 24px;
}

.step-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-md);
  padding: 20px;
}

.step-number {
  display: inline-block;
  font-size: 12px;
  font-weight: 600;
  color: var(--accent-ink);
  background: var(--accent-soft);
  padding: 3px 8px;
  border-radius: 6px;
  margin-bottom: 12px;
}

.step-title {
  margin: 0 0 8px;
  font-size: 15px;
  font-weight: 600;
  color: var(--ink);
  letter-spacing: -0.01em;
}

.step-desc {
  margin: 0;
  font-size: 13.5px;
  color: var(--ink-muted);
  line-height: 1.55;
}

.config-panel {
  padding: 22px 24px;
}

.config-grid {
  margin: 0;
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 16px 20px;
}

.config-item dt {
  font-size: 11.5px;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.03em;
  color: var(--ink-muted);
  margin-bottom: 4px;
}

.config-item dd {
  margin: 0;
  font-size: 12.5px;
  color: var(--ink);
  font-weight: 500;
  line-height: 1.4;
}

@media (max-width: 960px) {
  .steps-grid,
  .dataset-facts,
  .config-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 600px) {
  .steps-grid,
  .dataset-facts,
  .config-grid {
    grid-template-columns: 1fr;
  }
}
</style>
