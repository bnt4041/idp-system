# Backend — IDP System

API REST construida con FastAPI para el sistema de procesamiento inteligente de documentos.

## Stack

- **Python 3.11** + **FastAPI 0.109**
- **SQLAlchemy 2** (sync) + **Alembic** (migraciones)
- **Celery 5** + **Redis** (procesamiento asíncrono)
- **PaddleOCR 2.7** (motor OCR principal)
- **OCRmyPDF** + **PyMuPDF** (manejo de PDFs)
- **Tesseract** (fallback, instalado en el contenedor)

## Estructura

```
backend/
├── app/
│   ├── api/                # Endpoints agrupados por recurso
│   │   ├── router.py       # Router principal
│   │   ├── auth.py         # Login JWT
│   │   ├── dashboard.py    # Estadísticas
│   │   ├── documents.py    # CRUD + upload + correct + reprocess
│   │   ├── document_types.py
│   │   ├── field_definitions.py
│   │   ├── feedback.py
│   │   ├── export.py       # JSON, CSV, texto
│   │   └── health.py
│   ├── classifiers/
│   │   └── rule_classifier.py    # Clasificación por reglas
│   ├── extractors/
│   │   ├── base.py               # Extractor base (patrones, anclas)
│   │   ├── dni_extractor.py
│   │   ├── factura_extractor.py
│   │   ├── pedido_extractor.py
│   │   └── registry.py           # Registro estrategia → extractor
│   ├── models/             # SQLAlchemy ORM
│   ├── ocr/
│   │   ├── paddle_engine.py      # Singleton PaddleOCR
│   │   ├── pdf_handler.py        # PDF → imágenes, OCRmyPDF
│   │   └── pipeline.py           # Orquestador OCR
│   ├── repositories/       # Acceso a datos (CRUD + queries)
│   ├── schemas/            # Pydantic v2 request/response
│   ├── seeds/
│   │   └── initial_data.py       # Tipos + campos por defecto
│   ├── services/           # Lógica de negocio
│   ├── workers/
│   │   ├── celery_app.py         # Configuración Celery
│   │   └── tasks.py              # Tareas: process, reprocess
│   ├── config.py           # Settings desde env vars
│   ├── database.py         # Engine + SessionLocal
│   ├── dependencies.py     # JWT auth helpers
│   └── main.py             # App FastAPI + lifespan
├── alembic/
│   ├── env.py
│   └── versions/
│       └── 001_initial.py
├── tests/
│   ├── conftest.py         # Fixtures SQLite in-memory
│   ├── test_health.py
│   ├── test_documents.py
│   ├── test_document_types.py
│   ├── test_classification.py
│   └── test_extraction.py
├── alembic.ini
├── Dockerfile
└── requirements.txt
```

## Desarrollo local (sin Docker)

```bash
# Crear virtualenv
python -m venv .venv
.venv\Scripts\activate  # Windows
# source .venv/bin/activate  # Linux/Mac

# Instalar dependencias
pip install -r requirements.txt

# Variables de entorno
set DATABASE_URL=postgresql://idp_user:idp_secret_2024@localhost:5432/idp_db
set REDIS_URL=redis://localhost:6379/0
set SECRET_KEY=dev-secret-key
set ADMIN_USERNAME=admin
set ADMIN_PASSWORD=admin123

# Ejecutar migraciones
alembic upgrade head

# Arrancar API
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Arrancar worker (otro terminal)
celery -A app.workers.celery_app worker --loglevel=info --concurrency=2
```

## Tests

```bash
python -m pytest tests/ -v
```

Los tests usan SQLite in-memory y no requieren PostgreSQL, Redis ni Celery.

## Patrones de diseño

- **Repository pattern**: Cada modelo tiene su repositorio con métodos CRUD + queries específicas.
- **Service layer**: Lógica de negocio separada de los endpoints.
- **Strategy pattern**: Extractores registrados en un registry por `type_code`.
- **Singleton**: PaddleOCR se instancia una sola vez (consume ~1.5 GB RAM).
- **Pipeline**: OCR → Clasificación → Extracción, con logs de cada paso.

## Añadir un nuevo tipo de documento

1. Crear extractor en `app/extractors/mi_tipo_extractor.py` (heredar de `BaseExtractor`).
2. Registrarlo en `app/extractors/registry.py`.
3. Añadir reglas de clasificación en `app/classifiers/rule_classifier.py`.
4. Crear el tipo y sus campos en `app/seeds/initial_data.py`.
