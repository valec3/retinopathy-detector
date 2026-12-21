<script setup>
import { architectureLayers } from '../data/projectData.js'
</script>

<template>
  <section id="arquitectura" class="section section-tinted" aria-labelledby="arquitectura-title">
    <div class="container">
      <div class="section-head">
        <div>
          <span class="section-kicker">Ingeniería del sistema</span>
          <h2 id="arquitectura-title" class="section-title">Arquitectura tecnológica</h2>
          <p class="section-desc">
            Diseño modular en tres capas independientes que facilita la iteración del modelo, las
            pruebas automatizadas y la integración con la interfaz web.
          </p>
        </div>
      </div>

      <div class="arch-grid">
        <article v-for="item in architectureLayers" :key="item.layer" class="arch-card">
          <span class="arch-layer mono">{{ item.layer }}</span>
          <h3 class="arch-platform">{{ item.platform }}</h3>
          <p class="arch-stack mono">{{ item.stack }}</p>
          <p class="arch-details">{{ item.details }}</p>
        </article>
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

.arch-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 16px;
}

.arch-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-md);
  padding: 22px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.arch-layer {
  font-size: 11.5px;
  font-weight: 600;
  color: var(--accent);
  text-transform: uppercase;
  letter-spacing: 0.04em;
}

.arch-platform {
  margin: 0;
  font-size: 16px;
  font-weight: 600;
  color: var(--ink);
  letter-spacing: -0.015em;
}

.arch-stack {
  margin: 0;
  font-size: 12px;
  color: var(--ink-muted);
  font-weight: 500;
}

.arch-details {
  margin: 4px 0 0;
  font-size: 13.5px;
  color: var(--ink-secondary);
  line-height: 1.55;
}

@media (max-width: 900px) {
  .arch-grid {
    grid-template-columns: 1fr;
  }
}
</style>
