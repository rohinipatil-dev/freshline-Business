"""Generate PDF + PPTX founder/CFO deliverables for Freshline."""

from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

OUT = Path(__file__).resolve().parent
INK = colors.HexColor("#1c1917")
LEAF = colors.HexColor("#3d9a63")
MUTED = colors.HexColor("#57534e")
SAND = colors.HexColor("#faf7f2")
LINE = colors.HexColor("#e7e5e4")


def pdf_styles():
    base = getSampleStyleSheet()
    return {
        "title": ParagraphStyle(
            "TitleFL",
            parent=base["Title"],
            fontName="Helvetica-Bold",
            fontSize=22,
            textColor=INK,
            spaceAfter=8,
            alignment=TA_CENTER,
        ),
        "subtitle": ParagraphStyle(
            "SubFL",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=11,
            textColor=MUTED,
            alignment=TA_CENTER,
            spaceAfter=18,
        ),
        "h1": ParagraphStyle(
            "H1FL",
            parent=base["Heading1"],
            fontName="Helvetica-Bold",
            fontSize=14,
            textColor=INK,
            spaceBefore=14,
            spaceAfter=8,
        ),
        "body": ParagraphStyle(
            "BodyFL",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=10,
            textColor=INK,
            leading=14,
            spaceAfter=6,
        ),
        "bullet": ParagraphStyle(
            "BulletFL",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=10,
            textColor=INK,
            leading=13,
            leftIndent=12,
            spaceAfter=3,
        ),
        "small": ParagraphStyle(
            "SmallFL",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=8,
            textColor=MUTED,
            leading=11,
        ),
    }


def styled_table(data, col_widths=None):
    t = Table(data, colWidths=col_widths, repeatRows=1)
    t.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), INK),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("BACKGROUND", (0, 1), (-1, -1), SAND),
                ("TEXTCOLOR", (0, 1), (-1, -1), INK),
                ("GRID", (0, 0), (-1, -1), 0.4, LINE),
                ("ALIGN", (1, 0), (-1, -1), "RIGHT"),
                ("ALIGN", (0, 0), (0, -1), "LEFT"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    return t


def build_cfo_pdf(path: Path):
    styles = pdf_styles()
    doc = SimpleDocTemplate(
        str(path),
        pagesize=A4,
        leftMargin=18 * mm,
        rightMargin=18 * mm,
        topMargin=16 * mm,
        bottomMargin=16 * mm,
    )
    story = []
    story.append(Paragraph("Freshline WhatsApp Ordering", styles["title"]))
    story.append(Paragraph("CFO Cost & Profitability Note", styles["subtitle"]))
    story.append(Paragraph("Rohini Patil — AI Architect", styles["subtitle"]))
    story.append(
        Paragraph(
            "Planning model assuming a <b>50% voice-note mix</b>. Figures in USD. "
            "Not invoice-exact accounting.",
            styles["body"],
        )
    )

    story.append(Paragraph("1. What is included", styles["h1"]))
    for b in [
        "• Azure backend + dashboard Container Apps, Postgres, Functions, Blob",
        "• WhatsApp/Twilio messaging, Azure OpenAI GPT orchestration, Whisper for voice",
        "• Not included: delivery fleet, warehouse labor, payment fees, payroll, marketing",
    ]:
        story.append(Paragraph(b, styles["bullet"]))

    story.append(Paragraph("2. Cost assumptions", styles["h1"]))
    story.append(Paragraph("Fixed monthly platform cost: <b>$85</b>", styles["body"]))
    story.append(
        Paragraph(
            "Variable blended cost per message: <b>$0.022</b> "
            "(text base $0.012 + 50% × $0.020 voice surcharge)",
            styles["body"],
        )
    )

    story.append(Paragraph("3. Monthly platform cost by volume", styles["h1"]))
    cost_rows = [
        ["Messages / month", "Fixed", "Variable", "Total", "Cost / msg"],
        ["1,000", "$85", "$22", "$107", "$0.107"],
        ["5,000", "$85", "$110", "$195", "$0.039"],
        ["10,000", "$85", "$220", "$305", "$0.031"],
        ["50,000", "$85", "$1,100", "$1,185", "$0.024"],
    ]
    story.append(styled_table(cost_rows, [95, 70, 80, 80, 80]))
    story.append(Spacer(1, 10))

    story.append(Paragraph("4. Commercial scenarios", styles["h1"]))
    profit_rows = [
        ["Scenario", "AOV", "GM%", "Msgs/order", "Contribution/order", "Breakeven orders"],
        ["Conservative", "$28", "18%", "10", "$4.82", "18"],
        ["Base", "$34", "22%", "8", "$7.30", "12"],
        ["Upside", "$42", "26%", "6", "$10.79", "8"],
    ]
    story.append(styled_table(profit_rows, [85, 50, 45, 70, 95, 90]))
    story.append(Spacer(1, 10))

    story.append(Paragraph("5. Base-case profitability by volume", styles["h1"]))
    story.append(
        Paragraph("Base case: $34 AOV · 22% gross margin · 8 messages/order", styles["body"])
    )
    base_rows = [
        ["Messages", "Orders", "Gross profit", "Platform cost", "Net contribution"],
        ["1,000", "125", "$935", "$107", "$828"],
        ["5,000", "625", "$4,675", "$195", "$4,480"],
        ["10,000", "1,250", "$9,350", "$305", "$9,045"],
        ["50,000", "6,250", "$46,750", "$1,185", "$45,565"],
    ]
    story.append(styled_table(base_rows, [80, 70, 90, 90, 100]))
    story.append(Spacer(1, 12))

    story.append(Paragraph("6. CFO takeaways", styles["h1"]))
    for b in [
        "• Platform cost remains modest even with heavy voice usage",
        "• Unit economics improve sharply with volume ($0.107 → $0.024/msg)",
        "• Under base commercial assumptions, contribution stays strongly positive",
        "• Biggest drivers are AOV, gross margin, messages/order, and voice share",
        "• Next finance step: monthly KPI pack vs this planning model",
    ]:
        story.append(Paragraph(b, styles["bullet"]))

    story.append(Spacer(1, 16))
    story.append(
        Paragraph(
            "Prepared by Rohini Patil — AI Architect · Document version 1.0 · 30 July 2026 · Freshline WhatsApp AI planning pack",
            styles["small"],
        )
    )
    doc.build(story)


def build_architecture_pdf(path: Path):
    styles = pdf_styles()
    doc = SimpleDocTemplate(
        str(path),
        pagesize=A4,
        leftMargin=18 * mm,
        rightMargin=18 * mm,
        topMargin=16 * mm,
        bottomMargin=16 * mm,
    )
    story = []
    story.append(Paragraph("Freshline WhatsApp AI Ordering System", styles["title"]))
    story.append(Paragraph("Architecture Design Document — Founder Brief", styles["subtitle"]))
    story.append(Paragraph("Rohini Patil — AI Architect", styles["subtitle"]))
    story.append(
        Paragraph(
            "Reflects the <b>live production architecture</b> as of 30 July 2026 (UAE North).",
            styles["body"],
        )
    )

    story.append(Paragraph("1. Executive summary", styles["h1"]))
    story.append(
        Paragraph(
            "Chefs place orders on WhatsApp by text or voice. Freshline’s AI understands "
            "intent, matches the live catalog, builds a cart, completes checkout, saves the "
            "order with UAE VAT totals, shows it in the ops dashboard, and stores invoice "
            "JSON asynchronously in Blob Storage.",
            styles["body"],
        )
    )
    story.append(
        Paragraph(
            "<b>Design principle:</b> chef confirmation is never blocked by background sync.",
            styles["body"],
        )
    )

    story.append(Paragraph("2. System context", styles["h1"]))
    story.append(
        Paragraph(
            "Chef → WhatsApp → Twilio → FastAPI backend (Azure Container Apps) → "
            "Azure OpenAI + Postgres → Ops Dashboard · Azure Functions → Blob invoices",
            styles["body"],
        )
    )

    story.append(Paragraph("3. Live components", styles["h1"]))
    comps = [
        ["Layer", "Technology", "Role"],
        ["Messaging", "Twilio WhatsApp", "Inbound / outbound chef messages"],
        ["Backend", "FastAPI on Container Apps", "Webhook + agents + order logic"],
        ["AI", "GPT-5.1 + Whisper", "Intent + voice transcription"],
        ["Database", "Azure Postgres", "Catalog, carts, orders, messages"],
        ["Functions", "Azure Functions", "Post-confirm invoice sync"],
        ["Storage", "Blob Storage", "Invoice JSON artifacts"],
        ["Ops UI", "Next.js dashboard", "Orders, chats, catalog upload"],
    ]
    story.append(styled_table(comps, [70, 130, 220]))
    story.append(Spacer(1, 8))

    story.append(Paragraph("4. Order journey", styles["h1"]))
    for b in [
        "• Text / voice in → understand intent → match SKU → update cart",
        "• CONFIRM → address → delivery slot → payment → persist order",
        "• Clear draft state → async order-sync → WhatsApp confirmation reply",
    ]:
        story.append(Paragraph(b, styles["bullet"]))

    story.append(PageBreak())
    story.append(Paragraph("5. Dashboard features", styles["h1"]))
    for b in [
        "• Login (email + password) with session protection",
        "• Orders list + status filters",
        "• Order detail with VAT totals and fulfillment status updates",
        "• Conversations list + full WhatsApp thread history",
        "• Settings: Excel catalog upload updates live SKUs/prices immediately",
    ]:
        story.append(Paragraph(b, styles["bullet"]))

    story.append(Paragraph("6. Live vs next phase", styles["h1"]))
    status = [
        ["Area", "Status"],
        ["Text + voice ordering", "Live"],
        ["Catalog matching + cart/checkout", "Live"],
        ["Ops dashboard + catalog upload", "Live"],
        ["Async invoice JSON sync", "Live"],
        ["Native WhatsApp list pickers", "Next"],
        ["PDF invoices", "Next"],
        ["Rich customer profiles / RBAC", "Next"],
        ["Address / slot Azure Functions", "Next"],
    ]
    story.append(styled_table(status, [260, 100]))
    story.append(Spacer(1, 10))

    story.append(Paragraph("7. Founder narrative", styles["h1"]))
    story.append(
        Paragraph(
            "Freshline now has a production WhatsApp ordering brain: chefs can speak or type "
            "an order, the system understands it against the live catalog, walks them through "
            "address/delivery/payment, saves the order, and shows it to staff in a protected "
            "ops dashboard. Background invoice sync keeps confirmation fast. Catalog prices "
            "update via Excel upload and apply immediately.",
            styles["body"],
        )
    )

    story.append(Spacer(1, 16))
    story.append(
        Paragraph(
            "Prepared by Rohini Patil — AI Architect · Document version 1.0 · 30 July 2026 · See also docs/architecture/founder-architecture-design.md",
            styles["small"],
        )
    )
    doc.build(story)


def _set_run(run, *, size=18, bold=False, color=(28, 25, 23)):
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = RGBColor(*color)
    run.font.name = "Calibri"


def add_title_slide(prs, title, subtitle, author="Rohini Patil — AI Architect"):
    slide = prs.slides.add_slide(prs.slide_layouts[6])  # blank
    box = slide.shapes.add_textbox(Inches(0.7), Inches(2.0), Inches(8.6), Inches(1.2))
    tf = box.text_frame
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    run = p.add_run()
    run.text = title
    _set_run(run, size=32, bold=True)

    box2 = slide.shapes.add_textbox(Inches(0.7), Inches(3.3), Inches(8.6), Inches(0.6))
    tf2 = box2.text_frame
    p2 = tf2.paragraphs[0]
    p2.alignment = PP_ALIGN.CENTER
    run2 = p2.add_run()
    run2.text = subtitle
    _set_run(run2, size=16, color=(87, 83, 78))

    box3 = slide.shapes.add_textbox(Inches(0.7), Inches(4.1), Inches(8.6), Inches(0.5))
    tf3 = box3.text_frame
    p3 = tf3.paragraphs[0]
    p3.alignment = PP_ALIGN.CENTER
    run3 = p3.add_run()
    run3.text = author
    _set_run(run3, size=14, bold=True, color=(61, 154, 99))


def add_bullets_slide(prs, title, bullets):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    title_box = slide.shapes.add_textbox(Inches(0.6), Inches(0.35), Inches(8.8), Inches(0.7))
    tp = title_box.text_frame.paragraphs[0]
    tr = tp.add_run()
    tr.text = title
    _set_run(tr, size=26, bold=True)

    body = slide.shapes.add_textbox(Inches(0.7), Inches(1.2), Inches(8.6), Inches(5.5))
    tf = body.text_frame
    tf.word_wrap = True
    for i, bullet in enumerate(bullets):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.level = 0
        p.space_after = Pt(10)
        run = p.add_run()
        run.text = f"•  {bullet}"
        _set_run(run, size=18)


def add_table_slide(prs, title, headers, rows):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    title_box = slide.shapes.add_textbox(Inches(0.6), Inches(0.3), Inches(8.8), Inches(0.6))
    tr = title_box.text_frame.paragraphs[0].add_run()
    tr.text = title
    _set_run(tr, size=24, bold=True)

    cols = len(headers)
    table_shape = slide.shapes.add_table(
        rows=len(rows) + 1,
        cols=cols,
        left=Inches(0.4),
        top=Inches(1.1),
        width=Inches(9.2),
        height=Inches(0.4 * (len(rows) + 1)),
    ).table

    for c, h in enumerate(headers):
        cell = table_shape.cell(0, c)
        cell.text = h
        for p in cell.text_frame.paragraphs:
            for run in p.runs:
                _set_run(run, size=11, bold=True, color=(255, 255, 255))
        cell.fill.solid()
        cell.fill.fore_color.rgb = RGBColor(28, 25, 23)

    for r, row in enumerate(rows, start=1):
        for c, val in enumerate(row):
            cell = table_shape.cell(r, c)
            cell.text = str(val)
            for p in cell.text_frame.paragraphs:
                for run in p.runs:
                    _set_run(run, size=11)


def build_cfo_pptx(path: Path):
    prs = Presentation()
    prs.slide_width = Inches(10)
    prs.slide_height = Inches(7.5)

    add_title_slide(
        prs,
        "Freshline Cost & Profitability",
        "CFO briefing · 50% voice-note mix · July 2026",
    )
    add_bullets_slide(
        prs,
        "Scope of the model",
        [
            "Includes: Azure hosting, Postgres, Functions/Blob, Twilio, GPT, Whisper",
            "Excludes: delivery fleet, warehouse labor, payment fees, payroll, marketing",
            "Fixed infra ≈ $85/month",
            "Blended variable cost ≈ $0.022 per message at 50% voice",
        ],
    )
    add_table_slide(
        prs,
        "Monthly platform cost by volume",
        ["Messages", "Fixed", "Variable", "Total", "$/msg"],
        [
            ["1,000", "$85", "$22", "$107", "$0.107"],
            ["5,000", "$85", "$110", "$195", "$0.039"],
            ["10,000", "$85", "$220", "$305", "$0.031"],
            ["50,000", "$85", "$1,100", "$1,185", "$0.024"],
        ],
    )
    add_table_slide(
        prs,
        "Commercial scenarios",
        ["Scenario", "AOV", "GM%", "Msgs/order", "Contribution", "Breakeven"],
        [
            ["Conservative", "$28", "18%", "10", "$4.82", "18 orders"],
            ["Base", "$34", "22%", "8", "$7.30", "12 orders"],
            ["Upside", "$42", "26%", "6", "$10.79", "8 orders"],
        ],
    )
    add_table_slide(
        prs,
        "Base-case contribution by volume",
        ["Messages", "Orders", "Gross profit", "Platform cost", "Net"],
        [
            ["1,000", "125", "$935", "$107", "$828"],
            ["5,000", "625", "$4,675", "$195", "$4,480"],
            ["10,000", "1,250", "$9,350", "$305", "$9,045"],
            ["50,000", "6,250", "$46,750", "$1,185", "$45,565"],
        ],
    )
    add_bullets_slide(
        prs,
        "CFO takeaways",
        [
            "Platform is not infrastructure-heavy even with 50% voice",
            "Unit cost falls quickly as volume scales",
            "Base-case economics are strongly contribution-positive",
            "Commercial drivers matter more than infra: AOV, margin, msgs/order, voice share",
            "Recommend monthly KPI pack vs this planning model",
        ],
    )
    prs.save(str(path))


def build_architecture_pptx(path: Path):
    prs = Presentation()
    prs.slide_width = Inches(10)
    prs.slide_height = Inches(7.5)

    add_title_slide(
        prs,
        "Freshline Architecture Brief",
        "Founder walkthrough · live production stack · July 2026",
    )
    add_bullets_slide(
        prs,
        "One-sentence architecture",
        [
            "Chefs order on WhatsApp (text or voice)",
            "Twilio delivers messages to the Freshline backend",
            "AI understands intent and matches the live catalog",
            "Checkout captures address, slot, and payment",
            "Order is saved to Postgres; staff see it in the ops dashboard",
            "Invoice JSON syncs asynchronously to Blob Storage",
        ],
    )
    add_table_slide(
        prs,
        "Live components",
        ["Layer", "Technology", "Role"],
        [
            ["Messaging", "Twilio WhatsApp", "Chef channel"],
            ["Backend", "FastAPI / Container Apps", "Agents + webhook"],
            ["AI", "GPT-5.1 + Whisper", "Intent + transcription"],
            ["Database", "Azure Postgres", "System of record"],
            ["Functions", "order-sync / invoice", "Async invoice JSON"],
            ["Dashboard", "Next.js ops desk", "Orders + catalog"],
        ],
    )
    add_bullets_slide(
        prs,
        "Order journey",
        [
            "Text/voice in → intent → catalog match → cart update",
            "CONFIRM → address → delivery slot → payment",
            "Persist order + VAT totals → clear draft cart",
            "Fire-and-forget invoice sync → confirmation reply",
        ],
    )
    add_bullets_slide(
        prs,
        "Dashboard features",
        [
            "Secure staff login",
            "Orders list with status filters and detail pages",
            "Fulfillment status updates (confirmed → delivered)",
            "WhatsApp conversation history",
            "Settings: Excel catalog upload updates live prices/SKUs",
        ],
    )
    add_table_slide(
        prs,
        "Live vs next phase",
        ["Capability", "Status"],
        [
            ["Text + voice ordering", "Live"],
            ["Catalog matching + checkout", "Live"],
            ["Ops dashboard + catalog upload", "Live"],
            ["Async invoice JSON", "Live"],
            ["Native WhatsApp list pickers", "Next"],
            ["PDF invoices / rich profiles / RBAC", "Next"],
        ],
    )
    add_bullets_slide(
        prs,
        "Founder talking points",
        [
            "Chefs stay on WhatsApp — no new app to learn",
            "Staff get a protected ops desk for orders and catalog",
            "Confirmation stays fast because sync is async",
            "Catalog Excel uploads apply immediately to WhatsApp matching",
        ],
    )
    prs.save(str(path))


def write_slide_markdown():
    (OUT / "cfo-cost-profitability-slides.md").write_text(
        """# Freshline CFO Cost & Profitability — Slide Outline

## Slide 1 — Title
Freshline Cost & Profitability  
CFO briefing · 50% voice-note mix · July 2026  
Rohini Patil — AI Architect

## Slide 2 — Scope
- Includes Azure hosting, Postgres, Functions/Blob, Twilio, GPT, Whisper
- Excludes delivery fleet, warehouse labor, payment fees, payroll, marketing
- Fixed infra ≈ $85/month
- Blended variable ≈ $0.022/message at 50% voice

## Slide 3 — Monthly cost by volume
| Messages | Total | $/msg |
|---|---:|---:|
| 1,000 | $107 | $0.107 |
| 5,000 | $195 | $0.039 |
| 10,000 | $305 | $0.031 |
| 50,000 | $1,185 | $0.024 |

## Slide 4 — Commercial scenarios
Conservative / Base / Upside with AOV, margin, contribution, breakeven

## Slide 5 — Base-case contribution
10k messages ≈ 1,250 orders · $9,350 GP · $305 platform · $9,045 net

## Slide 6 — Takeaways
Platform is lean; unit economics improve with scale; commercial drivers dominate
""",
        encoding="utf-8",
    )

    (OUT / "founder-architecture-slides.md").write_text(
        """# Freshline Architecture — Founder Slide Outline

## Slide 1 — Title
Freshline Architecture Brief  
Founder walkthrough · live production · July 2026  
Rohini Patil — AI Architect

## Slide 2 — One-sentence architecture
WhatsApp → Twilio → Backend AI → Postgres → Dashboard · Functions → Blob invoices

## Slide 3 — Live components
Twilio, FastAPI/ACA, GPT-5.1+Whisper, Postgres, Functions, Next.js dashboard

## Slide 4 — Order journey
Understand → match → cart → confirm checkout → persist → async invoice sync

## Slide 5 — Dashboard
Login · Orders · Conversations · Catalog upload in Settings

## Slide 6 — Live vs next
Live ordering + ops desk; next = list pickers, PDF invoices, profiles, RBAC

## Slide 7 — Talking points
Stay on WhatsApp · protected ops desk · fast confirm · instant catalog updates
""",
        encoding="utf-8",
    )


def main():
    write_slide_markdown()
    build_cfo_pdf(OUT / "Freshline-CFO-Cost-Profitability.pdf")
    build_architecture_pdf(OUT / "Freshline-Founder-Architecture.pdf")
    for label, builder, name in [
        ("CFO PPTX", build_cfo_pptx, "Freshline-CFO-Cost-Profitability.pptx"),
        ("Architecture PPTX", build_architecture_pptx, "Freshline-Founder-Architecture.pptx"),
    ]:
        target = OUT / name
        try:
            builder(target)
        except PermissionError:
            alt = OUT / name.replace(".pptx", "-updated.pptx")
            builder(alt)
            print(f"{label}: {name} is locked (probably open). Wrote {alt.name} instead.")
    print("Generated files in", OUT)


if __name__ == "__main__":
    main()
