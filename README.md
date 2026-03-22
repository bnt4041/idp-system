# IDP System — Intelligent Document Processing

Sistema de procesamiento inteligente de documentos, auto-alojado, sin dependencias de servicios cloud de pago. Sube documentos, extrae texto por OCR, clasifica automáticamente, obtén datos estructurados y corrige con feedback humano.

## Tecnologías

| Capa | Stack |
|------|-------|
| Backend | Python 3.11, FastAPI, SQLAlchemy 2, Alembic, Celery |
| OCR | PaddleOCR, OCRmyPDF, Tesseract (fallback) |
| Frontend | Vue 3, TypeScript, Vite 5, Pinia, Vue Router |
| Infraestructura | Docker, Docker Compose, Nginx, PostgreSQL 16, Redis 7 |

## Inicio rápido

```bash
# 1. Clonar el repositorio
git clone <url-del-repo> idp-system
cd idp-system

# 2. Copiar y personalizar variables de entorno
cp .env.example .env
# Editar .env con tus valores (especialmente SECRET_KEY y credenciales)

# 3. Levantar todo
docker compose up --build

# 4. (Opcional) Ejecutar migraciones manualmente
docker compose --profile migrate run --rm migrate
```

La aplicación estará disponible en **http://localhost**.

### Credenciales por defecto

| Campo | Valor |
|-------|-------|
| Usuario | `admin` |
| Contraseña | `admin123` |

> ⚠️ Cambia las credenciales y `SECRET_KEY` antes de usarlo en producción.

## Arquitectura general

```
            ┌───────────┐
            │  Nginx    │ :80
            │  Reverse  │
            │  Proxy    │
            └─────┬─────┘
           ┌──────┴──────┐
           │             │
     ┌─────▼─────┐ ┌────▼─────┐
     │ Frontend  │ │ Backend  │
     │ Vue 3     │ │ FastAPI  │ :8000
     │ (SPA)     │ │          │
     └───────────┘ └────┬─────┘
                        │
               ┌────────┼────────┐
               │        │        │
         ┌─────▼──┐ ┌───▼───┐ ┌─▼────────┐
         │Postgres│ │ Redis │ │  Celery   │
         │  :5432 │ │ :6379 │ │  Worker   │
         └────────┘ └───────┘ └───────────┘
```

## Estructura del proyecto

```
idp-system/
├── backend/
│   ├── app/
│   │   ├── api/            # Endpoints REST
│   │   ├── classifiers/    # Clasificación reglas
│   │   ├── extractors/     # Extracción por tipo
│   │   ├── models/         # SQLAlchemy ORM
│   │   ├── ocr/            # Pipeline OCR
│   │   ├── repositories/   # Capa de acceso a datos
│   │   ├── schemas/        # Pydantic v2
│   │   ├── seeds/          # Datos iniciales
│   │   ├── services/       # Lógica de negocio
│   │   └── workers/        # Celery tasks
│   ├── alembic/            # Migraciones BD
│   ├── tests/              # Tests unitarios
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/     # Componentes reutilizables
│   │   ├── router/         # Vue Router
│   │   ├── services/       # API client (Axios)
│   │   ├── stores/         # Pinia stores
│   │   └── views/          # Vistas principales
│   ├── Dockerfile
│   └── package.json
├── nginx/
│   ├── nginx.conf
│   └── Dockerfile
├── docs/                   # Documentación técnica
├── docker-compose.yml
├── .env.example
└── README.md
```

## Flujo de procesamiento

1. **Subida** — El usuario sube un documento (PDF, PNG, JPG, TIFF) vía la web.
2. **Encolado** — Se crea el registro en BD con estado `pending` y se encola una tarea Celery.
3. **OCR** — El worker ejecuta PaddleOCR (imágenes) u OCRmyPDF + PaddleOCR (PDFs escaneados).
4. **Clasificación** — Sistema de reglas (keywords + regex) determina el tipo de documento (DNI, factura, pedido, albarán).
5. **Extracción** — Extractor específico del tipo aplica patrones y anclas para obtener datos estructurados.
6. **Revisión** — El usuario revisa los datos extraídos en la interfaz web.
7. **Corrección** — Si hay errores, el usuario corrige manualmente. Se guarda feedback para mejora continua.

## Tipos de documento soportados

| Código | Descripción | Campos principales |
|--------|-------------|--------------------|
| `dni` | DNI / NIE español | Número, nombre, apellidos, fecha nacimiento, fecha expiración |
| `factura` | Factura | Nº factura, fecha, NIF emisor/receptor, base imponible, IVA, total, líneas |
| `pedido` | Pedido de compra | Nº pedido, fecha, cliente, proveedor, total, líneas |
| `albaran` | Albarán de entrega | Nº albarán, fecha, cliente, transportista, descripción |
| `documento_desconocido` | No clasificado | Solo texto OCR |

## API

Base URL: `http://localhost/api/v1`

| Método | Ruta | Descripción |
|--------|------|-------------|
| `POST` | `/auth/login` | Login, devuelve JWT |
| `GET` | `/health` | Health check |
| `GET` | `/dashboard` | Estadísticas generales |
| `POST` | `/documents/` | Subir documento |
| `GET` | `/documents/` | Listar documentos (filtros + paginación) |
| `GET` | `/documents/{id}` | Detalle de documento |
| `POST` | `/documents/{id}/correct` | Enviar corrección |
| `POST` | `/documents/{id}/reprocess` | Reprocesar documento |
| `GET` | `/documents/{id}/logs` | Logs de procesamiento |
| `GET` | `/export/{id}/json` | Exportar JSON |
| `GET` | `/export/{id}/csv` | Exportar CSV |
| `GET` | `/export/{id}/text` | Exportar texto |
| `GET/POST/PUT/DELETE` | `/document-types/` | CRUD tipos de documento |
| `GET/POST/PUT/DELETE` | `/field-definitions/` | CRUD definiciones de campo |
| `GET` | `/feedback/` | Historial de feedback |

Ver [docs/api-endpoints.md](docs/api-endpoints.md) para detalles completos.

## Comandos útiles

```bash
# Levantar en segundo plano
docker compose up -d --build

# Ver logs del backend
docker compose logs -f backend

# Ver logs del worker
docker compose logs -f worker

# Ejecutar migraciones
docker compose --profile migrate run --rm migrate

# Ejecutar tests
docker compose exec backend python -m pytest tests/ -v

# Parar todo
docker compose down

# Parar y eliminar volúmenes (⚠️ borra datos)
docker compose down -v
```

## Extensibilidad

- **Nuevo tipo de documento**: Crear extractor en `backend/app/extractors/`, registrarlo en `registry.py`, añadir reglas en `classifiers/rule_classifier.py`, y crear seed de tipo + campos.
- **Nuevo motor OCR**: Implementar en `backend/app/ocr/` y alternar en `pipeline.py`.
- **ML para clasificación**: Reemplazar `rule_classifier.py` con modelo entrenado usando los datos de `extraction_feedback`.

## Requisitos del servidor

- Docker Engine 24+ y Docker Compose v2
- Mínimo 4 GB RAM (PaddleOCR consume ~1.5 GB)
- 20 GB disco (imágenes Docker + almacenamiento de documentos)
- CPU x86_64 (PaddleOCR no soporta ARM de forma estable)

## Licencia

Uso interno. Adaptar según necesidades.
