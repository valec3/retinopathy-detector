<script setup>
import { useScrollReveal, updateSpotlight } from '../composables/useScrollReveal.js'
import { architectureLayers } from '../data/projectData.js'

const { targetRef: sectionRef, isVisible } = useScrollReveal({ threshold: 0.1 })
</script>

<template>
  <section id="arquitectura" ref="sectionRef" class="section section-arch" aria-labelledby="arquitectura-title">
    <div class="container">
      <div class="section-head reveal" :class="{ 'is-visible': isVisible }">
        <div>
          <span class="section-kicker">Ingeniería del sistema</span>
          <h2 id="arquitectura-title" class="section-title">Arquitectura tecnológica</h2>
          <p class="section-desc">
            Diseño modular en tres capas independientes que facilita la iteración del modelo, las
            pruebas automatizadas y la integración con la interfaz web.
          </p>
        </div>
      </div>

      <div class="arch-grid reveal" :class="{ 'is-visible': isVisible }">
        <article
          v-for="(item, idx) in architectureLayers"
          :key="item.layer"
          class="panel arch-card"
          @mousemove="updateSpotlight"
        >
          <div class="arch-head">
            <span class="arch-index mono">0{{ idx + 1 }}</span>
            <span class="arch-layer mono">{{ item.layer }}</span>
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
.section-arch {
  background:
    radial-gradient(ellipse 60% 45% at 20% 80%, rgba(66, 133, 244, 0.08), transparent 65%),
    var(--bg-elevated);
  border-top: 1px solid var(--border);
  border-bottom: 1px solid var(--border);
}

.arch-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 18px;
}

.arch-card {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.arch-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  margin-bottom: 4px;
}

.arch-index {
  font-size: 12px;
  font-weight: 700;
  width: 30px;
  height: 30px;
  border-radius: 50%;
  display: grid;
  place-items: center;
  background: rgba(66, 133, 244, 0.16);
  border: 1px solid rgba(66, 133, 244, 0.4);
  color: #8ab4f8;
}

.arch-layer {
  font-size: 11.5px;
  font-weight: 600;
  color: var(--ink-muted);
  text-transform: uppercase;
  letter-spacing: 0.06em;
}

.arch-platform {
  margin: 0;
  font-size: 17px;
  font-weight: 700;
  color: #ffffff;
  letter-spacing: -0.015em;
}

.arch-stack {
  margin: 0;
  font-size: 12px;
  color: #8ab4f8;
  font-weight: 500;
}

.arch-details {
  margin: 4px 0 0;
  font-size: 13.5px;
  color: var(--ink-secondary);
  line-height: 1.6;
}

@media (max-width: 900px) {
  .arch-grid {
    grid-template-columns: 1fr;
  }
}
</style>
