"""
Clasificador basado en reglas y palabras clave.
Detecta el tipo de documento analizando el texto OCR.
"""

import re
import logging

logger = logging.getLogger(__name__)

# Reglas de clasificación: código -> {keywords, patterns, weight_threshold}
CLASSIFICATION_RULES = {
    "dni": {
        "keywords": [
            "documento nacional de identidad",
            "dni", "d.n.i",
            "documento de identidad",
            "tarjeta de identidad",
            "nie", "n.i.e",
            "número de identidad de extranjero",
        ],
        "patterns": [
            r"\b\d{8}[A-Za-z]\b",          # DNI: 8 dígitos + letra
            r"\b[XYZ]\d{7}[A-Za-z]\b",     # NIE: X/Y/Z + 7 dígitos + letra
        ],
        "min_score": 2,
    },
    "factura": {
        "keywords": [
            "factura", "invoice",
            "nº factura", "num factura", "número de factura",
            "base imponible", "iva", "i.v.a",
            "total factura", "importe total",
            "fecha factura", "fecha emisión",
            "cif", "nif",
            "forma de pago", "vencimiento",
            "subtotal", "dto", "descuento",
        ],
        "patterns": [
            r"factura\s*(?:n[ºo°]?|num|número)?\s*[:\-]?\s*\w+",
            r"(?:base\s+imponible|iva|total)\s*[:\-]?\s*[\d.,]+",
            r"(?:cif|nif)\s*[:\-]?\s*[A-Za-z]?\d+",
        ],
        "min_score": 3,
    },
    "pedido": {
        "keywords": [
            "pedido", "orden de compra", "order",
            "nº pedido", "num pedido", "número de pedido",
            "referencia pedido", "ref pedido",
            "fecha pedido", "fecha de entrega",
            "cantidad", "unidades",
            "proveedor", "cliente",
        ],
        "patterns": [
            r"pedido\s*(?:n[ºo°]?|num|número)?\s*[:\-]?\s*\w+",
            r"(?:orden|order)\s*(?:de\s+compra)?\s*[:\-]?\s*\w+",
        ],
        "min_score": 2,
    },
    "albaran": {
        "keywords": [
            "albarán", "albaran", "nota de entrega",
            "albarán de entrega", "delivery note",
            "nº albarán", "num albarán",
            "fecha entrega", "bultos",
            "transportista", "recibí",
        ],
        "patterns": [
            r"albar[aá]n\s*(?:n[ºo°]?|num|número)?\s*[:\-]?\s*\w+",
            r"nota\s+de\s+entrega",
        ],
        "min_score": 2,
    },
}


def classify_document(text: str) -> tuple[str, float]:
    """
    Clasifica texto OCR en un tipo documental.
    Retorna: (tipo_código, score_confianza)
    """
    if not text or not text.strip():
        return "documento_desconocido", 0.0

    text_lower = text.lower()
    scores: dict[str, float] = {}

    for doc_type, rules in CLASSIFICATION_RULES.items():
        score = 0.0

        # Puntuación por keywords encontradas
        for keyword in rules["keywords"]:
            if keyword.lower() in text_lower:
                score += 1.0

        # Puntuación por patrones regex
        for pattern in rules["patterns"]:
            matches = re.findall(pattern, text, re.IGNORECASE)
            score += len(matches) * 1.5  # Patterns pesan más

        scores[doc_type] = score

    if not scores:
        return "documento_desconocido", 0.0

    # El tipo con mayor puntuación gana
    best_type = max(scores, key=scores.get)
    best_score = scores[best_type]
    min_required = CLASSIFICATION_RULES[best_type]["min_score"]

    if best_score < min_required:
        logger.info(f"Clasificación inconclusa. Mejor: {best_type}={best_score}, mínimo={min_required}")
        return "documento_desconocido", round(best_score / 10, 2)

    # Normalizar confianza a 0-1
    max_possible = len(CLASSIFICATION_RULES[best_type]["keywords"]) + len(CLASSIFICATION_RULES[best_type]["patterns"]) * 1.5
    confidence = min(round(best_score / max_possible, 2), 1.0)

    logger.info(f"Documento clasificado como: {best_type} (confianza={confidence})")
    return best_type, confidence
