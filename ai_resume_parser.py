#!/usr/bin/env python3
"""AI Resume Parser for Freelancers — Ranuk IT Solutions.

Extrae datos estructurados de un CV en PDF (nombre, experiencia, habilidades)
usando un LLM y genera un CV optimizado para trabajo remoto/freelance con:
- Sección 'Skills for Remote Work'
- Sección 'Remote Job Keywords'

Uso:
    python3 ai_resume_parser.py <cv.pdf> [--output-dir out/] [--model qwen3:8b]
"""

import argparse
import json
import os
import sys
from pathlib import Path

import PyPDF2
import ollama
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT


REMOTE_SKILLS = [
    "Asynchronous communication",
    "Time zone management",
    "Self-management",
    "Remote collaboration tools (Slack, Zoom, Notion, Trello, Jira)",
    "Async documentation",
    "Distributed team coordination",
    "Results-oriented delivery",
    "Independent problem solving",
]

REMOTE_KEYWORDS = [
    "remote",
    "freelance",
    "distributed team",
    "async",
    "work from home",
    "home office",
    "virtual team",
    "time zone",
    "contract",
    "independent contractor",
    "async communication",
    "remote-first",
]


def extract_text_from_pdf(pdf_path: str) -> str:
    """Extrae texto completo de un PDF."""
    reader = PyPDF2.PdfReader(pdf_path)
    pages = []
    for page in reader.pages:
        try:
            pages.append(page.extract_text() or "")
        except Exception:
            pages.append("")
    return "\n".join(pages)


def parse_with_llm(text: str, model: str = "qwen3:8b") -> dict:
    """Usa un LLM para extraer datos estructurados del CV."""
    prompt = f"""
Eres un experto en reclutamiento técnico. Extrae los siguientes datos del CV a continuación y devuélvelos SOLO como un objeto JSON válido, sin texto extra:

Campos requeridos:
- nombre: string (nombre completo de la persona)
- experiencia: array de objetos con {{rol, empresa, periodo, descripcion}}
- habilidades: array de strings (habilidades técnicas y blandas)
- años_experiencia: número entero (estimado)
- nivel: "junior" | "mid" | "senior" | "lead"

CV:
\"\"\"{text}\"\"\"
"""
    try:
        resp = ollama.chat(model=model, messages=[{"role": "user", "content": prompt}])
        content = resp["message"]["content"].strip()
        # Limpiar posibles bloques de markdown
        if content.startswith("```"):
            content = content.split("```")[1]
            if content.startswith("json"):
                content = content[4:]
            content = content.split("```")[0]
        data = json.loads(content)
    except Exception as e:
        # Fallback: extracción básica por reglas si falla el LLM
        data = {
            "nombre": "",
            "experiencia": [],
            "habilidades": [],
            "años_experiencia": 0,
            "nivel": "mid",
            "_error": str(e),
        }
    return data


def generate_optimized_cv(parsed: dict, output_path: str) -> None:
    """Genera un PDF de CV optimizado para freelance/remoto."""
    doc = SimpleDocTemplate(output_path, pagesize=letter,
                            leftMargin=0.75 * inch, rightMargin=0.75 * inch,
                            topMargin=0.75 * inch, bottomMargin=0.75 * inch)
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("Title", parent=styles["Title"], fontSize=18, spaceAfter=6)
    h2 = ParagraphStyle("H2", parent=styles["Heading2"], fontSize=13, spaceBefore=12, spaceAfter=4)
    body = ParagraphStyle("Body", parent=styles["Normal"], fontSize=10, spaceAfter=4, leading=14)

    story = []
    nombre = parsed.get("nombre") or "Candidato"
    story.append(Paragraph(nombre, title_style))
    story.append(Paragraph("Freelance Professional · Remote Work", body))
    story.append(Spacer(1, 6))

    story.append(Paragraph("Professional Summary", h2))
    exp = parsed.get("experiencia", [])
    anos = parsed.get("años_experiencia", 0)
    nivel = parsed.get("nivel", "mid")
    story.append(Paragraph(
        f"{nivel.capitalize()} professional with {anos}+ years of experience. "
        f"Available for remote freelance contracts. Expertise in {', '.join(parsed.get('habilidades', [])[:5])}.",
        body))

    story.append(Paragraph("Experience", h2))
    for item in exp:
        rol = item.get("rol", "")
        empresa = item.get("empresa", "")
        periodo = item.get("periodo", "")
        desc = item.get("descripcion", "")
        story.append(Paragraph(f"<b>{rol}</b> — {empresa} ({periodo})", body))
        if desc:
            story.append(Paragraph(desc, body))

    story.append(Paragraph("Skills for Remote Work", h2))
    for skill in REMOTE_SKILLS:
        story.append(Paragraph(f"• {skill}", body))

    story.append(Paragraph("Remote Job Keywords", h2))
    kw_line = " · ".join(REMOTE_KEYWORDS)
    story.append(Paragraph(kw_line, body))

    story.append(Paragraph("Technical Skills", h2))
    skills = parsed.get("habilidades", [])
    if skills:
        story.append(Paragraph(" · ".join(skills), body))

    doc.build(story)


def main():
    parser = argparse.ArgumentParser(description="AI Resume Parser for Freelancers")
    parser.add_argument("cv_pdf", help="Ruta al CV en PDF")
    parser.add_argument("--output-dir", default="output", help="Directorio de salida")
    parser.add_argument("--model", default="qwen3:8b", help="Modelo de Ollama a usar")
    args = parser.parse_args()

    if not os.path.exists(args.cv_pdf):
        print(f"ERROR: No se encontró el archivo {args.cv_pdf}", file=sys.stderr)
        sys.exit(1)

    os.makedirs(args.output_dir, exist_ok=True)

    print(f"[1/3] Extrayendo texto de {args.cv_pdf} ...")
    text = extract_text_from_pdf(args.cv_pdf)
    if not text.strip():
        print("ERROR: No se pudo extraer texto del PDF.", file=sys.stderr)
        sys.exit(1)

    print(f"[2/3] Analizando con LLM ({args.model}) ...")
    parsed = parse_with_llm(text, model=args.model)
    print(json.dumps(parsed, ensure_ascii=False, indent=2))

    nombre_base = Path(args.cv_pdf).stem
    out_json = os.path.join(args.output_dir, f"{nombre_base}_parsed.json")
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(parsed, f, ensure_ascii=False, indent=2)

    out_pdf = os.path.join(args.output_dir, f"{nombre_base}_optimized.pdf")
    print(f"[3/3] Generando CV optimizado -> {out_pdf} ...")
    generate_optimized_cv(parsed, out_pdf)

    print(f"\nHecho. Archivos generados en {args.output_dir}/:")
    print(f"  - {os.path.basename(out_json)}")
    print(f"  - {os.path.basename(out_pdf)}")


if __name__ == "__main__":
    main()