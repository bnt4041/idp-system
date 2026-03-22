from app.extractors.dni_extractor import DniExtractor
from app.extractors.factura_extractor import FacturaExtractor
from app.extractors.pedido_extractor import PedidoExtractor
from app.extractors.base import BaseExtractor


def test_dni_extraction():
    text = """
    DOCUMENTO NACIONAL DE IDENTIDAD
    Apellidos: GARCÍA LÓPEZ
    Nombre: JUAN ANTONIO
    Fecha de nacimiento: 15/03/1985
    DNI 12345678Z
    Sexo: M
    Nacionalidad: ESPAÑOLA
    """
    extractor = DniExtractor()
    result = extractor.extract(text)

    assert result.get("numero_documento") == "12345678Z"
    assert "GARCÍA" in result.get("apellidos", "")
    assert "JUAN" in result.get("nombre", "")
    assert result.get("sexo") == "M"


def test_factura_extraction():
    text = """
    FACTURA Nº: F-2024-001
    Fecha factura: 15/01/2024
    Proveedor: Suministros ABC S.L.
    CIF: B12345678
    Cliente: Mi Empresa
    Base imponible: 1.000,00
    IVA 21%: 210,00
    Total factura: 1.210,00
    Forma de pago: Transferencia bancaria
    """
    extractor = FacturaExtractor()
    result = extractor.extract(text)

    assert result.get("numero_factura") == "F-2024-001"
    assert "1000" in str(result.get("base_imponible", ""))
    assert "21%" in str(result.get("iva_porcentaje", ""))
    assert result.get("total") is not None


def test_pedido_extraction():
    text = """
    PEDIDO Nº: P-2024-100
    Fecha pedido: 01/02/2024
    Cliente: Empresa ABC
    Proveedor: Suministros XYZ
    Referencia: REF-001
    Total: 5.500,00
    """
    extractor = PedidoExtractor()
    result = extractor.extract(text)

    assert result.get("numero_pedido") == "P-2024-100"
    assert result.get("cliente") is not None
    assert result.get("total") is not None


def test_normalize_number():
    assert BaseExtractor.normalize_number("1.234,56") == "1234.56"
    assert BaseExtractor.normalize_number("1234.56") == "1234.56"
    assert BaseExtractor.normalize_number("1.000") == "1000.0"
    assert BaseExtractor.normalize_number(None) is None


def test_normalize_date():
    assert BaseExtractor.normalize_date("15/03/1985") == "15/03/1985"
    assert BaseExtractor.normalize_date("1-2-24") == "01/02/2024"
    assert BaseExtractor.normalize_date(None) is None
