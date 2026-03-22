# API Endpoints — IDP System

Base URL: `http://localhost/api/v1`

Todos los endpoints (excepto `/health` y `/auth/login`) requieren header:
```
Authorization: Bearer <jwt_token>
```

---

## Autenticación

### `POST /auth/login`

Login con credenciales de administrador. Devuelve JWT.

**Request body** (`application/x-www-form-urlencoded`):
| Campo | Tipo | Requerido |
|-------|------|-----------|
| `username` | string | sí |
| `password` | string | sí |

**Response 200:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer"
}
```

**Response 401:** Credenciales inválidas.

---

## Health

### `GET /health`

Health check del sistema.

**Response 200:**
```json
{
  "status": "ok",
  "service": "idp-backend"
}
```

---

## Dashboard

### `GET /dashboard`

Estadísticas generales del sistema.

**Response 200:**
```json
{
  "total_documents": 150,
  "by_status": {
    "pending": 3,
    "processing": 1,
    "processed": 120,
    "corrected": 25,
    "error": 1
  },
  "by_type": {
    "factura": 80,
    "dni": 30,
    "pedido": 15,
    "albaran": 10,
    "documento_desconocido": 15
  },
  "recent_documents": [ ... ]
}
```

---

## Documentos

### `POST /documents/`

Subir un documento para procesamiento. El documento se encola automáticamente.

**Request:** `multipart/form-data`
| Campo | Tipo | Requerido | Descripción |
|-------|------|-----------|-------------|
| `file` | file | sí | PDF, PNG, JPG, JPEG o TIFF. Max 50 MB |

**Response 201:**
```json
{
  "id": 1,
  "original_filename": "factura_001.pdf",
  "mime_type": "application/pdf",
  "file_size": 245760,
  "status": "pending",
  "created_at": "2024-01-15T10:30:00",
  "document_type": null,
  "ocr_confidence": null,
  "extracted_data": null
}
```

**Response 400:** Extensión no permitida o archivo demasiado grande.

---

### `GET /documents/`

Listar documentos con filtros y paginación.

**Query params:**
| Param | Tipo | Default | Descripción |
|-------|------|---------|-------------|
| `skip` | int | 0 | Offset |
| `limit` | int | 20 | Límite (max 100) |
| `status` | string | — | Filtrar por estado |
| `document_type_id` | int | — | Filtrar por tipo |
| `search` | string | — | Buscar en nombre de archivo |

**Response 200:** Array de documentos.

---

### `GET /documents/{id}`

Detalle completo de un documento.

**Response 200:**
```json
{
  "id": 1,
  "original_filename": "factura_001.pdf",
  "stored_path": "2024/01/abc123.pdf",
  "mime_type": "application/pdf",
  "file_size": 245760,
  "status": "processed",
  "ocr_text": "FACTURA Nº F-2024-001 ...",
  "ocr_confidence": 0.92,
  "ocr_blocks": [ ... ],
  "classification_confidence": 0.85,
  "extracted_data": {
    "numero_factura": "F-2024-001",
    "fecha": "15/01/2024",
    "nif_emisor": "B12345678",
    "base_imponible": "1000.00",
    "iva": "210.00",
    "total": "1210.00"
  },
  "corrected_data": null,
  "document_type": {
    "id": 2,
    "code": "factura",
    "name": "Factura"
  },
  "created_at": "2024-01-15T10:30:00",
  "processed_at": "2024-01-15T10:30:45"
}
```

---

### `GET /documents/{id}/file`

Descargar el archivo original.

**Response 200:** Archivo con `Content-Disposition: attachment`.

---

### `POST /documents/{id}/correct`

Enviar corrección de datos extraídos.

**Request body:**
```json
{
  "corrected_data": {
    "numero_factura": "F-2024-001",
    "total": "1250.00"
  }
}
```

**Response 200:** Documento actualizado con estado `corrected`.

---

### `POST /documents/{id}/reprocess`

Reencolar documento para reprocesamiento OCR completo.

**Response 200:** Documento con estado `pending`.

---

### `GET /documents/{id}/logs`

Logs de procesamiento del documento.

**Response 200:**
```json
[
  {
    "id": 1,
    "step": "ocr",
    "status": "success",
    "message": "OCR completado: 1523 caracteres, confianza 0.92",
    "duration_ms": 12340,
    "created_at": "2024-01-15T10:30:15"
  },
  {
    "id": 2,
    "step": "classification",
    "status": "success",
    "message": "Clasificado como factura (confianza: 0.85)",
    "duration_ms": 45,
    "created_at": "2024-01-15T10:30:15"
  },
  {
    "id": 3,
    "step": "extraction",
    "status": "success",
    "message": "Extraídos 6 campos",
    "duration_ms": 120,
    "created_at": "2024-01-15T10:30:15"
  }
]
```

---

## Exportación

### `GET /export/{id}/json`

Exportar datos extraídos en JSON.

**Response 200:** `application/json`

### `GET /export/{id}/csv`

Exportar datos extraídos en CSV. Incluye líneas de detalle si existen.

**Response 200:** `text/csv`

### `GET /export/{id}/text`

Exportar texto plano formateado.

**Response 200:** `text/plain`

---

## Tipos de documento

### `GET /document-types/`

Listar todos los tipos de documento.

### `POST /document-types/`

Crear un nuevo tipo.

**Request body:**
```json
{
  "code": "contrato",
  "name": "Contrato",
  "description": "Contratos laborales y mercantiles",
  "is_active": true,
  "extraction_strategy": "contrato"
}
```

### `GET /document-types/{id}`

Detalle de un tipo.

### `PUT /document-types/{id}`

Actualizar un tipo.

### `DELETE /document-types/{id}`

Eliminar un tipo (solo si no tiene documentos asociados).

---

## Definiciones de campo

### `GET /field-definitions/?document_type_id={id}`

Listar campos de un tipo de documento.

### `POST /field-definitions/`

Crear una definición de campo.

**Request body:**
```json
{
  "document_type_id": 2,
  "code": "numero_contrato",
  "label": "Número de contrato",
  "data_type": "string",
  "required": true,
  "regex_pattern": "^C-\\d{4}-\\d+$",
  "sort_order": 1
}
```

### `PUT /field-definitions/{id}`

Actualizar una definición de campo.

### `DELETE /field-definitions/{id}`

Eliminar una definición de campo.

---

## Feedback

### `GET /feedback/`

Listar todos los feedbacks (paginado).

**Query params:**
| Param | Tipo | Default |
|-------|------|---------|
| `skip` | int | 0 |
| `limit` | int | 20 |

### `GET /feedback/document/{document_id}`

Feedbacks de un documento específico.

### `GET /feedback/type/{document_type_id}`

Feedbacks de un tipo de documento (útil para análisis de precisión).

---

## Códigos de estado HTTP

| Código | Significado |
|--------|-------------|
| 200 | OK |
| 201 | Creado |
| 400 | Error de validación / petición inválida |
| 401 | No autenticado |
| 404 | Recurso no encontrado |
| 500 | Error interno del servidor |
