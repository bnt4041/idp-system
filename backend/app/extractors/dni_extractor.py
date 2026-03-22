"""
Extractor para DNI / NIE español.
"""

import re
from app.extractors.base import BaseExtractor


class DniExtractor(BaseExtractor):

    def extract(self, text: str, field_definitions: list | None = None) -> dict:
        result = {
            "numero_documento": self._extract_dni_number(text),
            "nombre": self._extract_nombre(text),
            "apellidos": self._extract_apellidos(text),
            "fecha_nacimiento": self._extract_fecha_nacimiento(text),
            "fecha_expedicion": self._extract_fecha(text, ["fecha de expedición", "expedición", "fecha exp", "válido desde"]),
            "fecha_caducidad": self._extract_fecha(text, ["fecha de caducidad", "caducidad", "válido hasta", "validez"]),
            "sexo": self._extract_sexo(text),
            "nacionalidad": self._extract_nacionalidad(text),
        }
        return {k: v for k, v in result.items() if v is not None}

    def _extract_dni_number(self, text: str) -> str | None:
        # DNI: 8 dígitos + letra
        match = re.search(r'\b(\d{8}\s*[A-Za-z])\b', text)
        if match:
            return match.group(1).replace(" ", "").upper()
        # NIE: X/Y/Z + 7 dígitos + letra
        match = re.search(r'\b([XYZxyz]\s*\d{7}\s*[A-Za-z])\b', text)
        if match:
            return match.group(1).replace(" ", "").upper()
        return None

    def _extract_nombre(self, text: str) -> str | None:
        return self.find_by_anchors(text, [
            "nombre", "nombres", "name", "nom",
        ])

    def _extract_apellidos(self, text: str) -> str | None:
        return self.find_by_anchors(text, [
            "apellidos", "apellido", "surname", "cognoms",
        ])

    def _extract_fecha_nacimiento(self, text: str) -> str | None:
        value = self.find_by_anchors(text, [
            "fecha de nacimiento", "nacimiento", "f. nacimiento", "date of birth",
        ])
        return self.normalize_date(value)

    def _extract_fecha(self, text: str, anchors: list[str]) -> str | None:
        value = self.find_by_anchors(text, anchors)
        return self.normalize_date(value)

    def _extract_sexo(self, text: str) -> str | None:
        value = self.find_by_anchors(text, ["sexo", "sex"])
        if value:
            v = value.upper().strip()
            if v.startswith("M") and not v.startswith("MU"):
                return "M"
            elif v.startswith("F") or v.startswith("MU"):
                return "F"
            return v[:1]
        return None

    def _extract_nacionalidad(self, text: str) -> str | None:
        return self.find_by_anchors(text, [
            "nacionalidad", "nationality",
        ])
