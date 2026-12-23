<script setup>
defineProps({
  items: { type: Array, required: true },
  activeId: { type: String, default: '' },
})

const emit = defineEmits(['select', 'clear'])

function formatPercent(val) {
  return `${(Number(val || 0) * 100).toFixed(1)}%`
}
</script>

<template>
  <div v-if="items.length" class="history-wrap">
    <div class="history-head">
      <span class="history-title">Historial de la sesión</span>
      <button type="button" class="btn btn-ghost history-clear" @click="emit('clear')">
        Limpiar
      </button>
    </div>

    <div class="history-strip">
      <button
        v-for="entry in items"
        :key="entry.id"
        type="button"
        class="history-item"
        :class="{ 'is-active': activeId === entry.id }"
        @click="emit('select', entry)"
      >
        <img :src="entry.previewUrl" :alt="entry.fileName" class="history-thumb" />
        <div class="history-info">
          <span class="history-name" :title="entry.fileName">{{ entry.fileName }}</span>
          <span class="history-meta mono">
            {{ entry.result.top_prediction?.label }} ·
            {{ formatPercent(entry.result.top_prediction?.confidence) }}
          </span>
        </div>
      </button>
    </div>
  </div>
</template>

<style scoped>
.history-wrap {
  margin-top: 22px;
  padding: 16px 18px;
  border-radius: var(--radius-md);
  background: var(--surface);
  border: 1px solid var(--border);
}

.history-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 12px;
}

.history-title {
  font-size: 12px;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: var(--ink-muted);
}

.history-clear {
  height: 28px;
  padding: 0 10px;
  font-size: 12px;
}

.history-strip {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(220px, 1fr));
  gap: 10px;
}

.history-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 8px 10px;
  border-radius: var(--radius-sm);
  border: 1px solid var(--border);
  background: rgba(255, 255, 255, 0.03);
  color: var(--ink);
  cursor: pointer;
  text-align: left;
  transition: border-color 0.16s ease, background-color 0.16s ease;
  min-width: 0;
}

.history-item:hover {
  background: rgba(255, 255, 255, 0.07);
  border-color: var(--border-strong);
}

.history-item.is-active {
  background: rgba(66, 133, 244, 0.14);
  border-color: rgba(66, 133, 244, 0.5);
}

.history-thumb {
  width: 40px;
  height: 40px;
  border-radius: 8px;
  object-fit: cover;
  background: #020305;
  flex-shrink: 0;
}

.history-info {
  display: flex;
  flex-direction: column;
  gap: 2px;
  min-width: 0;
}

.history-name {
  font-size: 12.5px;
  font-weight: 600;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.history-meta {
  font-size: 11px;
  color: var(--ink-muted);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
</style>
