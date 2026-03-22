<template>
  <div>
    <div class="flex-between mb-2">
      <h1>Documentos</h1>
      <button class="btn btn-primary" @click="showUpload = !showUpload">+ Subir documento</button>
    </div>

    <!-- Upload -->
    <div v-if="showUpload" class="card mb-2">
      <div class="upload-area" @click="triggerFileInput" @drop.prevent="handleDrop" @dragover.prevent>
        <input type="file" ref="fileInput" @change="handleFileSelect" accept=".pdf,.jpg,.jpeg,.png,.tif,.tiff" />
        <p>Arrastra un archivo o haz clic para seleccionar</p>
      </div>
      <p v-if="uploading" class="text-muted mt-2">Subiendo...</p>
    </div>

    <!-- Filters -->
    <div class="filters">
      <div class="form-group">
        <label>Estado</label>
        <select v-model="filters.status" class="form-control" @change="loadDocuments">
          <option value="">Todos</option>
          <option value="pending">Pendiente</option>
          <option value="processing">Procesando</option>
          <option value="processed">Procesado</option>
          <option value="error">Error</option>
          <option value="corrected">Corregido</option>
        </select>
      </div>
      <div class="form-group">
        <label>Tipo</label>
        <select v-model="filters.detected_type" class="form-control" @change="loadDocuments">
          <option value="">Todos</option>
          <option value="dni">DNI</option>
          <option value="factura">Factura</option>
          <option value="pedido">Pedido</option>
          <option value="albaran">Albarán</option>
          <option value="documento_desconocido">Desconocido</option>
        </select>
      </div>
    </div>

    <!-- Table -->
    <div class="card">
      <div v-if="loading" class="text-muted">Cargando...</div>
      <div v-else class="table-wrapper">
        <table>
          <thead>
            <tr>
              <th>Archivo</th>
              <th>Estado</th>
              <th>Tipo</th>
              <th>Confianza</th>
              <th>Fecha</th>
              <th></th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="doc in documents" :key="doc.id">
              <td>{{ doc.original_filename }}</td>
              <td><StatusBadge :status="doc.status" /></td>
              <td>{{ doc.detected_type || '-' }}</td>
              <td>{{ doc.ocr_confidence ? (doc.ocr_confidence * 100).toFixed(1) + '%' : '-' }}</td>
              <td class="text-sm">{{ formatDate(doc.created_at) }}</td>
              <td>
                <router-link :to="`/documents/${doc.id}`" class="btn btn-sm btn-secondary">Ver</router-link>
              </td>
            </tr>
            <tr v-if="!documents.length">
              <td colspan="6" class="text-center text-muted">Sin documentos</td>
            </tr>
          </tbody>
        </table>
      </div>

      <!-- Pagination -->
      <div v-if="totalPages > 1" class="flex-between mt-2">
        <span class="text-sm text-muted">{{ total }} documentos</span>
        <div class="flex gap-1">
          <button class="btn btn-sm btn-secondary" :disabled="page <= 1" @click="page--; loadDocuments()">Anterior</button>
          <span class="text-sm" style="padding: 0.3rem 0.5rem;">{{ page }} / {{ totalPages }}</span>
          <button class="btn btn-sm btn-secondary" :disabled="page >= totalPages" @click="page++; loadDocuments()">Siguiente</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { documentsApi } from '@/services/api'
import { useNotificationStore } from '@/stores/notifications'
import StatusBadge from '@/components/StatusBadge.vue'

const router = useRouter()
const notifs = useNotificationStore()

const loading = ref(true)
const uploading = ref(false)
const showUpload = ref(false)
const fileInput = ref<HTMLInputElement>()
const documents = ref<any[]>([])
const total = ref(0)
const page = ref(1)
const pageSize = 20
const filters = ref({ status: '', detected_type: '' })

const totalPages = computed(() => Math.ceil(total.value / pageSize))

function formatDate(d: string) {
  return new Date(d).toLocaleString('es-ES', { dateStyle: 'short', timeStyle: 'short' })
}

async function loadDocuments() {
  loading.value = true
  try {
    const { data } = await documentsApi.list({
      status: filters.value.status || undefined,
      detected_type: filters.value.detected_type || undefined,
      page: page.value,
      page_size: pageSize,
    })
    documents.value = data.items
    total.value = data.total
  } catch { /* empty */ } finally {
    loading.value = false
  }
}

function triggerFileInput() { fileInput.value?.click() }

async function uploadFile(file: File) {
  uploading.value = true
  try {
    const { data } = await documentsApi.upload(file)
    notifs.show(`Documento subido: ${file.name}`, 'success')
    showUpload.value = false
    router.push(`/documents/${data.id}`)
  } catch (e: any) {
    notifs.show(e.response?.data?.detail || 'Error al subir', 'error')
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

onMounted(loadDocuments)
</script>
