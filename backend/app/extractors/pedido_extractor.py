"""
Extractor para pedidos / órdenes de compra.
"""

import re
from app.extractors.base import BaseExtractor


class PedidoExtractor(BaseExtractor):

    def extract(self, text: str, field_definitions: list | None = None) -> dict:
        result = {
            "numero_pedido": self._extract_numero_pedido(text),
            "fecha_pedido": self._extract_fecha_pedido(text),
            "cliente": self.find_by_anchors(text, ["cliente", "comprador", "solicitante"]),
            "proveedor": self.find_by_anchors(text, ["proveedor", "vendedor", "suministrador"]),
            "nif": self._extract_nif(text),
            "direccion_entrega": self.find_by_anchors(text, [
                "dirección de entrega", "entregar en", "dirección entrega",
                "dirección", "domicilio",
            ], max_chars=150),
            "fecha_entrega": self._extract_fecha_entrega(text),
            "referencia": self.find_by_anchors(text, ["referencia", "ref", "nº ref"]),
            "total": self._extract_total(text),
            "observaciones": self.find_by_anchors(text, [
                "observaciones", "notas", "comentarios",
            ], max_chars=200),
            "lineas": self._extract_lineas(text),
        }
        return {k: v for k, v in result.items() if v is not None}

    def _extract_numero_pedido(self, text: str) -> str | None:
        patterns = [
            r'(?:pedido|orden|order)\s*(?:n[ºo°]?|num|número|nro)?\s*[:\-]?\s*([A-Za-z0-9\-/]+)',
            r'(?:n[ºo°]\s*pedido)\s*[:\-]?\s*([A-Za-z0-9\-/]+)',
        ]
        for p in patterns:
            result = self.find_by_pattern(text, p, group=1)
            if result:
                return result
        return None

    def _extract_fecha_pedido(self, text: str) -> str | None:
        value = self.find_by_anchors(text, [
            "fecha pedido", "fecha de pedido", "fecha",
        ])
        return self.normalize_date(value)

    def _extract_nif(self, text: str) -> str | None:
        match = re.search(r'\b([A-Za-z]\d{7,8}[A-Za-z0-9]?|\d{8}[A-Za-z])\b', text)
        return match.group(1).upper() if match else None

    def _extract_fecha_entrega(self, text: str) -> str | None:
        value = self.find_by_anchors(text, [
            "fecha de entrega", "entrega", "fecha entrega prevista",
        ])
        return self.normalize_date(value)

    def _extract_total(self, text: str) -> str | None:
        value = self.find_by_anchors(text, [
            "total pedido", "importe total", "total",
        ], max_chars=30)
        if value:
            match = re.search(r'[\d.,]+', value)
            if match:
                return self.normalize_number(match.group())
        return None

    def _extract_lineas(self, text: str) -> list[dict] | None:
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
