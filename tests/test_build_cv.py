"""Tests para el generador de CV (build_cv.py)."""

import os
import sys
import json
import tempfile

import pytest
from docx import Document

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import build_cv


def test_main_generates_docx(tmp_path, monkeypatch):
    """main() debe generar un DOCX válido a partir de cv_config.json."""
    config_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "cv_config.json")
    out_name = "test_cv_output"

    monkeypatch.setattr(sys, "argv", ["build_cv.py", config_path, "--output", out_name])
    captured = {}

    def fake_exit(code=0):
        captured["code"] = code
        raise SystemExit(code)

    monkeypatch.setattr(sys, "exit", fake_exit)

    try:
        build_cv.main()
    except SystemExit:
        pass

    docx_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", f"{out_name}.docx")
    docx_path = os.path.abspath(docx_path)

    assert captured.get("code") in (None, 0), f"main() falló con código {captured.get('code')}"
    assert os.path.exists(docx_path), f"No se generó el DOCX en {docx_path}"

    doc = Document(docx_path)
    full_text = "\n".join(p.text for p in doc.paragraphs)
    assert "Emilio Ranucoli" in full_text
    assert "Machine Learning Engineer" in full_text

    os.remove(docx_path)


def test_main_generates_pdf_when_requested(tmp_path, monkeypatch):
    """main() con --output-pdf debe generar un PDF válido además del DOCX."""
    import shutil
    if shutil.which("libreoffice") is None:
        pytest.skip("LibreOffice no está instalado; no se puede generar PDF")
    out_name = "test_cv_pdf_output"

    monkeypatch.setattr(sys, "argv", ["build_cv.py", config_path, "--output", out_name, "--output-pdf"])
    captured = {}

    def fake_exit(code=0):
        captured["code"] = code
        raise SystemExit(code)

    monkeypatch.setattr(sys, "exit", fake_exit)

    try:
        build_cv.main()
    except SystemExit:
        pass

    base = os.path.dirname(os.path.abspath(__file__))
    docx_path = os.path.abspath(os.path.join(base, "..", f"{out_name}.docx"))
    pdf_path = os.path.abspath(os.path.join(base, "..", f"{out_name}.pdf"))

    assert captured.get("code") in (None, 0), f"main() falló con código {captured.get('code')}"
    assert os.path.exists(docx_path), f"No se generó el DOCX en {docx_path}"
    assert os.path.exists(pdf_path), f"No se generó el PDF en {pdf_path}"

    # El PDF debe empezar con el magic number de PDF
    with open(pdf_path, "rb") as f:
        header = f.read(5)
    assert header == b"%PDF-"

    os.remove(docx_path)
    os.remove(pdf_path)


def test_main_exits_nonzero_on_invalid_config(tmp_path, monkeypatch):
    """main() debe salir con código != 0 si el config es inválido."""
    invalid_config = tmp_path / "invalid.json"
    invalid_config.write_text(json.dumps({"name": "Solo nombre"}), encoding="utf-8")

    monkeypatch.setattr(sys, "argv", ["build_cv.py", str(invalid_config)])
    captured = {}

    def fake_exit(code=0):
        captured["code"] = code
        raise SystemExit(code)

    monkeypatch.setattr(sys, "exit", fake_exit)

    try:
        build_cv.main()
    except SystemExit:
        pass

    assert captured.get("code", 0) != 0, "main() debería salir con código != 0 para config inválido"


def test_add_hyperlink_appends_hyperlink_element():
    """add_hyperlink debe agregar un elemento w:hyperlink al párrafo."""
    from docx import Document
    doc = Document()
    p = doc.add_paragraph("texto")
    build_cv.add_hyperlink(p, "https://github.com/RanuK12", "GitHub")

    xml = p._p.xml
    assert "w:hyperlink" in xml
    assert "GitHub" in xml
    # La URL vive en las relaciones del documento, no inline en el párrafo
    rels = doc.part.rels
    assert any("https://github.com/RanuK12" == rel.target_ref for rel in rels.values())
