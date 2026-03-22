"""
Datos iniciales para tipos documentales y campos.
Se ejecuta al arrancar la aplicación si no existen datos.
"""

import logging
from sqlalchemy.orm import Session
from app.models.document_type import DocumentType
from app.models.field_definition import FieldDefinition

logger = logging.getLogger(__name__)

SEED_DOCUMENT_TYPES = [
    {
        "code": "dni",
        "name": "DNI / NIE",
        "description": "Documento Nacional de Identidad o NIE",
        "extraction_strategy": "rules",
        "fields": [
            {"code": "numero_documento", "label": "Número de documento", "data_type": "string", "required": True,
             "regex_pattern": r"^\d{8}[A-Z]$|^[XYZ]\d{7}[A-Z]$",
             "aliases_json": ["dni", "nie", "número", "num"], "sort_order": 1},
            {"code": "nombre", "label": "Nombre", "data_type": "string", "required": True,
             "aliases_json": ["nombre", "name", "nom"], "sort_order": 2},
            {"code": "apellidos", "label": "Apellidos", "data_type": "string", "required": True,
             "aliases_json": ["apellidos", "apellido", "surname"], "sort_order": 3},
            {"code": "fecha_nacimiento", "label": "Fecha de nacimiento", "data_type": "date",
             "aliases_json": ["nacimiento", "fecha nacimiento"], "sort_order": 4},
            {"code": "fecha_caducidad", "label": "Fecha de caducidad", "data_type": "date",
             "aliases_json": ["caducidad", "validez"], "sort_order": 5},
            {"code": "sexo", "label": "Sexo", "data_type": "string",
             "aliases_json": ["sexo", "sex"], "sort_order": 6},
            {"code": "nacionalidad", "label": "Nacionalidad", "data_type": "string",
             "aliases_json": ["nacionalidad", "nationality"], "sort_order": 7},
        ],
    },
    {
        "code": "factura",
        "name": "Factura",
        "description": "Factura de proveedor o cliente",
        "extraction_strategy": "rules",
        "fields": [
            {"code": "numero_factura", "label": "Nº Factura", "data_type": "string", "required": True,
             "aliases_json": ["factura", "nº factura", "num factura", "invoice"], "sort_order": 1},
            {"code": "fecha_factura", "label": "Fecha", "data_type": "date", "required": True,
             "aliases_json": ["fecha", "fecha factura", "fecha emisión"], "sort_order": 2},
            {"code": "nif_emisor", "label": "NIF Emisor", "data_type": "string",
             "regex_pattern": r"^[A-Z]\d{7,8}[A-Z0-9]?$|^\d{8}[A-Z]$",
             "aliases_json": ["cif", "nif", "nif emisor"], "sort_order": 3},
            {"code": "proveedor", "label": "Proveedor", "data_type": "string",
             "aliases_json": ["proveedor", "emisor", "razón social"], "sort_order": 4},
            {"code": "cliente", "label": "Cliente", "data_type": "string",
             "aliases_json": ["cliente", "receptor", "destinatario"], "sort_order": 5},
            {"code": "base_imponible", "label": "Base Imponible", "data_type": "number",
             "aliases_json": ["base imponible", "subtotal", "base"], "sort_order": 6},
            {"code": "iva_porcentaje", "label": "% IVA", "data_type": "string",
             "aliases_json": ["iva", "% iva"], "sort_order": 7},
            {"code": "iva_importe", "label": "Importe IVA", "data_type": "number",
             "aliases_json": ["cuota iva", "importe iva"], "sort_order": 8},
            {"code": "total", "label": "Total", "data_type": "number", "required": True,
             "aliases_json": ["total", "total factura", "importe total"], "sort_order": 9},
            {"code": "forma_pago", "label": "Forma de Pago", "data_type": "string",
             "aliases_json": ["forma de pago", "forma pago", "pago"], "sort_order": 10},
        ],
    },
    {
        "code": "pedido",
        "name": "Pedido",
        "description": "Pedido de cliente u orden de compra",
        "extraction_strategy": "rules",
        "fields": [
            {"code": "numero_pedido", "label": "Nº Pedido", "data_type": "string", "required": True,
             "aliases_json": ["pedido", "nº pedido", "orden", "order"], "sort_order": 1},
            {"code": "fecha_pedido", "label": "Fecha", "data_type": "date",
             "aliases_json": ["fecha", "fecha pedido"], "sort_order": 2},
            {"code": "cliente", "label": "Cliente", "data_type": "string",
             "aliases_json": ["cliente", "comprador", "solicitante"], "sort_order": 3},
            {"code": "proveedor", "label": "Proveedor", "data_type": "string",
             "aliases_json": ["proveedor", "vendedor"], "sort_order": 4},
            {"code": "fecha_entrega", "label": "Fecha de entrega", "data_type": "date",
             "aliases_json": ["entrega", "fecha entrega"], "sort_order": 5},
            {"code": "total", "label": "Total", "data_type": "number",
             "aliases_json": ["total", "importe total", "total pedido"], "sort_order": 6},
            {"code": "referencia", "label": "Referencia", "data_type": "string",
             "aliases_json": ["referencia", "ref"], "sort_order": 7},
        ],
    },
    {
        "code": "albaran",
        "name": "Albarán",
        "description": "Albarán de entrega",
        "extraction_strategy": "rules",
        "fields": [
            {"code": "numero_albaran", "label": "Nº Albarán", "data_type": "string", "required": True,
             "aliases_json": ["albarán", "nº albarán", "nota entrega"], "sort_order": 1},
            {"code": "fecha", "label": "Fecha", "data_type": "date",
             "aliases_json": ["fecha", "fecha entrega"], "sort_order": 2},
            {"code": "proveedor", "label": "Proveedor", "data_type": "string",
             "aliases_json": ["proveedor", "emisor"], "sort_order": 3},
            {"code": "cliente", "label": "Cliente", "data_type": "string",
             "aliases_json": ["cliente", "receptor", "destinatario"], "sort_order": 4},
            {"code": "referencia_pedido", "label": "Ref. Pedido", "data_type": "string",
             "aliases_json": ["ref pedido", "pedido", "nº pedido"], "sort_order": 5},
        ],
    },
    {
        "code": "documento_desconocido",
        "name": "Documento desconocido",
        "description": "Tipo por defecto cuando no se puede clasificar",
        "extraction_strategy": "none",
        "fields": [],
    },
]


def seed_initial_data(db: Session):
    """Inserta datos iniciales si no existen."""
    existing = db.query(DocumentType).count()
    if existing > 0:
        logger.info(f"Ya existen {existing} tipos documentales. Saltando seed.")
        return

    logger.info("Insertando datos iniciales...")
    for type_data in SEED_DOCUMENT_TYPES:
        fields_data = type_data.pop("fields")
        dt = DocumentType(**type_data)
        db.add(dt)
        db.flush()

        for field_data in fields_data:
            field_data["document_type_id"] = dt.id
            fd = FieldDefinition(**field_data)
            db.add(fd)

    db.commit()
    logger.info(f"Seed completado: {len(SEED_DOCUMENT_TYPES)} tipos documentales creados.")
