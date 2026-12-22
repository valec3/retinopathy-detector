<script setup>
import { ref } from 'vue'
import { useScrollReveal, updateSpotlight } from '../composables/useScrollReveal.js'
import { articleSection } from '../data/projectData.js'

const { targetRef: sectionRef, isVisible } = useScrollReveal({ threshold: 0.1 })
const activeTab = ref('abstract')
const copied = ref(false)

const tabs = [
  { id: 'abstract', label: 'Resumen' },
  { id: 'findings', label: 'Hallazgos y límites' },
  { id: 'refs', label: 'Referencias' },
  { id: 'bibtex', label: 'BibTeX' },
]

async function copyBibtex() {
  try {
    await navigator.clipboard.writeText(articleSection.bibtex)
    copied.value = true
    setTimeout(() => {
      copied.value = false
    }, 2200)
  } catch {
    copied.value = false
  }
}
</script>

<template>
  <section id="articulo" ref="sectionRef" class="section" aria-labelledby="articulo-title">
    <div class="container">
      <div class="section-head reveal" :class="{ 'is-visible': isVisible }">
        <div>
          <span class="section-kicker">Documentación científica</span>
          <h2 id="articulo-title" class="section-title">Artículo y resumen técnico</h2>
          <p class="section-desc">
            Síntesis editorial preparada para publicación o memoria técnica sobre la metodología y
            resultados de RetinaLens.
          </p>
        </div>
        <span class="status-pill">{{ articleSection.status }}</span>
      </div>

      <article class="panel paper-card reveal" :class="{ 'is-visible': isVisible }" @mousemove="updateSpotlight">
        <header class="paper-header">
          <div>
            <h3 class="paper-title">{{ articleSection.title }}</h3>
            <p class="paper-authors">{{ articleSection.authors }}</p>
          </div>
          <div class="segmented" role="tablist" aria-label="Secciones del artículo">
            <button
              v-for="tab in tabs"
              :key="tab.id"
              type="button"
              role="tab"
              :aria-selected="activeTab === tab.id"
              class="seg-btn"
              :class="{ active: activeTab === tab.id }"
              @click="activeTab = tab.id"
            >
              {{ tab.label }}
            </button>
          </div>
        </header>

        <transition name="tab-fade" mode="out-in">
          <div v-if="activeTab === 'abstract'" key="abstract" class="paper-abstract">
            <span class="sub-label">Resumen (Abstract)</span>
            <p>{{ articleSection.abstract }}</p>
          </div>

          <div v-else-if="activeTab === 'findings'" key="findings" class="paper-columns">
            <div>
              <h4 class="sub-heading">Aportes y hallazgos clave</h4>
              <ul class="clean-list">
                <li v-for="item in articleSection.keyFindings" :key="item">{{ item }}</li>
              </ul>
            </div>
            <div>
              <h4 class="sub-heading">Limitaciones y uso responsable</h4>
              <ul class="clean-list">
                <li v-for="item in articleSection.limitations" :key="item">{{ item }}</li>
              </ul>
            </div>
          </div>

          <div v-else-if="activeTab === 'refs'" key="refs">
            <h4 class="sub-heading">Referencias bibliográficas</h4>
            <ol class="ref-list">
              <li v-for="refItem in articleSection.references" :key="refItem">{{ refItem }}</li>
            </ol>
          </div>

          <div v-else key="bibtex" class="bibtex-box">
            <div class="bibtex-head">
              <span class="sub-label" style="margin: 0;">Cita en formato BibTeX</span>
              <button
                id="copy-bibtex-btn"
                type="button"
                class="btn btn-primary copy-btn"
                @click="copyBibtex"
              >
                {{ copied ? 'Copiado' : 'Copiar BibTeX' }}
              </button>
            </div>
            <pre class="bibtex-code mono"><code>{{ articleSection.bibtex }}</code></pre>
          </div>
        </transition>
      </article>
    </div>
  </section>
</template>

<style scoped>
.status-pill {
  display: inline-flex;
  align-items: center;
  padding: 6px 14px;
  border-radius: var(--radius-pill);
  font-size: 12px;
  font-weight: 600;
  background: rgba(255, 255, 255, 0.06);
  border: 1px solid var(--border-strong);
  color: var(--ink-secondary);
  white-space: nowrap;
}

.paper-card {
  padding: 32px;
}

.paper-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 20px;
  border-bottom: 1px solid var(--border);
  padding-bottom: 22px;
  margin-bottom: 24px;
  flex-wrap: wrap;
}

.paper-header .segmented {
  max-width: 100%;
  flex-wrap: wrap;
}

.paper-title {
  margin: 0 0 8px;
  font-size: clamp(18px, 2.2vw, 25px);
  font-weight: 700;
  line-height: 1.28;
  letter-spacing: -0.02em;
  color: #ffffff;
  max-width: 680px;
  overflow-wrap: break-word;
}

.paper-authors {
  margin: 0;
  font-size: 13.5px;
  color: var(--ink-muted);
}

.paper-abstract {
  background: rgba(255, 255, 255, 0.03);
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  padding: 22px 24px;
}

.paper-abstract p {
  margin: 0;
  font-size: 15px;
  color: var(--ink-secondary);
  line-height: 1.7;
  overflow-wrap: break-word;
}

.sub-label {
  display: block;
  font-size: 11px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: #8ab4f8;
  margin-bottom: 10px;
}

.paper-columns {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 28px;
}

.sub-heading {
  margin: 0 0 12px;
  font-size: 14.5px;
  font-weight: 600;
  color: #ffffff;
}

.clean-list,
.ref-list {
  margin: 0;
  padding-left: 18px;
  display: flex;
  flex-direction: column;
  gap: 10px;
  font-size: 14px;
  color: var(--ink-secondary);
  line-height: 1.6;
  overflow-wrap: break-word;
}

.bibtex-box {
  background: #070a0f;
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  padding: 18px 20px;
  max-width: 100%;
  overflow: hidden;
}

.bibtex-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 12px;
  flex-wrap: wrap;
}

.copy-btn {
  height: 34px;
  padding: 0 16px;
  font-size: 12.5px;
}

.bibtex-code {
  margin: 0;
  font-size: 12px;
  line-height: 1.6;
  color: #a8c7fa;
  overflow-x: auto;
  max-width: 100%;
  -webkit-overflow-scrolling: touch;
}

.tab-fade-enter-active,
.tab-fade-leave-active {
  transition: opacity 0.18s ease, transform 0.18s ease;
}

.tab-fade-enter-from {
  opacity: 0;
  transform: translateY(6px);
}

.tab-fade-leave-to {
  opacity: 0;
  transform: translateY(-4px);
}

@media (max-width: 900px) {
  .paper-header {
    flex-direction: column;
    align-items: stretch;
    gap: 16px;
  }

  .paper-header .segmented {
    align-self: flex-start;
  }

  .paper-columns {
    grid-template-columns: 1fr;
    gap: 22px;
  }
}

@media (max-width: 600px) {
  .paper-card {
    padding: 20px 16px;
  }

  .paper-header {
    padding-bottom: 16px;
    margin-bottom: 18px;
  }

  .paper-header .segmented {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    width: 100%;
    border-radius: var(--radius-sm);
    padding: 4px;
    gap: 4px;
  }

  .paper-header .seg-btn {
    border-radius: var(--radius-xs);
    text-align: center;
    padding: 9px 10px;
    font-size: 12px;
    white-space: normal;
    line-height: 1.25;
  }

  .paper-abstract {
    padding: 16px;
  }

  .paper-abstract p,
  .clean-list,
  .ref-list {
    font-size: 13.5px;
    line-height: 1.62;
  }

  .bibtex-box {
    padding: 14px;
  }

  .bibtex-code {
    font-size: 11px;
  }

  .copy-btn {
    width: 100%;
  }
}
</style>
