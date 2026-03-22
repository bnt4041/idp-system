import io
import csv
import json
import logging

logger = logging.getLogger(__name__)


class ExportService:
    """Exportar datos extraídos en distintos formatos."""

    @staticmethod
    def to_json(extracted_data: dict) -> str:
        return json.dumps(extracted_data, ensure_ascii=False, indent=2)

    @staticmethod
    def to_csv(extracted_data: dict) -> str:
        if not extracted_data:
            return ""

        output = io.StringIO()
        # Si tiene "lineas" (tabla), exportar como tabla
        lineas = extracted_data.get("lineas", [])
        flat_fields = {k: v for k, v in extracted_data.items() if k != "lineas"}

        if flat_fields:
            writer = csv.writer(output)
            writer.writerow(["campo", "valor"])
            for key, value in flat_fields.items():
                writer.writerow([key, value])

        if lineas and isinstance(lineas, list) and len(lineas) > 0:
            output.write("\n--- Líneas ---\n")
            if isinstance(lineas[0], dict):
                headers = list(lineas[0].keys())
                writer = csv.DictWriter(output, fieldnames=headers)
                writer.writeheader()
                for linea in lineas:
                    writer.writerow(linea)

        return output.getvalue()

    @staticmethod
    def to_text(extracted_data: dict, doc_type: str | None = None) -> str:
        if not extracted_data:
            return "Sin datos extraídos."

        lines = []
        if doc_type:
            lines.append(f"Tipo de documento: {doc_type}")
            lines.append("=" * 40)

        lineas = extracted_data.get("lineas", [])
        flat_fields = {k: v for k, v in extracted_data.items() if k != "lineas"}

        for key, value in flat_fields.items():
            lines.append(f"{key}: {value}")

        if lineas:
            lines.append("")
            lines.append("--- Líneas de detalle ---")
            for i, linea in enumerate(lineas, 1):
                if isinstance(linea, dict):
                    parts = [f"{k}={v}" for k, v in linea.items()]
                    lines.append(f"  {i}. {', '.join(parts)}")
                else:
                    lines.append(f"  {i}. {linea}")

        return "\n".join(lines)
