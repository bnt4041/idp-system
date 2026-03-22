<template>
  <div>
    <div class="flex-between mb-2">
      <h1>Tipos documentales</h1>
      <button class="btn btn-primary" @click="showCreate = !showCreate">+ Nuevo tipo</button>
    </div>

    <!-- Create form -->
    <div v-if="showCreate" class="card mb-2">
      <div class="card-header">Crear tipo documental</div>
      <form @submit.prevent="createType">
        <div class="grid-2">
          <div class="form-group">
            <label>Código</label>
            <input v-model="newType.code" class="form-control" required placeholder="ej: factura_proveedor" />
          </div>
          <div class="form-group">
            <label>Nombre</label>
            <input v-model="newType.name" class="form-control" required placeholder="ej: Factura de proveedor" />
          </div>
        </div>
        <div class="form-group">
          <label>Descripción</label>
          <textarea v-model="newType.description" class="form-control" rows="2"></textarea>
        </div>
        <div class="form-group">
          <label>Estrategia de extracción</label>
          <select v-model="newType.extraction_strategy" class="form-control">
            <option value="rules">Reglas</option>
            <option value="none">Ninguna</option>
          </select>
        </div>
        <button type="submit" class="btn btn-success">Crear</button>
        <button type="button" class="btn btn-secondary" @click="showCreate = false" style="margin-left: 0.5rem;">Cancelar</button>
      </form>
    </div>

    <!-- Table -->
    <div class="card">
      <div v-if="loading" class="text-muted">Cargando...</div>
      <table v-else>
        <thead>
          <tr>
            <th>Código</th>
            <th>Nombre</th>
            <th>Estrategia</th>
            <th>Activo</th>
            <th></th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="dt in types" :key="dt.id">
            <td><code>{{ dt.code }}</code></td>
            <td>{{ dt.name }}</td>
            <td>{{ dt.extraction_strategy }}</td>
            <td>{{ dt.is_active ? 'Sí' : 'No' }}</td>
            <td>
              <div class="flex gap-1">
                <router-link :to="`/document-types/${dt.id}/edit`" class="btn btn-sm btn-secondary">Editar</router-link>
                <router-link :to="`/document-types/${dt.id}/fields`" class="btn btn-sm btn-primary">Campos</router-link>
                <button class="btn btn-sm btn-danger" @click="deleteType(dt.id)">Eliminar</button>
              </div>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { documentTypesApi } from '@/services/api'
import { useNotificationStore } from '@/stores/notifications'

const notifs = useNotificationStore()
const loading = ref(true)
const showCreate = ref(false)
const types = ref<any[]>([])
const newType = ref({ code: '', name: '', description: '', extraction_strategy: 'rules' })

async function loadTypes() {
  loading.value = true
  try {
    const { data } = await documentTypesApi.list()
    types.value = data.items
  } catch { /* empty */ } finally {
    loading.value = false
  }
}

async function createType() {
  try {
    await documentTypesApi.create(newType.value)
    notifs.show('Tipo creado correctamente', 'success')
    newType.value = { code: '', name: '', description: '', extraction_strategy: 'rules' }
    showCreate.value = false
    await loadTypes()
  } catch (e: any) {
    notifs.show(e.response?.data?.detail || 'Error al crear tipo', 'error')
  }
}

async function deleteType(id: string) {
  if (!confirm('¿Eliminar este tipo documental?')) return
  try {
    await documentTypesApi.delete(id)
    notifs.show('Tipo eliminado', 'success')
    await loadTypes()
  } catch (e: any) {
    notifs.show(e.response?.data?.detail || 'Error al eliminar', 'error')
  }
}

onMounted(loadTypes)
</script>
