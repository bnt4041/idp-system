# Arquitectura del Sistema IDP

## Visión general

El sistema IDP está diseñado como una arquitectura de microservicios ligera, donde cada componente tiene una responsabilidad clara y se comunica a través de interfaces bien definidas.

## Componentes

### 1. Nginx (Reverse Proxy)

- Puerto expuesto: **80**
- Enruta `/api/` → Backend (FastAPI :8000)
- Enruta `/` → Frontend (Vue SPA :80)
- Límite de subida: 50 MB
- Timeout de lectura: 300s (para OCR de documentos grandes)

### 2. Backend (FastAPI)

Aplicación Python que expone la API REST y coordina todo el procesamiento.

**Capas internas:**
```
API (endpoints)
  ↓
Services (lógica de negocio)
  ↓
Repositories (acceso a datos)
  ↓
Models (SQLAlchemy ORM)
  ↓
PostgreSQL
```

**Módulos especializados:**
- `ocr/` — Pipeline de OCR (PaddleOCR + OCRmyPDF + PyMuPDF)
- `classifiers/` — Clasificación por reglas (keywords + regex)
- `extractors/` — Extracción de datos por tipo de documento (strategy pattern)
- `workers/` — Tareas asíncronas Celery

### 3. Celery Worker

Mismo código que el backend, diferente punto de entrada. Ejecuta las tareas pesadas de OCR fuera del ciclo request/response.

- **Broker**: Redis
- **Backend de resultados**: Redis (base de datos 1)
- **Concurrencia**: 2 workers (configurable)
- **Timeout**: 300s soft limit
- **Reintentos**: 2 máximo con backoff exponencial

### 4. PostgreSQL

Base de datos relacional con 5 tablas principales:

```
┌──────────────────┐     ┌───────────────────┐
│  document_types  │────<│ field_definitions  │
│                  │     └───────────────────┘
│                  │
│                  │────<┌──────────────┐
└──────────────────┘     │  documents   │
                         │              │────<┌──────────────────┐
                         │              │     │ processing_logs  │
                         │              │     └──────────────────┘
                         │              │
                         │              │────<┌──────────────────────┐
                         └──────────────┘     │ extraction_feedbacks │
                                              └──────────────────────┘
```

**Tablas:**
- `documents` — Documento subido + texto OCR + datos extraídos/corregidos + estado
- `document_types` — Tipos de documento (dni, factura, pedido, albarán)
- `field_definitions` — Campos esperados por tipo (nombre, regex, tipo dato)
- `extraction_feedbacks` — Correcciones humanas (dataset de entrenamiento)
- `processing_logs` — Log de cada paso (OCR, clasificación, extracción)

### 5. Redis

- **Base 0**: Broker de Celery (cola de tareas)
- **Base 1**: Backend de resultados de Celery
- Sin persistencia requerida (datos efímeros)

### 6. Frontend (Vue 3 SPA)

Aplicación de página única servida por Nginx interno del contenedor frontend.

- Toda la lógica de routing es client-side
- Comunicación con backend vía Axios (`/api/v1/...`)
- Estado global con Pinia (auth, notifications)
- Auto-polling en detalle de documento durante procesamiento

## Flujo de datos

### Subida y procesamiento
```
[Usuario]
    │
    ▼ POST /api/v1/documents/ (multipart)
[Nginx] → [Backend API]
                │
                ├─ Valida archivo (extensión, tamaño)
                ├─ Guarda en disco (/app/storage/YYYY/MM/uuid.ext)
                ├─ Crea registro en BD (estado: pending)
                ├─ Encola tarea Celery
                │
                └─ Responde 201 con documento.id
                        
[Celery Worker] (asíncrono)
    │
    ├─ 1. OCR
    │   ├─ PDF → detecta si escaneado → OCRmyPDF o texto directo
    │   ├─ Imagen → PaddleOCR directo
    │   └─ Guarda texto + confianza + bloques en BD
    │
    ├─ 2. Clasificación
    │   ├─ Evalúa reglas (keywords + regex) contra texto OCR
    │   ├─ Selecciona tipo con mayor score (si > umbral)
    │   └─ Actualiza document.document_type_id
    │
    ├─ 3. Extracción
    │   ├─ Selecciona extractor del registry según tipo
    │   ├─ Aplica patrones, anclas, regex
    │   └─ Guarda datos estructurados en document.extracted_data (JSON)
    │
    └─ Estado final: processed (o error si falla)
```

### Corrección y feedback
```
[Usuario] revisa datos extraídos
    │
    ▼ POST /api/v1/documents/{id}/correct
[Backend]
    ├─ Guarda datos corregidos en document.corrected_data
    ├─ Crea ExtractionFeedback (original OCR + datos + corrección)
    └─ Cambia estado a "corrected"
```

## Decisiones de diseño

| Decisión | Justificación |
|----------|---------------|
| SQLAlchemy sync | Más simple para MVP; async añade complejidad sin beneficio claro con Celery |
| PaddleOCR singleton | El modelo consume ~1.5 GB RAM; instanciar por request sería inviable |
| Clasificación por reglas | No requiere dataset de entrenamiento; extensible; suficiente para MVP |
| Strategy pattern (extractores) | Cada tipo de documento tiene lógica muy diferente; fácil añadir nuevos |
| Celery para OCR | El OCR puede tardar 10-60 segundos; no bloquear requests HTTP |
| JSON columns | `extracted_data` y `corrected_data` como JSON evitan schema rígido por tipo |
| Seed automático | Al arrancar, se crean tipos + campos si la BD está vacía |

## Seguridad

- JWT con expiración configurable (por defecto 480 minutos)
- CORS configurado para orígenes específicos
- Bearer token requerido en todos los endpoints excepto health y login
- Validación de extensiones de archivo en subida
- Límite de tamaño de archivo (50 MB por defecto)
- Almacenamiento de archivos fuera del directorio web

## Escalabilidad futura

1. **Más workers Celery**: Aumentar `--concurrency` o desplegar más contenedores worker.
2. **ML para clasificación**: Entrenar modelo con datos de `extraction_feedbacks`.
3. **GPU para OCR**: Cambiar `use_gpu=False` a `True` y usar imagen Docker con CUDA.
4. **S3 para almacenamiento**: Reemplazar almacenamiento local por MinIO/S3.
5. **Multi-tenant**: Añadir campo `tenant_id` a modelos y filtrar por tenant.
