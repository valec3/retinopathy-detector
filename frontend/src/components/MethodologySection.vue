<script setup>
import { ref, computed } from 'vue'
import { useScrollReveal, updateSpotlight } from '../composables/useScrollReveal.js'
import { datasetInfo, methodologySteps, experimentConfig } from '../data/projectData.js'

const { targetRef: sectionRef, isVisible } = useScrollReveal({ threshold: 0.1 })
const activeStepIdx = ref(0)
const activeStep = computed(() => methodologySteps[activeStepIdx.value])
</script>

<template>
  <section id="metodologia" ref="sectionRef" class="section section-dark-alt" aria-labelledby="metodologia-title">
    <div class="container">
      <div class="section-head reveal" :class="{ 'is-visible': isVisible }">
        <div>
          <span class="section-kicker">Diseño experimental</span>
          <h2 id="metodologia-title" class="section-title">Metodología, datos y pipeline de ML</h2>
          <p class="section-desc">
            Explora cada etapa del flujo desde las imágenes clínicas de fondo de ojo hasta la
            inferencia con explicabilidad visual.
          </p>
        </div>
      </div>

      <!-- Showcase APTOS 2019 -->
      <article class="panel dataset-card reveal" :class="{ 'is-visible': isVisible }" @mousemove="updateSpotlight">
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
            class="btn btn-primary dataset-link"
          >
            <span>Explorar en Kaggle</span>
            <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
              <path d="M7 17 17 7" />
              <path d="M7 7h10v10" />
            </svg>
          </a>
        </div>

        <dl class="dataset-facts">
          <div v-for="fact in datasetInfo.facts" :key="fact.label" class="fact-item">
            <dt>{{ fact.label }}</dt>
            <dd>{{ fact.value }}</dd>
          </div>
        </dl>
      </article>

      <!-- Explorador interactivo de etapas -->
      <div class="pipeline-explorer reveal" :class="{ 'is-visible': isVisible }">
        <div class="step-selector" role="tablist" aria-label="Etapas del pipeline de ML">
          <button
            v-for="(item, idx) in methodologySteps"
            :key="item.step"
            type="button"
            role="tab"
            :aria-selected="activeStepIdx === idx"
            class="step-tab"
            :class="{ 'is-active': activeStepIdx === idx }"
            @click="activeStepIdx = idx"
          >
            <span class="tab-num mono">{{ item.step }}</span>
            <span class="tab-title">{{ item.title }}</span>
          </button>
        </div>

        <article class="panel step-stage" @mousemove="updateSpotlight">
          <transition name="stage-fade" mode="out-in">
            <div :key="activeStep.step" class="stage-inner">
              <span class="stage-badge mono">Etapa {{ activeStep.step }} / 0{{ methodologySteps.length }}</span>
              <h3 class="stage-title">{{ activeStep.title }}</h3>
              <p class="stage-desc">{{ activeStep.description }}</p>
            </div>
          </transition>

          <div class="stage-nav">
            <button
              type="button"
              class="btn btn-secondary btn-sm"
              :disabled="activeStepIdx === 0"
              @click="activeStepIdx = Math.max(0, activeStepIdx - 1)"
            >
              Anterior
            </button>
            <button
              type="button"
              class="btn btn-primary btn-sm"
              :disabled="activeStepIdx === methodologySteps.length - 1"
              @click="activeStepIdx = Math.min(methodologySteps.length - 1, activeStepIdx + 1)"
            >
              Siguiente etapa
            </button>
          </div>
        </article>
      </div>

      <div class="panel config-panel reveal" :class="{ 'is-visible': isVisible }" @mousemove="updateSpotlight">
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
.section-dark-alt {
  background:
    radial-gradient(ellipse 60% 45% at 80% 10%, rgba(52, 168, 83, 0.08), transparent 65%),
    var(--bg-elevated);
  border-top: 1px solid var(--border);
  border-bottom: 1px solid var(--border);
}

.dataset-card {
  margin-bottom: 24px;
  border-color: rgba(66, 133, 244, 0.25);
  background: linear-gradient(135deg, rgba(66, 133, 244, 0.12) 0%, rgba(16, 22, 30, 0.86) 65%);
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
  letter-spacing: 0.06em;
  color: #8ab4f8;
  margin-bottom: 6px;
}

.dataset-title {
  margin: 0 0 8px;
  font-size: 22px;
  font-weight: 700;
  color: #ffffff;
  letter-spacing: -0.02em;
}

.dataset-desc {
  margin: 0;
  font-size: 14.5px;
  color: var(--ink-secondary);
  line-height: 1.6;
  max-width: 720px;
}

.dataset-link {
  text-decoration: none;
  flex-shrink: 0;
}

.dataset-facts {
  margin: 22px 0 0;
  padding-top: 18px;
  border-top: 1px solid rgba(255, 255, 255, 0.1);
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 14px 20px;
}

.fact-item dt {
  font-size: 11px;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: var(--ink-muted);
  margin-bottom: 4px;
}

.fact-item dd {
  margin: 0;
  font-size: 13.5px;
  font-weight: 500;
  color: var(--ink);
}

/* Interactive Pipeline Explorer */
.pipeline-explorer {
  display: grid;
  grid-template-columns: minmax(0, 0.88fr) minmax(0, 1.12fr);
  gap: 20px;
  margin-bottom: 24px;
  align-items: stretch;
}

.step-selector {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.step-tab {
  display: flex;
  align-items: center;
  gap: 12px;
  text-align: left;
  padding: 14px 16px;
  border-radius: var(--radius-sm);
  border: 1px solid var(--border);
  background: rgba(255, 255, 255, 0.03);
  color: var(--ink-secondary);
  cursor: pointer;
  transition: background-color 0.18s ease, border-color 0.18s ease, transform 0.18s ease,
    color 0.18s ease;
}

.step-tab:hover {
  background: rgba(255, 255, 255, 0.07);
  color: #ffffff;
  transform: translateX(3px);
}

.step-tab.is-active {
  background: rgba(66, 133, 244, 0.16);
  border-color: rgba(66, 133, 244, 0.5);
  color: #ffffff;
  box-shadow: 0 8px 24px -14px rgba(66, 133, 244, 0.65);
}

.tab-num {
  font-size: 12px;
  font-weight: 600;
  padding: 4px 8px;
  border-radius: 6px;
  background: rgba(255, 255, 255, 0.08);
  color: var(--ink-secondary);
}

.step-tab.is-active .tab-num {
  background: var(--accent);
  color: #ffffff;
}

.tab-title {
  font-size: 14px;
  font-weight: 600;
}

.step-stage {
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  min-height: 290px;
}

.stage-badge {
  display: inline-block;
  font-size: 11.5px;
  font-weight: 600;
  color: #8ab4f8;
  background: rgba(66, 133, 244, 0.14);
  border: 1px solid rgba(66, 133, 244, 0.3);
  padding: 4px 12px;
  border-radius: var(--radius-pill);
  margin-bottom: 16px;
}

.stage-title {
  margin: 0 0 12px;
  font-size: clamp(22px, 2.5vw, 28px);
  font-weight: 700;
  color: #ffffff;
  letter-spacing: -0.025em;
}

.stage-desc {
  margin: 0;
  font-size: 15.5px;
  line-height: 1.65;
  color: var(--ink-secondary);
  max-width: 520px;
}

.stage-nav {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  margin-top: 28px;
  padding-top: 18px;
  border-top: 1px solid var(--border);
}

.btn-sm {
  height: 38px;
  padding: 0 18px;
  font-size: 13px;
}

.stage-fade-enter-active,
.stage-fade-leave-active {
  transition: opacity 0.2s ease, transform 0.2s ease;
}

.stage-fade-enter-from {
  opacity: 0;
  transform: translateY(8px);
}

.stage-fade-leave-to {
  opacity: 0;
  transform: translateY(-6px);
}

.config-panel {
  padding: 24px;
}

.config-grid {
  margin: 0;
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 18px 20px;
}

.config-item dt {
  font-size: 11px;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: var(--ink-muted);
  margin-bottom: 4px;
}

.config-item dd {
  margin: 0;
  font-size: 12.5px;
  color: var(--ink);
  font-weight: 500;
  line-height: 1.45;
}

@media (max-width: 960px) {
  .pipeline-explorer {
    grid-template-columns: 1fr;
  }

  .dataset-facts,
  .config-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 600px) {
  .dataset-facts,
  .config-grid {
    grid-template-columns: 1fr;
  }
}
</style>
