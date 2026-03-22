# Flujo de procesamiento — IDP System

Descripción detallada del pipeline completo desde la subida de un documento hasta la exportación de datos.

---

## 1. Subida del documento

**Endpoint:** `POST /api/v1/documents/`

```
Usuario sube archivo
       │
       ▼
┌─ Validaciones ─────────────┐
│ ✓ Extensión permitida?     │  (.pdf, .png, .jpg, .jpeg, .tiff)
│ ✓ Tamaño < 50 MB?         │
└────────────┬───────────────┘
             │ OK
             ▼
┌─ Almacenamiento ───────────┐
│ Ruta: /storage/YYYY/MM/    │
│ Nombre: uuid + extensión   │
│ original conservada        │
└────────────┬───────────────┘
             │
             ▼
┌─ Base de datos ────────────┐
│ Crear registro Document    │
│ estado = "pending"         │
│ original_filename guardado │
└────────────┬───────────────┘
             │
             ▼
┌─ Cola Celery ──────────────┐
│ process_document_task.delay│
│ (document_id)              │
└────────────────────────────┘
             │
             ▼
   Response 201 al usuario
```

---

## 2. Procesamiento OCR (Worker Celery)

La tarea `process_document_task` se ejecuta de forma asíncrona.

### 2.1 Detección de tipo de archivo

```
¿Es PDF?
  │
  ├─ SÍ → ¿Tiene texto extraíble? (PyMuPDF)
  │        │
  │        ├─ SÍ (>50 chars) → Usar texto directo
  │        │                     + PaddleOCR por página para confianza
  │        │
  │        └─ NO (escaneado) → OCRmyPDF preprocessing
  │                              → Convertir páginas a imágenes (300 DPI)
  │                              → PaddleOCR página por página
  │
  └─ NO (imagen) → PaddleOCR directo
```

### 2.2 Motor PaddleOCR

- **Instancia singleton**: Se crea una vez y se reutiliza (consume ~1.5 GB RAM).
- **Idioma**: Español (`lang="es"`)
- **GPU**: Desactivada por defecto (`use_gpu=False`)
- **Resultado**: Texto completo, confianza promedio, bloques con bounding boxes.

### 2.3 Manejo de PDFs

**PDF con texto (digital):**
1. PyMuPDF extrae texto de todas las páginas.
2. Si texto > 50 caracteres → se usa como texto primario.
3. PaddleOCR se ejecuta igualmente para obtener confianza y bloques.

**PDF escaneado:**
1. OCRmyPDF aplica preprocessing (deskew, clean).
2. PyMuPDF convierte cada página a imagen (300 DPI).
3. PaddleOCR procesa cada imagen.
4. Textos se concatenan con separador `\n--- Página X ---\n`.

### 2.4 Log del paso OCR

Se crea un `ProcessingLog` con:
- `step`: "ocr"
- `status`: "success" / "error"
- `message`: Resumen (nº caracteres, confianza)
- `duration_ms`: Tiempo en milisegundos

---

## 3. Clasificación

### 3.1 Sistema de reglas

Cada tipo de documento tiene definidas:
- **Keywords**: Palabras clave con peso. Si aparecen en el texto OCR, suman score.
- **Regex patterns**: Expresiones regulares específicas. Si hacen match, suman más score.
- **Min score**: Umbral mínimo para aceptar la clasificación.

### 3.2 Reglas por tipo

| Tipo | Keywords (ejemplos) | Regex (ejemplos) | Min score |
|------|---------------------|-------------------|-----------|
| `dni` | "documento nacional", "identidad", "DNI", "NIE" | `\d{8}[A-Z]`, `[XYZ]\d{7}[A-Z]` | 2 |
| `factura` | "factura", "IVA", "base imponible", "total factura", "NIF" | `[FB][-/]?\d{4}[-/]\d+`, `\bIVA\s*:?\s*\d+` | 3 |
| `pedido` | "pedido", "orden de compra", "purchase order" | `P[OC][-/]?\d{4,}`, `pedido\s*(n[ºo°]|num)` | 2 |
| `albaran` | "albarán", "nota de entrega", "delivery note" | `ALB[-/]?\d{4,}`, `albar[aá]n\s*(n[ºo°]|num)` | 2 |

### 3.3 Algoritmo

```python
para cada tipo in CLASSIFICATION_RULES:
    score = 0
    para cada keyword in tipo.keywords:
        si keyword in texto_ocr.lower():
            score += peso_del_keyword
    para cada pattern in tipo.regex_patterns:
        si re.search(pattern, texto_ocr):
            score += 3  # los regex valen más
    
    si score >= min_score y score > mejor_score:
        mejor_tipo = tipo
        mejor_score = score

confianza = min(mejor_score / 10, 1.0)
return (mejor_tipo, confianza)
```

Si ningún tipo supera su umbral → `documento_desconocido`.

### 3.4 Log del paso clasificación

- `step`: "classification"
- `message`: "Clasificado como {tipo} (confianza: {conf})" o "No clasificado"

---

## 4. Extracción de datos

### 4.1 Patrón Strategy

Cada tipo de documento tiene un extractor específico registrado en `registry.py`:

```
registry = {
    "dni": DniExtractor(),
    "factura": FacturaExtractor(),
    "pedido": PedidoExtractor(),
}
```

### 4.2 Métodos del BaseExtractor

Todos los extractores heredan de `BaseExtractor` con utilidades:

| Método | Descripción |
|--------|-------------|
| `find_by_pattern(text, regex)` | Buscar primera coincidencia de regex |
| `find_by_anchor(text, anchor, offset)` | Encontrar texto después de un ancla |
| `find_by_anchors(text, anchors, offset)` | Probar múltiples anclas |
| `normalize_number(text)` | "1.234,56" → "1234.56" |
| `normalize_date(text)` | Normalizar formato de fecha |

### 4.3 Ejemplo: Factura

El `FacturaExtractor` busca:

1. **Número de factura**: Regex `(?:factura|fra|fact)[\s.:nº#-]*([A-Z0-9][-/A-Z0-9]+)` + anclas como "Factura nº", "Nº Factura"
2. **Fecha**: Múltiples formatos (`dd/mm/yyyy`, `dd-mm-yyyy`, `dd de mes de yyyy`)
3. **NIF emisor/receptor**: `[A-Z]\d{7,8}[A-Z0-9]?`
4. **Base imponible**: Anclas "Base imponible", "Subtotal" + número
5. **IVA**: Anclas "IVA", "I.V.A." + porcentaje y/o importe
6. **Total**: Anclas "Total", "Total factura", "Importe total" + número
7. **Líneas de detalle**: Detecta patrones tabulares con descripción + cantidad + precio

### 4.4 Resultado

```json
{
  "numero_factura": "F-2024-001",
  "fecha": "15/01/2024",
  "nif_emisor": "B12345678",
  "nif_receptor": "A87654321",
  "base_imponible": "1000.00",
  "iva_porcentaje": "21",
  "iva_importe": "210.00",
  "total": "1210.00",
  "lineas": [
    {
      "descripcion": "Servicio de consultoría",
      "cantidad": "10",
      "precio_unitario": "100.00",
      "importe": "1000.00"
    }
  ]
}
```

### 4.5 Log del paso extracción

- `step`: "extraction"
- `message`: "Extraídos X campos" o "Sin extractor para tipo {tipo}"

---

## 5. Estado final

Después del pipeline completo:

| Escenario | Estado | Datos |
|-----------|--------|-------|
| Todo OK | `processed` | OCR + tipo + datos extraídos |
| OCR OK, no clasificado | `processed` | OCR + tipo "desconocido" |
| Error en cualquier paso | `error` | Mensaje de error en logs |

---

## 6. Corrección humana

```
Usuario revisa datos extraídos en la interfaz
         │
         ├─ Datos correctos → No hace nada
         │
         └─ Hay errores → Edita campos → POST /correct
                                              │
                                              ▼
                                    ┌─ Guardar corrección ─┐
                                    │ document.corrected_   │
                                    │   data = datos nuevos │
                                    │ status = "corrected"  │
                                    └──────────┬────────────┘
                                               │
                                               ▼
                                    ┌─ ExtractionFeedback ──┐
                                    │ original_ocr_text     │
                                    │ original_extracted     │
                                    │ corrected_data        │
                                    │ document_type_id      │
                                    └───────────────────────┘
```

Los registros de `ExtractionFeedback` sirven como **dataset de entrenamiento** para futuras mejoras:
- Mejorar reglas de extracción basándose en errores recurrentes.
- Entrenar modelos ML de clasificación o NER.
- Analizar precisión por tipo de documento.

---

## 7. Exportación

Los datos extraídos (o corregidos, si existen) se pueden exportar en tres formatos:

| Formato | Endpoint | Contenido |
|---------|----------|-----------|
| JSON | `/export/{id}/json` | Datos tal cual están en BD |
| CSV | `/export/{id}/csv` | Campos + líneas de detalle en filas separadas |
| Texto | `/export/{id}/text` | Formato legible clave: valor |

Prioridad: Si hay `corrected_data` se usa ese; si no, `extracted_data`.

---

## Diagrama de estados del documento

```
 ┌─────────┐    encolado     ┌────────────┐    OCR+clasif+   ┌───────────┐
 │ pending  │───────────────>│ processing │────extracción───>│ processed │
 └─────────┘                 └────────────┘    OK             └─────┬─────┘
      ▲                            │                                │
      │                            │ error                          │ corrección
      │ reprocess                  ▼                                ▼
      │                      ┌───────────┐                   ┌───────────┐
      └──────────────────────│   error   │                   │ corrected │
                             └───────────┘                   └───────────┘
```
