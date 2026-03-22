from app.classifiers.rule_classifier import classify_document


def test_classify_factura():
    text = """
    FACTURA Nº: F-2024-001
    Fecha factura: 15/01/2024
    Base imponible: 1.000,00 €
    IVA 21%: 210,00 €
    Total factura: 1.210,00 €
    NIF: B12345678
    """
    doc_type, confidence = classify_document(text)
    assert doc_type == "factura"
    assert confidence > 0


def test_classify_dni():
    text = """
    DOCUMENTO NACIONAL DE IDENTIDAD
    DNI 12345678Z
    Nombre: JUAN
    Apellidos: GARCÍA LÓPEZ
    Fecha de nacimiento: 01/01/1990
    """
    doc_type, confidence = classify_document(text)
    assert doc_type == "dni"
    assert confidence > 0


def test_classify_pedido():
    text = """
    PEDIDO Nº: P-2024-100
    Fecha pedido: 01/02/2024
    Cliente: Empresa ABC
    Proveedor: Suministros XYZ
    Cantidad: 100
    """
    doc_type, confidence = classify_document(text)
    assert doc_type == "pedido"


def test_classify_unknown():
    text = "texto aleatorio sin contexto documental claro"
    doc_type, confidence = classify_document(text)
    assert doc_type == "documento_desconocido"


def test_classify_empty():
    doc_type, confidence = classify_document("")
    assert doc_type == "documento_desconocido"
    assert confidence == 0.0
