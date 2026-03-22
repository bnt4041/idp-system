<template>
  <div>
    <h1>Dashboard</h1>

    <div v-if="loading" class="text-muted">Cargando estadísticas...</div>

    <div v-else>
      <div class="stats-grid">
        <div class="card stat-card">
          <div class="stat-value">{{ stats.total_documents }}</div>
          <div class="stat-label">Total documentos</div>
        </div>
        <div class="card stat-card" v-for="(count, status) in stats.by_status" :key="status">
          <div class="stat-value">{{ count }}</div>
          <div class="stat-label">{{ statusLabel(status as string) }}</div>
        </div>
      </div>

      <div class="card" v-if="stats.by_type && Object.keys(stats.by_type).length">
        <div class="card-header">Por tipo documental</div>
        <table>
          <thead><tr><th>Tipo</th><th>Cantidad</th></tr></thead>
          <tbody>
            <tr v-for="(count, type) in stats.by_type" :key="type">
              <td>{{ type }}</td>
              <td>{{ count }}</td>
            </tr>
          </tbody>
        </table>
      </div>

      <!-- Subida rápida -->
      <div class="card">
        <div class="card-header">Subir documento</div>
        <div class="upload-area" @click="triggerFileInput" @drop.prevent="handleDrop" @dragover.prevent>
          <input type="file" ref="fileInput" @change="handleFileSelect" accept=".pdf,.jpg,.jpeg,.png,.tif,.tiff" />
          <p>Arrastra un archivo o haz clic para seleccionar</p>
          <p class="text-sm text-muted">PDF, JPG, PNG, TIFF (máx. 50MB)</p>
        </div>
        <p v-if="uploading" class="text-muted mt-2">Subiendo...</p>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { dashboardApi, documentsApi } from '@/services/api'
import { useNotificationStore } from '@/stores/notifications'

const router = useRouter()
const notifs = useNotificationStore()

const loading = ref(true)
const uploading = ref(false)
const fileInput = ref<HTMLInputElement>()
const stats = ref<any>({ total_documents: 0, by_status: {}, by_type: {} })

const statusLabels: Record<string, string> = {
  pending: 'Pendientes', processing: 'Procesando',
  processed: 'Procesados', error: 'Con error', corrected: 'Corregidos',
}
const statusLabel = (s: string) => statusLabels[s] || s

onMounted(async () => {
  try {
    const { data } = await dashboardApi.getStats()
    stats.value = data
  } catch { /* empty */ } finally {
    loading.value = false
  }
})

function triggerFileInput() { fileInput.value?.click() }

async function uploadFile(file: File) {
  uploading.value = true
  try {
    const { data } = await documentsApi.upload(file)
    notifs.show(`Documento subido: ${file.name}`, 'success')
    router.push(`/documents/${data.id}`)
  } catch (e: any) {
    notifs.show(e.response?.data?.detail || 'Error subiendo archivo', 'error')
  } finally {
    uploading.value = false
  }
}

function handleFileSelect(e: Event) {
  const input = e.target as HTMLInputElement
  if (input.files?.[0]) uploadFile(input.files[0])
}

function handleDrop(e: DragEvent) {
  if (e.dataTransfer?.files?.[0]) uploadFile(e.dataTransfer.files[0])
}
</script>
