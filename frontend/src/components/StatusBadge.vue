<template>
  <span :class="['badge', `badge-${status}`]">{{ label }}</span>
</template>

<script setup lang="ts">
import { computed } from 'vue'

const props = defineProps<{ status: string }>()

const labels: Record<string, string> = {
  pending: 'Pendiente',
  processing: 'Procesando',
  processed: 'Procesado',
  error: 'Error',
  corrected: 'Corregido',
}

const label = computed(() => labels[props.status] || props.status)
</script>
