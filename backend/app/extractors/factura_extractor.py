"""
Extractor para facturas.
"""

import re
from app.extractors.base import BaseExtractor


class FacturaExtractor(BaseExtractor):

    def extract(self, text: str, field_definitions: list | None = None) -> dict:
        result = {
            "numero_factura": self._extract_numero_factura(text),
            "fecha_factura": self._extract_fecha_factura(text),
            "nif_emisor": self._extract_nif(text, emisor=True),
            "nif_receptor": self._extract_nif(text, emisor=False),
            "proveedor": self._extract_proveedor(text),
            "cliente": self._extract_cliente(text),
            "base_imponible": self._extract_importe(text, ["base imponible", "base imp", "subtotal", "base"]),
            "iva_porcentaje": self._extract_iva_porcentaje(text),
            "iva_importe": self._extract_importe(text, ["cuota iva", "importe iva", "iva"]),
            "total": self._extract_importe(text, ["total factura", "importe total", "total", "total a pagar"]),
            "forma_pago": self.find_by_anchors(text, ["forma de pago", "forma pago", "método de pago", "pago"]),
            "fecha_vencimiento": self._extract_fecha_vencimiento(text),
            "lineas": self._extract_lineas(text),
        }
        return {k: v for k, v in result.items() if v is not None}

    def _extract_numero_factura(self, text: str) -> str | None:
        patterns = [
            r'(?:factura|fra|fact|invoice)\s*(?:n[ºo°]?|num|número|nro)?\s*[:\-]?\s*([A-Za-z0-9\-/]+)',
            r'(?:n[ºo°]\s*factura)\s*[:\-]?\s*([A-Za-z0-9\-/]+)',
        ]
        for p in patterns:
            result = self.find_by_pattern(text, p, group=1)
            if result:
                return result
        return None

    def _extract_fecha_factura(self, text: str) -> str | None:
        value = self.find_by_anchors(text, [
            "fecha factura", "fecha emisión", "fecha de emisión",
            "fecha de factura", "fecha", "date",
        ])
        return self.normalize_date(value)

    def _extract_nif(self, text: str, emisor: bool = True) -> str | None:
        # Buscar todos los NIF/CIF en el texto
        nifs = re.findall(r'\b([A-Za-z]\d{7,8}[A-Za-z0-9]?|\d{8}[A-Za-z])\b', text)
        if not nifs:
            return None
        # Heurística simple: el primero suele ser el emisor
        idx = 0 if emisor else min(1, len(nifs) - 1)
        return nifs[idx].upper() if idx < len(nifs) else None

    def _extract_proveedor(self, text: str) -> str | None:
        return self.find_by_anchors(text, [
            "proveedor", "emisor", "razón social", "empresa",
        ])

    def _extract_cliente(self, text: str) -> str | None:
        return self.find_by_anchors(text, [
            "cliente", "receptor", "destinatario", "facturar a",
        ])

    def _extract_importe(self, text: str, anchors: list[str]) -> str | None:
        value = self.find_by_anchors(text, anchors, max_chars=30)
        if value:
            # Extraer número del valor
            match = re.search(r'[\d.,]+', value)
            if match:
                return self.normalize_number(match.group())
        return None

    def _extract_iva_porcentaje(self, text: str) -> str | None:
        match = re.search(r'(\d{1,2})\s*%\s*(?:iva|i\.v\.a)', text, re.IGNORECASE)
        if not match:
            match = re.search(r'(?:iva|i\.v\.a)\s*[:\-]?\s*(\d{1,2})\s*%', text, re.IGNORECASE)
        return f"{match.group(1)}%" if match else None

    def _extract_fecha_vencimiento(self, text: str) -> str | None:
        value = self.find_by_anchors(text, [
            "fecha vencimiento", "vencimiento", "fecha de vencimiento", "vto",
        ])
        return self.normalize_date(value)

    def _extract_lineas(self, text: str) -> list[dict] | None:
        """Intenta extraer líneas de detalle de la factura."""
        # Patrón simple para líneas: cantidad - descripción - precio
        lines = []
        pattern = r'(\d+)\s+(.{5,60}?)\s+([\d.,]+)\s*€?\s*([\d.,]+)\s*€?'
        matches = re.findall(pattern, text)

        for m in matches:
            try:
                lines.append({
                    "cantidad": m[0],
                    "descripcion": m[1].strip(),
                    "precio_unitario": self.normalize_number(m[2]),
                    "importe": self.normalize_number(m[3]),
                })
            except (IndexError, ValueError):
                continue

        return lines if lines else None
