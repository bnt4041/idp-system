<template>
  <div>
    <router-link to="/document-types" class="text-sm">&larr; Volver a tipos</router-link>
    <h1 class="mt-2">Editar tipo documental</h1>

    <div v-if="loading" class="text-muted">Cargando...</div>
    <div v-else-if="!docType" class="text-muted">Tipo no encontrado.</div>
    <div v-else class="card">
      <form @submit.prevent="saveType">
        <div class="grid-2">
          <div class="form-group">
            <label>Código</label>
            <input :value="docType.code" class="form-control" disabled />
          </div>
          <div class="form-group">
            <label>Nombre</label>
            <input v-model="form.name" class="form-control" required />
          </div>
        </div>
        <div class="form-group">
          <label>Descripción</label>
          <textarea v-model="form.description" class="form-control" rows="2"></textarea>
        </div>
        <div class="grid-2">
          <div class="form-group">
            <label>Estrategia de extracción</label>
            <select v-model="form.extraction_strategy" class="form-control">
              <option value="rules">Reglas</option>
              <option value="none">Ninguna</option>
            </select>
          </div>
          <div class="form-group">
            <label>Activo</label>
            <select v-model="form.is_active" class="form-control">
              <option :value="true">Sí</option>
              <option :value="false">No</option>
            </select>
          </div>
        </div>
        <button type="submit" class="btn btn-success" :disabled="saving">
          {{ saving ? 'Guardando...' : 'Guardar cambios' }}
        </button>
      </form>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { documentTypesApi } from '@/services/api'
import { useNotificationStore } from '@/stores/notifications'

const props = defineProps<{ id: string }>()
const router = useRouter()
const notifs = useNotificationStore()

const loading = ref(true)
const saving = ref(false)
const docType = ref<any>(null)
const form = ref({ name: '', description: '', extraction_strategy: 'rules', is_active: true })

onMounted(async () => {
  try {
    const { data } = await documentTypesApi.get(props.id)
    docType.value = data
    form.value = {
      name: data.name,
      description: data.description || '',
      extraction_strategy: data.extraction_strategy,
      is_active: data.is_active,
    }
  } catch { /* empty */ } finally {
    loading.value = false
  }
})

async function saveType() {
  saving.value = true
  try {
    await documentTypesApi.update(props.id, form.value)
    notifs.show('Tipo actualizado', 'success')
    router.push('/document-types')
  } catch (e: any) {
    notifs.show(e.response?.data?.detail || 'Error al guardar', 'error')
  } finally { saving.value = false }
}
</script>
