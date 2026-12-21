<script setup>
import { architectureLayers } from '../data/projectData.js'
</script>

<template>
  <section id="arquitectura" class="section section-tinted" aria-labelledby="arquitectura-title">
    <div class="container">
      <div class="section-head">
        <div>
          <span class="section-kicker">Ingeniería y despliegue</span>
          <h2 id="arquitectura-title" class="section-title">Arquitectura 100% gratuita</h2>
          <p class="section-desc">
            Cada capa del sistema está desacoplada para poder escalar, actualizar el modelo o
            demostrar el proyecto sin costos mensuales de servidor.
          </p>
        </div>
      </div>

      <div class="arch-grid">
        <article v-for="(item, idx) in architectureLayers" :key="item.layer" class="arch-card">
          <div class="arch-top">
            <span class="arch-layer mono">{{ item.layer }}</span>
            <span class="arch-status" :class="{ 'is-done': idx === 0 }">
              {{ item.status }}
            </span>
          </div>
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
  box-shadow: none;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.arch-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  margin-bottom: 4px;
}

.arch-layer {
  font-size: 11.5px;
  font-weight: 600;
  color: var(--ink-muted);
  text-transform: uppercase;
}

.arch-status {
  font-size: 11.5px;
  font-weight: 600;
  padding: 3px 10px;
  border-radius: var(--radius-pill);
  background: var(--surface-subtle);
  border: 1px solid var(--border);
  color: var(--ink-secondary);
}

.arch-status.is-done {
  background: var(--success-soft);
  border-color: var(--success-border);
  color: var(--success);
}

.arch-platform {
  margin: 0;
  font-size: 16px;
  font-weight: 700;
  color: var(--ink);
  letter-spacing: -0.015em;
}

.arch-stack {
  margin: 0;
  font-size: 12px;
  color: var(--accent-ink);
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
