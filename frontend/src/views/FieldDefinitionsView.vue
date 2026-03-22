<template>
  <div>
    <router-link to="/document-types" class="text-sm">&larr; Volver a tipos</router-link>
    <h1 class="mt-2">Campos: {{ typeName }}</h1>

    <div class="flex-between mb-2">
      <span class="text-sm text-muted">Define los campos que se extraen para este tipo documental</span>
      <button class="btn btn-primary" @click="showCreate = !showCreate">+ Nuevo campo</button>
    </div>

    <!-- Create form -->
    <div v-if="showCreate" class="card mb-2">
      <div class="card-header">Nuevo campo</div>
      <form @submit.prevent="createField">
        <div class="grid-3">
          <div class="form-group">
            <label>Código</label>
            <input v-model="newField.code" class="form-control" required placeholder="ej: numero_factura" />
          </div>
          <div class="form-group">
            <label>Etiqueta</label>
            <input v-model="newField.label" class="form-control" required placeholder="ej: Nº Factura" />
          </div>
          <div class="form-group">
            <label>Tipo de dato</label>
            <select v-model="newField.data_type" class="form-control">
              <option value="string">Texto</option>
              <option value="number">Número</option>
              <option value="date">Fecha</option>
              <option value="boolean">Booleano</option>
            </select>
          </div>
        </div>
        <div class="grid-3">
          <div class="form-group">
            <label>Regex (opcional)</label>
            <input v-model="newField.regex_pattern" class="form-control" placeholder="ej: ^\d{8}[A-Z]$" />
          </div>
          <div class="form-group">
            <label>Orden</label>
            <input v-model.number="newField.sort_order" type="number" class="form-control" />
          </div>
          <div class="form-group">
            <label>&nbsp;</label>
            <label style="display: flex; align-items: center; gap: 0.5rem;">
              <input type="checkbox" v-model="newField.required" /> Obligatorio
            </label>
          </div>
        </div>
        <button type="submit" class="btn btn-success">Crear campo</button>
        <button type="button" class="btn btn-secondary" @click="showCreate = false" style="margin-left: 0.5rem;">Cancelar</button>
      </form>
    </div>

    <!-- Fields table -->
    <div class="card">
      <div v-if="loading" class="text-muted">Cargando...</div>
      <table v-else>
        <thead>
          <tr>
            <th>Orden</th>
            <th>Código</th>
            <th>Etiqueta</th>
            <th>Tipo</th>
            <th>Obligatorio</th>
            <th>Regex</th>
            <th></th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="f in fields" :key="f.id">
            <td>{{ f.sort_order }}</td>
            <td><code>{{ f.code }}</code></td>
            <td>{{ f.label }}</td>
            <td>{{ f.data_type }}</td>
            <td>{{ f.required ? 'Sí' : 'No' }}</td>
            <td class="text-sm">{{ f.regex_pattern || '-' }}</td>
            <td>
              <button class="btn btn-sm btn-danger" @click="deleteField(f.id)">Eliminar</button>
            </td>
          </tr>
          <tr v-if="!fields.length">
            <td colspan="7" class="text-center text-muted">Sin campos definidos</td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { fieldDefinitionsApi, documentTypesApi } from '@/services/api'
import { useNotificationStore } from '@/stores/notifications'

const props = defineProps<{ id: string }>()
const notifs = useNotificationStore()

const loading = ref(true)
const showCreate = ref(false)
const typeName = ref('')
const fields = ref<any[]>([])
const newField = ref({
  code: '', label: '', data_type: 'string',
  required: false, regex_pattern: '', sort_order: 0,
})

async function loadFields() {
  loading.value = true
  try {
    const [typeResp, fieldsResp] = await Promise.all([
      documentTypesApi.get(props.id),
      fieldDefinitionsApi.listByType(props.id),
    ])
    typeName.value = typeResp.data.name
    fields.value = fieldsResp.data
  } catch { /* empty */ } finally {
    loading.value = false
  }
}

async function createField() {
  try {
    await fieldDefinitionsApi.create({
      ...newField.value,
      document_type_id: props.id,
    })
    notifs.show('Campo creado', 'success')
    newField.value = { code: '', label: '', data_type: 'string', required: false, regex_pattern: '', sort_order: 0 }
    showCreate.value = false
    await loadFields()
  } catch (e: any) {
    notifs.show(e.response?.data?.detail || 'Error al crear campo', 'error')
  }
}

async function deleteField(fieldId: string) {
  if (!confirm('¿Eliminar este campo?')) return
  try {
    await fieldDefinitionsApi.delete(fieldId)
    notifs.show('Campo eliminado', 'success')
    await loadFields()
  } catch  { notifs.show('Error al eliminar', 'error') }
}

onMounted(loadFields)
</script>
