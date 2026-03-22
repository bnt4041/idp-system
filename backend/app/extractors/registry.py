"""
Registro de extractores por tipo documental.
"""

import logging
from app.extractors.base import BaseExtractor
from app.extractors.dni_extractor import DniExtractor
from app.extractors.factura_extractor import FacturaExtractor
from app.extractors.pedido_extractor import PedidoExtractor

logger = logging.getLogger(__name__)

# Registro: tipo_code -> instancia de extractor
_EXTRACTORS: dict[str, BaseExtractor] = {
    "dni": DniExtractor(),
    "factura": FacturaExtractor(),
    "pedido": PedidoExtractor(),
    "albaran": PedidoExtractor(),  # Reutilizar pedido para albarán (similar estructura)
}


def get_extractor(doc_type_code: str) -> BaseExtractor | None:
    """Obtiene el extractor correspondiente al tipo documental."""
    return _EXTRACTORS.get(doc_type_code)


def extract_data(doc_type_code: str, text: str, field_definitions: list | None = None) -> dict:
    """
    Ejecuta la extracción de datos para un tipo documental.
    Si no hay extractor específico, retorna dict vacío.
    """
    extractor = get_extractor(doc_type_code)
    if not extractor:
        logger.warning(f"No hay extractor para tipo: {doc_type_code}")
        return {}

    try:
        return extractor.extract(text, field_definitions)
    except Exception as e:
        logger.error(f"Error en extracción para {doc_type_code}: {e}")
        return {"_extraction_error": str(e)}


def register_extractor(doc_type_code: str, extractor: BaseExtractor):
    """Permite registrar extractores adicionales en runtime."""
    _EXTRACTORS[doc_type_code] = extractor
    logger.info(f"Extractor registrado para tipo: {doc_type_code}")


def list_available_extractors() -> list[str]:
    return list(_EXTRACTORS.keys())
