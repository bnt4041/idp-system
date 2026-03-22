"""
Extractor base y utilidades comunes para extracción de datos.
"""

import re
from abc import ABC, abstractmethod


class BaseExtractor(ABC):
    """Clase base para extractores de datos documentales."""

    @abstractmethod
    def extract(self, text: str, field_definitions: list | None = None) -> dict:
        """
        Extrae datos estructurados del texto OCR.
        Args:
            text: Texto OCR completo
            field_definitions: Definiciones de campos del tipo documental
        Returns: dict con campos extraídos
        """
        pass

    @staticmethod
    def find_by_pattern(text: str, pattern: str, group: int = 0) -> str | None:
        """Busca un patrón regex en el texto y devuelve el primer resultado."""
        match = re.search(pattern, text, re.IGNORECASE | re.MULTILINE)
        return match.group(group).strip() if match else None

    @staticmethod
    def find_all_by_pattern(text: str, pattern: str) -> list[str]:
        return re.findall(pattern, text, re.IGNORECASE | re.MULTILINE)

    @staticmethod
    def find_by_anchor(text: str, anchor: str, max_chars: int = 100) -> str | None:
        """
        Busca un texto ancla y devuelve el contenido que sigue.
        Útil para campos tipo "NIF: B12345678"
        """
        pattern = re.escape(anchor) + r"\s*[:\-]?\s*(.{1," + str(max_chars) + r"})"
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            value = match.group(1).strip()
            # Cortar en salto de línea
            value = value.split("\n")[0].strip()
            return value
        return None

    @staticmethod
    def find_by_anchors(text: str, anchors: list[str], max_chars: int = 100) -> str | None:
        """Intenta múltiples anchors hasta encontrar uno."""
        for anchor in anchors:
            result = BaseExtractor.find_by_anchor(text, anchor, max_chars)
            if result:
                return result
        return None

    @staticmethod
    def normalize_number(value: str | None) -> str | None:
        """Normaliza un número: 1.234,56 -> 1234.56"""
        if not value:
            return None
        # Eliminar espacios y puntuación de miles
        cleaned = re.sub(r'[^\d,.\-]', '', value)
        # Formato europeo: 1.234,56
        if ',' in cleaned and '.' in cleaned:
            cleaned = cleaned.replace('.', '').replace(',', '.')
        elif ',' in cleaned:
            cleaned = cleaned.replace(',', '.')
        try:
            return str(round(float(cleaned), 2))
        except ValueError:
            return value

    @staticmethod
    def normalize_date(value: str | None) -> str | None:
        """Intenta normalizar fecha a DD/MM/YYYY."""
        if not value:
            return None
        # Patrón DD/MM/YYYY o DD-MM-YYYY
        match = re.search(r'(\d{1,2})[/\-.](\d{1,2})[/\-.](\d{2,4})', value)
        if match:
            d, m, y = match.groups()
            if len(y) == 2:
                y = f"20{y}" if int(y) < 50 else f"19{y}"
            return f"{d.zfill(2)}/{m.zfill(2)}/{y}"
        return value
