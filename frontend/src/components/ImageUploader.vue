<script setup>
import { ref, watch } from 'vue'
import { updateSpotlight } from '../composables/useScrollReveal.js'

const props = defineProps({
  file: { type: File, default: null },
  previewUrl: { type: String, default: '' },
  loading: { type: Boolean, default: false },
})

const emit = defineEmits(['file-selected', 'clear', 'analyze', 'use-sample'])

const isDragging = ref(false)
const validationError = ref('')
const dimensions = ref('')
const fileInputRef = ref(null)

const MAX_BYTES = 10 * 1024 * 1024
const ALLOWED_TYPES = ['image/jpeg', 'image/png', 'image/webp']

watch(
  () => props.previewUrl,
  (url) => {
    dimensions.value = ''
    if (!url) return
    const img = new Image()
    img.onload = () => {
      dimensions.value = `${img.naturalWidth} × ${img.naturalHeight} px`
    }
    img.src = url
  },
  { immediate: true }
)

function formatBytes(bytes) {
  if (!bytes) return '0 KB'
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`
  return `${(bytes / (1024 * 1024)).toFixed(2)} MB`
}

function validateAndEmit(selectedFile) {
  validationError.value = ''
  if (!selectedFile) return

  if (!ALLOWED_TYPES.includes(selectedFile.type)) {
    validationError.value = 'Formato no compatible. Sube una imagen JPG, PNG o WEBP.'
    return
  }

  if (selectedFile.size > MAX_BYTES) {
    validationError.value = 'La imagen supera el límite de 10 MB.'
    return
  }

  emit('file-selected', selectedFile)
}

function onFileChange(event) {
  const [selected] = event.target.files || []
  validateAndEmit(selected)
  event.target.value = ''
}

function onDrop(event) {
  isDragging.value = false
  if (props.loading) return
  const [dropped] = event.dataTransfer?.files || []
  validateAndEmit(dropped)
}

function openPicker() {
  if (props.loading) return
  fileInputRef.value?.click()
}
</script>

<template>
  <section class="panel" aria-labelledby="upload-title" @mousemove="updateSpotlight">
    <div class="panel-header">
      <h2 id="upload-title" class="panel-title">Imagen de fondo de ojo</h2>
      <span class="panel-hint">JPG, PNG o WEBP · máx. 10 MB</span>
    </div>

    <input
      ref="fileInputRef"
      id="retina-file-input"
      type="file"
      accept="image/jpeg,image/png,image/webp"
      class="sr-only"
      @change="onFileChange"
    />

    <!-- Zona de carga cuando no hay archivo -->
    <div
      v-if="!previewUrl"
      id="dropzone"
      class="dropzone"
      :class="{ 'is-dragging': isDragging }"
      role="button"
      tabindex="0"
      aria-label="Seleccionar o arrastrar una imagen de retina"
      @click="openPicker"
      @keydown.enter.prevent="openPicker"
      @keydown.space.prevent="openPicker"
      @dragover.prevent="isDragging = true"
      @dragleave.prevent="isDragging = false"
      @drop.prevent="onDrop"
    >
      <div class="dropzone-icon" aria-hidden="true">
        <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
          <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" />
          <polyline points="17 8 12 3 7 8" />
          <line x1="12" y1="3" x2="12" y2="15" />
        </svg>
      </div>
      <p class="dropzone-title">Arrastra la imagen aquí o haz clic para seleccionarla</p>
      <p class="dropzone-sub">Preferiblemente centrada en la retina, sin recortes ni texto sobrepuesto.</p>
    </div>

    <!-- Vista previa óptica cuando hay imagen -->
    <div
      v-else
      class="preview-stage"
      :class="{ 'is-dragging': isDragging }"
      @dragover.prevent="isDragging = true"
      @dragleave.prevent="isDragging = false"
      @drop.prevent="onDrop"
    >
      <img :src="previewUrl" alt="Vista previa de la imagen de fondo de ojo seleccionada" class="preview-image" />
      <div v-if="loading" class="scan-overlay" aria-hidden="true">
        <div class="scan-line"></div>
      </div>
    </div>

    <div v-if="file" class="file-meta">
      <div class="file-meta-name" :title="file.name">{{ file.name }}</div>
      <div class="file-meta-details mono">
        <span v-if="dimensions">{{ dimensions }}</span>
        <span>{{ formatBytes(file.size) }}</span>
      </div>
    </div>

    <p v-if="validationError" class="inline-error" role="alert">
      {{ validationError }}
    </p>

    <div class="uploader-actions">
      <button
        id="analyze-btn"
        type="button"
        class="btn btn-primary"
        :disabled="!file || loading"
        @click="emit('analyze')"
      >
        <span v-if="loading" class="spinner" aria-hidden="true"></span>
        <span>{{ loading ? 'Analizando…' : 'Analizar imagen' }}</span>
      </button>

      <button
        v-if="!file"
        id="sample-btn"
        type="button"
        class="btn btn-secondary"
        :disabled="loading"
        @click="emit('use-sample')"
      >
        Usar imagen de ejemplo
      </button>

      <template v-else>
        <button
          id="replace-btn"
          type="button"
          class="btn btn-secondary"
          :disabled="loading"
          @click="openPicker"
        >
          Cambiar
        </button>
        <button
          id="clear-btn"
          type="button"
          class="btn btn-ghost"
          :disabled="loading"
          @click="emit('clear')"
        >
          Limpiar
        </button>
      </template>
    </div>
  </section>
</template>

<style scoped>
.sr-only {
  position: absolute;
  width: 1px;
  height: 1px;
  overflow: hidden;
  clip: rect(0, 0, 0, 0);
  white-space: nowrap;
}

.dropzone {
  border: 1.5px dashed var(--border-strong);
  border-radius: var(--radius-md);
  background: var(--surface-subtle);
  padding: 56px 24px;
  text-align: center;
  cursor: pointer;
  transition: border-color 0.16s ease, background-color 0.16s ease;
  min-height: 310px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
}

.dropzone:hover,
.dropzone:focus-visible,
.dropzone.is-dragging {
  border-color: var(--accent);
  background: var(--accent-soft);
  outline: none;
}

.dropzone-icon {
  width: 52px;
  height: 52px;
  border-radius: 14px;
  background: rgba(66, 133, 244, 0.14);
  border: 1px solid rgba(66, 133, 244, 0.35);
  color: #8ab4f8;
  display: grid;
  place-items: center;
  margin-bottom: 16px;
}

.dropzone-title {
  margin: 0 0 6px;
  font-size: 14.5px;
  font-weight: 600;
  color: var(--ink);
}

.dropzone-sub {
  margin: 0;
  font-size: 13px;
  color: var(--ink-muted);
  max-width: 300px;
}

.preview-stage {
  position: relative;
  border-radius: var(--radius-md);
  background: var(--surface-optical);
  overflow: hidden;
  aspect-ratio: 1 / 1;
  max-height: 380px;
  width: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  border: 1px solid rgba(255, 255, 255, 0.12);
}

.preview-stage.is-dragging {
  outline: 2px solid var(--accent);
  outline-offset: 2px;
}

.preview-image {
  max-width: 100%;
  max-height: 100%;
  width: auto;
  height: auto;
  object-fit: contain;
}

.scan-overlay {
  position: absolute;
  inset: 0;
  background: rgba(13, 18, 20, 0.32);
  pointer-events: none;
}

.scan-line {
  position: absolute;
  left: 0;
  right: 0;
  height: 2.5px;
  background: #4285f4;
  box-shadow: 0 0 18px 2px rgba(66, 133, 244, 0.7);
  animation: scan-move 1.5s ease-in-out infinite alternate;
}

@keyframes scan-move {
  from {
    top: 8%;
  }
  to {
    top: 92%;
  }
}

.file-meta {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-top: 12px;
  padding: 9px 12px;
  border-radius: var(--radius-sm);
  background: var(--surface-subtle);
  border: 1px solid var(--border);
  font-size: 12.5px;
}

.file-meta-name {
  font-weight: 500;
  color: var(--ink);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.file-meta-details {
  display: flex;
  gap: 10px;
  color: var(--ink-muted);
  font-size: 11.5px;
  flex-shrink: 0;
}

.inline-error {
  margin: 12px 0 0;
  padding: 10px 12px;
  border-radius: var(--radius-sm);
  background: var(--danger-soft);
  color: var(--danger);
  font-size: 13px;
  font-weight: 500;
}

.uploader-actions {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-top: 16px;
  flex-wrap: wrap;
}

.spinner {
  width: 15px;
  height: 15px;
  border: 2px solid rgba(255, 255, 255, 0.35);
  border-top-color: #ffffff;
  border-radius: 50%;
  animation: spin 0.7s linear infinite;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}
</style>
