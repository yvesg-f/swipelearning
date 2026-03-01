"""Generate SwipeLearning.docx – English, concise version."""

from docx import Document
from docx.shared import Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

# ── helpers ───────────────────────────────────────────────────────────────────

def set_font(run, name="Calibri", size=11, bold=False, color=None):
    run.font.name = name
    run.font.size = Pt(size)
    run.font.bold = bold
    if color:
        run.font.color.rgb = RGBColor(*color)

def add_heading(doc, text, level=1):
    p = doc.add_heading(text, level=level)
    for run in p.runs:
        run.font.color.rgb = RGBColor(0x1F, 0x49, 0x7D)
    return p

def add_para(doc, text="", size=11):
    p = doc.add_paragraph()
    run = p.add_run(text)
    set_font(run, size=size)
    return p

def add_code_block(doc, code_text):
    for line in code_text.strip("\n").split("\n"):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after  = Pt(0)
        p.paragraph_format.left_indent  = Cm(0.5)
        pPr = p._p.get_or_add_pPr()
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), "F2F2F2")
        pPr.append(shd)
        run = p.add_run(line if line else " ")
        run.font.name = "Courier New"; run.font.size = Pt(9)
    doc.add_paragraph()

def add_table(doc, headers, rows):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Table Grid"
    for i, h in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = h
        run = cell.paragraphs[0].runs[0]
        run.bold = True; run.font.size = Pt(10); run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), "1F497D")
        cell._tc.get_or_add_tcPr().append(shd)
        cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
    for r_idx, row_data in enumerate(rows):
        fill = "DDEEFF" if r_idx % 2 == 0 else "FFFFFF"
        for c_idx, cell_text in enumerate(row_data):
            cell = table.rows[r_idx + 1].cells[c_idx]
            cell.text = cell_text
            cell.paragraphs[0].runs[0].font.size = Pt(10)
            shd = OxmlElement("w:shd")
            shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), fill)
            cell._tc.get_or_add_tcPr().append(shd)
    doc.add_paragraph()

# ── document ──────────────────────────────────────────────────────────────────

doc = Document()
for section in doc.sections:
    section.top_margin = section.bottom_margin = Cm(2.5)
    section.left_margin = Cm(3.0); section.right_margin = Cm(2.5)

# Title
title = doc.add_heading("SwipeLearning", 0)
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
for run in title.runs:
    run.font.color.rgb = RGBColor(0x1F, 0x49, 0x7D); run.font.size = Pt(26)
sub = doc.add_paragraph(); sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = sub.add_run("Project Plan  |  Distributed Systems Challenge  |  OST 2026")
set_font(r, size=11, color=(0x70, 0x70, 0x70))
doc.add_paragraph()

# 1. Project Idea
add_heading(doc, "1  Project Idea", 1)
add_para(doc,
    "SwipeLearning is a flashcard app where users create decks and swipe cards as known or "
    "unknown. It intentionally runs two stateless backend instances behind a load balancer "
    "to demonstrate core distributed systems concepts:"
)
for b in [
    "Stateless replicas – any instance can serve any request",
    "Shared state – single PostgreSQL database as the source of truth",
    "Distributed auth – JWT tokens verified locally by each replica",
    "Horizontal scaling – adding a third instance requires no code changes",
    "Load testing – k6 scripts measure throughput and replica fairness",
]:
    p = doc.add_paragraph(style="List Bullet"); p.add_run(b).font.size = Pt(11)
doc.add_paragraph()

# 2. Architecture
add_heading(doc, "2  Architecture", 1)

add_heading(doc, "2.1  Component Diagram", 2)
add_code_block(doc, """
Browser
   |  HTTP :80
   v
+---------------------------+
|          Nginx            |  <-- Load Balancer + Static File Server
+---------------------------+
   |   round-robin /api/*
   +-------------------+
   |                   |
   v                   v
+----------+     +----------+
| backend1 |     | backend2 |  <-- stateless FastAPI replicas
|  :8000   |     |  :8000   |
+----------+     +----------+
         \\       /
          v     v
     +------------------+
     |   PostgreSQL 16  |  <-- shared database
     +------------------+
""")

add_heading(doc, "2.2  Components", 2)
add_table(doc,
    ["Layer", "Component", "Responsibility"],
    [
        ["Client",        "Vanilla JS SPA",    "Card deck UI, swipe interactions, login/register"],
        ["Reverse Proxy", "Nginx",             "Serves static files, proxies /api/* round-robin to backend pool"],
        ["Backend",       "FastAPI × 2",       "REST API, business logic, JWT validation, SQLAlchemy ORM"],
        ["Auth",          "JWT (python-jose)", "Stateless token issued on login, verified on every protected route"],
        ["Database",      "PostgreSQL 16",     "Users, decks, cards, swipe history – shared by both replicas"],
    ]
)

# 3. Tech Stack
add_heading(doc, "3  Tech Stack", 1)
add_table(doc,
    ["Area", "Technology", "Reason"],
    [
        ["Backend",        "Python 3.12 + FastAPI",  "Async-ready, auto OpenAPI docs, Pydantic validation"],
        ["ORM",            "SQLAlchemy 2.0",          "Declarative models, works well with PostgreSQL"],
        ["Auth",           "JWT + bcrypt",            "Stateless – no sticky sessions needed across replicas"],
        ["Database",       "PostgreSQL 16",           "ACID, strong concurrency, reliable under load"],
        ["Frontend",       "Vanilla HTML/CSS/JS",     "No build step, served directly by Nginx"],
        ["Reverse Proxy",  "Nginx",                   "Round-robin upstream pool, path-based routing"],
        ["Containers",     "Docker + Compose",        "Single-command local cluster"],
        ["Load Testing",   "k6",                      "Scripted HTTP tests, measures replica distribution"],
    ]
)

# 4. Run
add_heading(doc, "4  Running the Project", 1)
add_para(doc, "Prerequisite: Docker Desktop")
add_code_block(doc, "docker compose up --build\n# App available at http://localhost")
add_table(doc,
    ["Container", "Role", "Address"],
    [
        ["swipelearning-db",       "PostgreSQL 16",       "db:5432"],
        ["swipelearning-backend1", "FastAPI replica 1",   "backend1:8000"],
        ["swipelearning-backend2", "FastAPI replica 2",   "backend2:8000"],
        ["swipelearning-nginx",    "Load balancer + SPA", "localhost:80"],
    ]
)

# Footer
doc.add_paragraph()
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("Yves Fricker  |  OST Distributed Systems  |  2026")
set_font(r, size=10, color=(0x70, 0x70, 0x70))

# Save
out = "docs/SwipeLearning_ProjectPlan.docx"
doc.save(out)
print(f"Saved: {out}")
