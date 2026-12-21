<script setup>
import { methodologySteps, experimentConfig } from '../data/projectData.js'
</script>

<template>
  <section id="metodologia" class="section section-tinted" aria-labelledby="metodologia-title">
    <div class="container">
      <div class="section-head">
        <div>
          <span class="section-kicker">Diseño experimental</span>
          <h2 id="metodologia-title" class="section-title">Metodología y pipeline de ML</h2>
          <p class="section-desc">
            Recorrido completo desde las imágenes crudas de fondo de ojo hasta el despliegue de la
            API de inferencia con explicabilidad visual.
          </p>
        </div>
      </div>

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
  box-shadow: var(--shadow-sm);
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
  font-weight: 650;
  color: var(--ink);
  letter-spacing: -0.01em;
}

.step-desc {
  margin: 0;
  font-size: 13.5px;
  color: var(--ink-secondary);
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
  .steps-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .config-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 600px) {
  .steps-grid,
  .config-grid {
    grid-template-columns: 1fr;
  }
}
</style>
