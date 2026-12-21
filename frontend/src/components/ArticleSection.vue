<script setup>
import { ref } from 'vue'
import { articleSection } from '../data/projectData.js'

const copied = ref(false)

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
  <section id="articulo" class="section" aria-labelledby="articulo-title">
    <div class="container">
      <div class="section-head">
        <div>
          <span class="section-kicker">Documentación científica</span>
          <h2 id="articulo-title" class="section-title">Artículo y resumen técnico</h2>
          <p class="section-desc">
            Estructura editorial lista para publicar como preprint o memoria técnica una vez que
            concluyan los experimentos en PyTorch.
          </p>
        </div>
        <span class="status-pill">{{ articleSection.status }}</span>
      </div>

      <article class="paper-card">
        <header class="paper-header">
          <h3 class="paper-title">{{ articleSection.title }}</h3>
          <p class="paper-authors">{{ articleSection.authors }}</p>
        </header>

        <div class="paper-abstract">
          <span class="sub-label">Resumen (Abstract)</span>
          <p>{{ articleSection.abstract }}</p>
        </div>

        <div class="paper-columns">
          <div>
            <h4 class="sub-heading">Aportes y hallazgos esperados</h4>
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

        <div class="paper-footer-grid">
          <div>
            <h4 class="sub-heading">Referencias base</h4>
            <ol class="ref-list">
              <li v-for="refItem in articleSection.references" :key="refItem">{{ refItem }}</li>
            </ol>
          </div>

          <div class="bibtex-box">
            <div class="bibtex-head">
              <span class="sub-label" style="margin: 0;">Cita BibTeX</span>
              <button
                id="copy-bibtex-btn"
                type="button"
                class="btn btn-secondary copy-btn"
                @click="copyBibtex"
              >
                {{ copied ? 'Copiado' : 'Copiar BibTeX' }}
              </button>
            </div>
            <pre class="bibtex-code mono"><code>{{ articleSection.bibtex }}</code></pre>
          </div>
        </div>
      </article>
    </div>
  </section>
</template>

<style scoped>
.status-pill {
  display: inline-flex;
  align-items: center;
  padding: 6px 12px;
  border-radius: 999px;
  font-size: 12px;
  font-weight: 600;
  background: var(--surface);
  border: 1px solid var(--border-strong);
  color: var(--ink-secondary);
  white-space: nowrap;
}

.paper-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  padding: 32px;
  box-shadow: var(--shadow-sm);
}

.paper-header {
  border-bottom: 1px solid var(--border);
  padding-bottom: 18px;
  margin-bottom: 22px;
}

.paper-title {
  margin: 0 0 8px;
  font-size: clamp(20px, 2.2vw, 24px);
  font-weight: 700;
  line-height: 1.3;
  letter-spacing: -0.02em;
  color: var(--ink);
  max-width: 780px;
}

.paper-authors {
  margin: 0;
  font-size: 13.5px;
  color: var(--ink-muted);
}

.paper-abstract {
  background: var(--surface-subtle);
  border: 1px solid var(--border);
  border-radius: var(--radius-md);
  padding: 18px 20px;
  margin-bottom: 24px;
}

.paper-abstract p {
  margin: 0;
  font-size: 14.5px;
  color: var(--ink-secondary);
  line-height: 1.65;
}

.sub-label {
  display: block;
  font-size: 11.5px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  color: var(--accent-ink);
  margin-bottom: 8px;
}

.paper-columns {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 28px;
  margin-bottom: 28px;
}

.sub-heading {
  margin: 0 0 10px;
  font-size: 14px;
  font-weight: 650;
  color: var(--ink);
}

.clean-list,
.ref-list {
  margin: 0;
  padding-left: 18px;
  display: flex;
  flex-direction: column;
  gap: 8px;
  font-size: 13.5px;
  color: var(--ink-secondary);
  line-height: 1.55;
}

.paper-footer-grid {
  display: grid;
  grid-template-columns: minmax(0, 1.1fr) minmax(0, 0.9fr);
  gap: 28px;
  padding-top: 22px;
  border-top: 1px solid var(--border);
  align-items: start;
}

.bibtex-box {
  background: #f6f8f7;
  border: 1px solid var(--border);
  border-radius: var(--radius-md);
  padding: 14px 16px;
}

.bibtex-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  margin-bottom: 10px;
}

.copy-btn {
  height: 30px;
  padding: 0 10px;
  font-size: 12px;
}

.bibtex-code {
  margin: 0;
  font-size: 11.5px;
  line-height: 1.5;
  color: var(--ink);
  overflow-x: auto;
}

@media (max-width: 860px) {
  .paper-card {
    padding: 22px;
  }

  .paper-columns,
  .paper-footer-grid {
    grid-template-columns: 1fr;
  }
}
</style>
