<template>
  <div>
    <h1>Correcciones / Feedback</h1>
    <p class="text-sm text-muted mb-2">
      Historial de correcciones manuales realizadas. Estos datos se usan como dataset de entrenamiento futuro.
    </p>

    <div class="card">
      <div v-if="loading" class="text-muted">Cargando...</div>
      <div v-else>
        <table>
          <thead>
            <tr>
              <th>Documento</th>
              <th>Tipo</th>
              <th>Notas</th>
              <th>Fecha</th>
              <th></th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="fb in feedbacks" :key="fb.id">
              <td class="text-sm">{{ fb.document_id.substring(0, 8) }}...</td>
              <td>{{ fb.document_type_id || '-' }}</td>
              <td class="text-sm">{{ fb.notes || '-' }}</td>
              <td class="text-sm">{{ formatDate(fb.created_at) }}</td>
              <td>
                <router-link :to="`/documents/${fb.document_id}`" class="btn btn-sm btn-secondary">Ver doc</router-link>
              </td>
            </tr>
            <tr v-if="!feedbacks.length">
              <td colspan="5" class="text-center text-muted">Sin correcciones registradas</td>
            </tr>
          </tbody>
        </table>

        <div v-if="totalPages > 1" class="flex-between mt-2">
          <span class="text-sm text-muted">{{ total }} correcciones</span>
          <div class="flex gap-1">
            <button class="btn btn-sm btn-secondary" :disabled="page <= 1" @click="page--; loadFeedback()">Anterior</button>
            <span class="text-sm" style="padding: 0.3rem 0.5rem;">{{ page }} / {{ totalPages }}</span>
            <button class="btn btn-sm btn-secondary" :disabled="page >= totalPages" @click="page++; loadFeedback()">Siguiente</button>
          </div>
        </div>
      </div>
    </div>

    <!-- Detail viewer for selected feedback -->
    <div v-if="selectedFeedback" class="card mt-2">
      <div class="card-header">Detalle de corrección</div>
      <div class="grid-2">
        <div>
          <h4 class="text-sm mb-1">Datos originales extraídos</h4>
          <div class="json-viewer">{{ JSON.stringify(selectedFeedback.original_extracted_json, null, 2) }}</div>
        </div>
        <div>
          <h4 class="text-sm mb-1">Datos corregidos</h4>
          <div class="json-viewer">{{ JSON.stringify(selectedFeedback.corrected_json, null, 2) }}</div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { feedbackApi } from '@/services/api'

const loading = ref(true)
const feedbacks = ref<any[]>([])
const total = ref(0)
const page = ref(1)
const selectedFeedback = ref<any>(null)

const totalPages = computed(() => Math.ceil(total.value / 20))

function formatDate(d: string) {
  return new Date(d).toLocaleString('es-ES', { dateStyle: 'short', timeStyle: 'short' })
}

async function loadFeedback() {
  loading.value = true
  try {
    const { data } = await feedbackApi.list({ page: page.value, page_size: 20 })
    feedbacks.value = data.items
    total.value = data.total
  } catch { /* empty */ } finally {
    loading.value = false
  }
}

onMounted(loadFeedback)
</script>
