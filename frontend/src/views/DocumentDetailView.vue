<template>
  <div v-if="loading" class="text-muted">Cargando documento...</div>
  <div v-else-if="!doc">
    <p>Documento no encontrado.</p>
    <router-link to="/documents">Volver</router-link>
  </div>
  <div v-else>
    <div class="flex-between mb-2">
      <div>
        <router-link to="/documents" class="text-sm">&larr; Volver a documentos</router-link>
        <h1 style="margin-top: 0.5rem;">{{ doc.original_filename }}</h1>
      </div>
      <div class="flex gap-1">
        <StatusBadge :status="doc.status" />
        <button class="btn btn-sm btn-secondary" @click="reprocess" :disabled="reprocessing">
          {{ reprocessing ? 'Reprocesando...' : 'Reprocesar' }}
        </button>
        <a :href="fileUrl" target="_blank" class="btn btn-sm btn-secondary">Descargar</a>
      </div>
    </div>

    <!-- Info -->
    <div class="grid-3 mb-2">
      <div class="card">
        <div class="text-sm text-muted">Tipo detectado</div>
        <strong>{{ doc.detected_type || 'Sin clasificar' }}</strong>
      </div>
      <div class="card">
        <div class="text-sm text-muted">Confianza OCR</div>
        <strong>{{ doc.ocr_confidence ? (doc.ocr_confidence * 100).toFixed(1) + '%' : '-' }}</strong>
      </div>
      <div class="card">
        <div class="text-sm text-muted">Páginas</div>
        <strong>{{ doc.page_count || '-' }}</strong>
      </div>
    </div>

    <!-- Error -->
    <div v-if="doc.error_message" class="card" style="border-left: 3px solid var(--danger);">
      <div class="card-header" style="color: var(--danger);">Error</div>
      <p class="text-sm">{{ doc.error_message }}</p>
    </div>

    <!-- Tabs -->
    <div class="tabs">
      <div :class="['tab', { active: activeTab === 'ocr' }]" @click="activeTab = 'ocr'">Texto OCR</div>
      <div :class="['tab', { active: activeTab === 'extracted' }]" @click="activeTab = 'extracted'">Datos extraídos</div>
      <div :class="['tab', { active: activeTab === 'correct' }]" @click="activeTab = 'correct'">Corrección</div>
      <div :class="['tab', { active: activeTab === 'logs' }]" @click="activeTab = 'logs'; loadLogs()">Logs</div>
      <div :class="['tab', { active: activeTab === 'export' }]" @click="activeTab = 'export'">Exportar</div>
    </div>

    <!-- OCR Tab -->
    <div v-if="activeTab === 'ocr'" class="card">
      <div v-if="doc.ocr_text" class="ocr-text">{{ doc.ocr_text }}</div>
      <p v-else class="text-muted">Sin texto OCR disponible.</p>
    </div>

    <!-- Extracted Data Tab -->
    <div v-if="activeTab === 'extracted'" class="card">
      <div v-if="displayData && Object.keys(displayData).length">
        <table>
          <thead><tr><th>Campo</th><th>Valor</th></tr></thead>
          <tbody>
            <tr v-for="(value, key) in flatFields" :key="key">
              <td><strong>{{ key }}</strong></td>
              <td>{{ value }}</td>
            </tr>
          </tbody>
        </table>
        <div v-if="displayData.lineas" class="mt-2">
          <h3 class="text-sm mb-1">Líneas de detalle</h3>
          <div class="json-viewer">{{ JSON.stringify(displayData.lineas, null, 2) }}</div>
        </div>
      </div>
      <p v-else class="text-muted">Sin datos extraídos.</p>
      <div v-if="doc.extracted_data_json" class="mt-2">
        <details>
          <summary class="text-sm text-muted" style="cursor: pointer;">Ver JSON completo</summary>
          <div class="json-viewer mt-2">{{ JSON.stringify(displayData, null, 2) }}</div>
        </details>
      </div>
    </div>

    <!-- Correction Tab -->
    <div v-if="activeTab === 'correct'" class="card">
      <div class="card-header">Corrección manual</div>
      <p class="text-sm text-muted mb-2">Edita los campos extraídos y guarda la corrección.</p>

      <div v-if="correctionFields">
        <div class="form-group" v-for="(value, key) in correctionFields" :key="key">
          <label>{{ key }}</label>
          <input v-model="correctionFields[key]" class="form-control" />
        </div>
        <div class="form-group">
          <label>Notas</label>
          <textarea v-model="correctionNotes" class="form-control" placeholder="Notas sobre la corrección..."></textarea>
        </div>
        <button class="btn btn-success" @click="saveCorrection" :disabled="saving">
          {{ saving ? 'Guardando...' : 'Guardar corrección' }}
        </button>
      </div>
      <p v-else class="text-muted">No hay datos para corregir. Procesa el documento primero.</p>
    </div>

    <!-- Logs Tab -->
    <div v-if="activeTab === 'logs'" class="card">
      <div v-if="logs.length" class="table-wrapper">
        <table>
          <thead><tr><th>Paso</th><th>Estado</th><th>Mensaje</th><th>Duración</th><th>Fecha</th></tr></thead>
          <tbody>
            <tr v-for="log in logs" :key="log.id">
              <td>{{ log.step }}</td>
              <td><StatusBadge :status="log.status === 'completed' ? 'processed' : log.status === 'error' ? 'error' : 'processing'" /></td>
              <td class="text-sm">{{ log.message || '-' }}</td>
              <td class="text-sm">{{ log.duration_ms ? log.duration_ms + 'ms' : '-' }}</td>
              <td class="text-sm">{{ formatDate(log.created_at) }}</td>
            </tr>
          </tbody>
        </table>
      </div>
      <p v-else class="text-muted">Sin logs de procesamiento.</p>
    </div>

    <!-- Export Tab -->
    <div v-if="activeTab === 'export'" class="card">
      <div class="card-header">Exportar resultado</div>
      <div class="flex gap-1 mt-2">
        <button class="btn btn-primary" @click="exportData('json')">JSON</button>
        <button class="btn btn-primary" @click="exportData('csv')">CSV</button>
        <button class="btn btn-primary" @click="exportData('text')">Texto</button>
      </div>
      <div v-if="exportResult" class="mt-2">
        <div class="json-viewer">{{ exportResult }}</div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, watch } from 'vue'
import { useRoute } from 'vue-router'
import { documentsApi, exportApi } from '@/services/api'
import { useNotificationStore } from '@/stores/notifications'
import StatusBadge from '@/components/StatusBadge.vue'

const props = defineProps<{ id: string }>()
const route = useRoute()
const notifs = useNotificationStore()

const loading = ref(true)
const doc = ref<any>(null)
const activeTab = ref('ocr')
const logs = ref<any[]>([])
const reprocessing = ref(false)
const saving = ref(false)
const correctionFields = ref<Record<string, any> | null>(null)
const correctionNotes = ref('')
const exportResult = ref('')

const fileUrl = computed(() => documentsApi.getFile(props.id))

const displayData = computed(() => doc.value?.corrected_data_json || doc.value?.extracted_data_json || {})

const flatFields = computed(() => {
  const d = displayData.value
  if (!d) return {}
  const result: Record<string, any> = {}
  for (const [k, v] of Object.entries(d)) {
    if (k !== 'lineas' && typeof v !== 'object') result[k] = v
  }
  return result
})

function formatDate(d: string) {
  return new Date(d).toLocaleString('es-ES', { dateStyle: 'short', timeStyle: 'short' })
}

async function loadDocument() {
  loading.value = true
  try {
    const { data } = await documentsApi.get(props.id)
    doc.value = data
    initCorrectionFields()
  } catch { doc.value = null } finally {
    loading.value = false
  }
}

function initCorrectionFields() {
  const data = doc.value?.corrected_data_json || doc.value?.extracted_data_json
  if (data) {
    correctionFields.value = { ...data }
    // Quitar campos complejos
    if (correctionFields.value?.lineas) {
      delete correctionFields.value.lineas
    }
  } else {
    correctionFields.value = null
  }
}

async function loadLogs() {
  try {
    const { data } = await documentsApi.getLogs(props.id)
    logs.value = data
  } catch { /* empty */ }
}

async function reprocess() {
  reprocessing.value = true
  try {
    await documentsApi.reprocess(props.id)
    notifs.show('Reprocesamiento encolado', 'success')
    // Poll cada 3s para actualizar estado
    pollStatus()
  } catch { notifs.show('Error al reprocesar', 'error') }
  finally { reprocessing.value = false }
}

async function saveCorrection() {
  if (!correctionFields.value) return
  saving.value = true
  try {
    await documentsApi.correct(props.id, correctionFields.value, correctionNotes.value)
    notifs.show('Corrección guardada', 'success')
    await loadDocument()
  } catch (e: any) {
    notifs.show(e.response?.data?.detail || 'Error al guardar', 'error')
  } finally { saving.value = false }
}

async function exportData(format: 'json' | 'csv' | 'text') {
  try {
    let data: any
    if (format === 'json') {
      const resp = await exportApi.json(props.id)
      data = JSON.stringify(resp.data, null, 2)
    } else if (format === 'csv') {
      const resp = await exportApi.csv(props.id)
      data = resp.data
    } else {
      const resp = await exportApi.text(props.id)
      data = resp.data
    }
    exportResult.value = data
  } catch { notifs.show('Error al exportar', 'error') }
}

let pollTimer: ReturnType<typeof setInterval> | null = null

function pollStatus() {
  if (pollTimer) clearInterval(pollTimer)
  pollTimer = setInterval(async () => {
    await loadDocument()
    if (doc.value && !['pending', 'processing'].includes(doc.value.status)) {
      if (pollTimer) clearInterval(pollTimer)
      pollTimer = null
    }
  }, 3000)
}

onMounted(() => {
  loadDocument()
})

// Limpiar polling al desmontar
import { onUnmounted } from 'vue'
onUnmounted(() => { if (pollTimer) clearInterval(pollTimer) })

// Auto-poll si está procesando
watch(() => doc.value?.status, (status) => {
  if (status === 'processing' || status === 'pending') pollStatus()
})
</script>
