#!/usr/bin/env python3
"""Genera 5 CVs de prueba en PDF para testear el AI Resume Parser."""
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

cv_data = [
    {
        "file": "cv_ana_garcia.pdf",
        "nombre": "Ana García López",
        "resumen": "Desarrolladora Full Stack con 4 años de experiencia en aplicaciones web.",
        "exp": [
            ("Senior Frontend Developer", "TechSolutions SRL", "2022 - Presente",
             "Desarrollo de interfaces con React y TypeScript. Integración de APIs REST. Trabajo en equipo distribuido."),
            ("Junior Web Developer", "WebAgency", "2020 - 2022",
             "Maquetado HTML/CSS. Mantenimiento de sitios WordPress. Soporte a clientes."),
        ],
        "skills": ["JavaScript", "React", "TypeScript", "Node.js", "HTML/CSS", "Git", "APIs REST"],
    },
    {
        "file": "cv_carlos_ruiz.pdf",
        "nombre": "Carlos Ruiz Méndez",
        "resumen": "Data Scientist especializado en machine learning y análisis de datos con 6 años de experiencia.",
        "exp": [
            ("Machine Learning Engineer", "DataCorp", "2021 - Presente",
             "Modelos predictivos con Python y scikit-learn. Pipelines de datos con Airflow. Despliegue en AWS."),
            ("Data Analyst", "StatsInc", "2018 - 2021",
             "Análisis exploratorio con SQL y Python. Visualización con Tableau y Power BI."),
        ],
        "skills": ["Python", "Machine Learning", "scikit-learn", "SQL", "AWS", "Airflow", "Tableau", "Pandas"],
    },
    {
        "file": "cv_sofia_martin.pdf",
        "nombre": "Sofía Martín",
        "resumen": "UX/UI Designer con 3 años de experiencia diseñando productos digitales para startups.",
        "exp": [
            ("Product Designer", "StartupX", "2023 - Presente",
             "Diseño de interfaces móviles y web. Prototipado en Figma. Investigación de usuarios."),
            ("Junior UX Designer", "DiseñoDigital", "2021 - 2023",
             "Wireframes y mockups. Test de usabilidad. Diseño de sistemas de componentes."),
        ],
        "skills": ["Figma", "UX Research", "UI Design", "Prototipado", "Adobe XD", "User Testing", "Design Systems"],
    },
    {
        "file": "cv_diego_fernandez.pdf",
        "nombre": "Diego Fernández",
        "resumen": "DevOps Engineer con 5 años de experiencia en infraestructura en la nube y CI/CD.",
        "exp": [
            ("DevOps Engineer", "CloudOps", "2020 - Presente",
             "Infraestructura como código con Terraform. CI/CD con GitHub Actions. Kubernetes y Docker."),
            ("SysAdmin Junior", "HostingPro", "2018 - 2020",
             "Administración de servidores Linux. Monitoreo con Prometheus y Grafana. Backups."),
        ],
        "skills": ["Docker", "Kubernetes", "Terraform", "AWS", "GitHub Actions", "Linux", "CI/CD", "Prometheus"],
    },
    {
        "file": "cv_lucia_romero.pdf",
        "nombre": "Lucía Romero",
        "resumen": "Digital Marketing Specialist con 4 años de experiencia en campañas online y SEO.",
        "exp": [
            ("SEO Specialist", "MarketingPlus", "2022 - Presente",
             "Optimización SEO on-page y off-page. Análisis de palabras clave. Google Analytics."),
            ("Community Manager", "AgenciaRed", "2020 - 2022",
             "Gestión de redes sociales. Creación de contenido. Campañas publicitarias en Meta Ads."),
        ],
        "skills": ["SEO", "Google Analytics", "Meta Ads", "Content Strategy", "Social Media", "SEM", "WordPress"],
    },
]

styles = getSampleStyleSheet()
title_style = ParagraphStyle("Title", parent=styles["Title"], fontSize=16, spaceAfter=8)
h2 = ParagraphStyle("H2", parent=styles["Heading2"], fontSize=12, spaceBefore=10, spaceAfter=4)
body = ParagraphStyle("Body", parent=styles["Normal"], fontSize=10, spaceAfter=4, leading=14)

for cv in cv_data:
    doc = SimpleDocTemplate(cv["file"], pagesize=letter,
                            leftMargin=0.75 * inch, rightMargin=0.75 * inch,
                            topMargin=0.75 * inch, bottomMargin=0.75 * inch)
    story = []
    story.append(Paragraph(cv["nombre"], title_style))
    story.append(Paragraph(cv["resumen"], body))
    story.append(Spacer(1, 6))
    story.append(Paragraph("Experience", h2))
    for rol, empresa, periodo, desc in cv["exp"]:
        story.append(Paragraph(f"<b>{rol}</b> — {empresa} ({periodo})", body))
        story.append(Paragraph(desc, body))
    story.append(Paragraph("Skills", h2))
    story.append(Paragraph(" · ".join(cv["skills"]), body))
    doc.build(story)
    print(f"Generado: {cv['file']}")

print("\nTodos los CVs de prueba generados.")