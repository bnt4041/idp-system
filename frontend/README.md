# Frontend — IDP System

Interfaz web SPA para el sistema de procesamiento inteligente de documentos.

## Stack

- **Vue 3** (Composition API + `<script setup>`)
- **TypeScript**
- **Vite 5** (build + dev server)
- **Pinia** (state management)
- **Vue Router 4** (navegación con guards de auth)
- **Axios** (HTTP client con interceptors)

## Estructura

```
frontend/src/
├── assets/
│   └── main.css            # Sistema de diseño completo (CSS custom properties)
├── components/
│   ├── AppLayout.vue       # Layout principal (sidebar + notificaciones)
│   └── StatusBadge.vue     # Badge de estado del documento
├── router/
│   └── index.ts            # Rutas + guard de autenticación
├── services/
│   └── api.ts              # Cliente API (Axios) con todos los métodos
├── stores/
│   ├── auth.ts             # Store de autenticación (login/logout, JWT en localStorage)
│   └── notifications.ts    # Store de notificaciones temporales
├── views/
│   ├── LoginView.vue       # Login
│   ├── DashboardView.vue   # Estadísticas + subida rápida
│   ├── DocumentsView.vue   # Lista con filtros + subida
│   ├── DocumentDetailView.vue  # Detalle: OCR, datos, corrección, logs, export
│   ├── DocumentTypesView.vue   # Lista tipos de documento
│   ├── DocumentTypeEditView.vue # Edición tipo de documento
│   ├── FieldDefinitionsView.vue # Gestión campos por tipo
│   └── FeedbackView.vue    # Historial de correcciones
├── App.vue
└── main.ts
```

## Desarrollo local

```bash
# Instalar dependencias
npm install

# Arrancar en modo desarrollo (proxy a localhost:8000)
npm run dev

# Build para producción
npm run build
```

En modo desarrollo, Vite hace proxy de `/api` a `http://localhost:8000` (configurado en `vite.config.ts`).

## Vistas principales

| Vista | Ruta | Descripción |
|-------|------|-------------|
| Login | `/login` | Autenticación con JWT |
| Dashboard | `/` | KPIs, distribución por tipo, subida rápida |
| Documentos | `/documents` | Lista filtrable, subida drag & drop |
| Detalle | `/documents/:id` | 5 tabs: OCR, Datos, Corrección, Logs, Exportar |
| Tipos | `/document-types` | CRUD tipos de documento |
| Editar tipo | `/document-types/:id/edit` | Formulario de edición |
| Campos | `/field-definitions` | Gestión de campos por tipo |
| Feedback | `/feedback` | Historial de correcciones humanas |

## Funcionalidades

- **Auto-polling**: La vista de detalle refresca automáticamente mientras el documento está en procesamiento.
- **Corrección inline**: Editar campos extraídos directamente en la interfaz.
- **Exportación**: Descargar datos en JSON, CSV o texto plano.
- **Notificaciones**: Toast notifications temporales para confirmaciones y errores.
- **Responsive**: Diseño adaptable a desktop y tablets.
- **Guard de auth**: Redirige a login si no hay token válido.

## Personalización de estilos

Los estilos usan CSS custom properties definidas en `src/assets/main.css`. Variables principales:

```css
--color-primary: #2563eb;
--color-success: #16a34a;
--color-warning: #d97706;
--color-danger: #dc2626;
--sidebar-width: 250px;
--radius: 8px;
```
