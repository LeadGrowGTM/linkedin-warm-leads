"""
Build editorial setup guide PDF for linkedin-warm-leads.
Uses ReportLab Platypus — no external system dependencies.

Run: python docs/build_setup_guide.py
Output: docs/SETUP-GUIDE.pdf
"""
import os
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    HRFlowable,
    KeepTogether,
    PageBreak,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)

# ---------------------------------------------------------------------------
# PALETTE
# ---------------------------------------------------------------------------
CREAM    = colors.HexColor("#faf9f5")
BLACK    = colors.HexColor("#141413")
ORANGE   = colors.HexColor("#d97757")   # default editorial orange (close to #EB8B4B)
LGRAY    = colors.HexColor("#e8e6dc")   # light warm gray
MGRAY    = colors.HexColor("#b0aea5")   # mid gray

W, H = LETTER  # 8.5 x 11 in
MARGIN = 0.95 * inch

OUT = Path(__file__).parent / "SETUP-GUIDE.pdf"

# ---------------------------------------------------------------------------
# STYLES
# ---------------------------------------------------------------------------
def make_styles():
    s = {}

    s["body"] = ParagraphStyle(
        "body",
        fontName="Times-Roman",
        fontSize=11,
        leading=18,
        textColor=BLACK,
        spaceAfter=9,
    )
    s["body_italic"] = ParagraphStyle(
        "body_italic",
        parent=s["body"],
        fontName="Times-Italic",
    )
    s["h2"] = ParagraphStyle(
        "h2",
        fontName="Helvetica-Bold",
        fontSize=16,
        leading=20,
        textColor=BLACK,
        spaceBefore=22,
        spaceAfter=8,
    )
    s["h3"] = ParagraphStyle(
        "h3",
        fontName="Helvetica-Bold",
        fontSize=12,
        leading=16,
        textColor=BLACK,
        spaceBefore=12,
        spaceAfter=4,
    )
    s["callout_label"] = ParagraphStyle(
        "callout_label",
        fontName="Helvetica-Bold",
        fontSize=8,
        leading=10,
        textColor=ORANGE,
        spaceAfter=4,
    )
    s["callout_body"] = ParagraphStyle(
        "callout_body",
        fontName="Times-Roman",
        fontSize=11,
        leading=17,
        textColor=BLACK,
    )
    s["step_num"] = ParagraphStyle(
        "step_num",
        fontName="Helvetica-Bold",
        fontSize=18,
        leading=22,
        textColor=ORANGE,
        alignment=TA_CENTER,
    )
    s["step_title"] = ParagraphStyle(
        "step_title",
        fontName="Helvetica-Bold",
        fontSize=12,
        leading=16,
        textColor=BLACK,
        spaceAfter=3,
    )
    s["step_body"] = ParagraphStyle(
        "step_body",
        fontName="Times-Roman",
        fontSize=11,
        leading=17,
        textColor=BLACK,
    )
    s["code"] = ParagraphStyle(
        "code",
        fontName="Courier",
        fontSize=9.5,
        leading=14,
        textColor=CREAM,
        spaceAfter=0,
    )
    s["code_label"] = ParagraphStyle(
        "code_label",
        fontName="Helvetica-Bold",
        fontSize=8,
        leading=10,
        textColor=ORANGE,
        spaceAfter=5,
    )
    s["tool_name"] = ParagraphStyle(
        "tool_name",
        fontName="Helvetica-Bold",
        fontSize=12,
        leading=16,
        textColor=BLACK,
        spaceAfter=2,
    )
    s["tool_meta"] = ParagraphStyle(
        "tool_meta",
        fontName="Times-Italic",
        fontSize=10,
        leading=14,
        textColor=ORANGE,
        spaceAfter=3,
    )
    s["tool_desc"] = ParagraphStyle(
        "tool_desc",
        fontName="Times-Roman",
        fontSize=11,
        leading=17,
        textColor=BLACK,
    )
    s["checklist_num"] = ParagraphStyle(
        "checklist_num",
        fontName="Helvetica-Bold",
        fontSize=11,
        leading=16,
        textColor=ORANGE,
        alignment=TA_CENTER,
    )
    s["checklist_body"] = ParagraphStyle(
        "checklist_body",
        fontName="Times-Roman",
        fontSize=11,
        leading=17,
        textColor=BLACK,
    )
    s["footer_text"] = ParagraphStyle(
        "footer_text",
        fontName="Times-Italic",
        fontSize=9,
        leading=12,
        textColor=MGRAY,
        alignment=TA_CENTER,
    )
    s["signoff_text"] = ParagraphStyle(
        "signoff_text",
        fontName="Times-Italic",
        fontSize=12,
        leading=16,
        textColor=BLACK,
        spaceAfter=3,
    )
    s["signoff_name"] = ParagraphStyle(
        "signoff_name",
        fontName="Helvetica-Bold",
        fontSize=16,
        leading=20,
        textColor=BLACK,
    )
    return s


# ---------------------------------------------------------------------------
# COVER PAGE (drawn via canvas in onFirstPage)
# ---------------------------------------------------------------------------
def draw_cover(canvas, doc):
    canvas.saveState()
    # Background
    canvas.setFillColor(CREAM)
    canvas.rect(0, 0, W, H, fill=1, stroke=0)

    # Top rule + wordmark
    canvas.setStrokeColor(BLACK)
    canvas.setLineWidth(0.75)
    y_top_rule = H - MARGIN + 6
    canvas.line(MARGIN, y_top_rule, W - MARGIN, y_top_rule)
    canvas.setFillColor(BLACK)
    canvas.setFont("Helvetica-Bold", 10)
    canvas.drawString(MARGIN, y_top_rule + 8, "LEADGROW")
    canvas.setFont("Times-Italic", 10)
    canvas.setFillColor(BLACK)
    canvas.drawRightString(W - MARGIN, y_top_rule + 8, "Setup Guide  ·  No. 01")

    # Eyebrow
    eyebrow_y = H * 0.60
    canvas.setFont("Times-Italic", 13)
    canvas.setFillColor(ORANGE)
    canvas.drawString(MARGIN, eyebrow_y, "Your competitor's audience is right there.")

    # Title
    canvas.setFont("Helvetica-Bold", 58)
    canvas.setFillColor(BLACK)
    title_y = eyebrow_y - 72
    canvas.drawString(MARGIN, title_y + 36, "LinkedIn")
    canvas.drawString(MARGIN, title_y - 10, "Warm Leads")
    canvas.drawString(MARGIN, title_y - 56, "Playbook")

    # Orange rule bar
    rule_y = title_y - 76
    canvas.setFillColor(ORANGE)
    canvas.rect(MARGIN, rule_y, 0.6 * inch, 3, fill=1, stroke=0)

    # Subtitle
    subtitle_y = rule_y - 24
    canvas.setFont("Times-Roman", 13)
    canvas.setFillColor(BLACK)
    # Wrap manually
    line1 = "Point this tool at any LinkedIn profile. Get a ranked list"
    line2 = "of warm buyers who already engaged. Ship outreach the same day."
    canvas.drawString(MARGIN, subtitle_y, line1)
    canvas.drawString(MARGIN, subtitle_y - 18, line2)

    # Bottom rule + byline
    by_y = MARGIN - 6
    canvas.setStrokeColor(BLACK)
    canvas.setLineWidth(0.75)
    canvas.line(MARGIN, by_y + 20, W - MARGIN, by_y + 20)

    # Three byline columns
    col_w = (W - 2 * MARGIN) / 3
    for i, (label, value) in enumerate([
        ("Written by", "LeadGrow"),
        ("Published", "2026"),
        ("Repo", "github.com/LeadGrowGTM"),
    ]):
        x = MARGIN + i * col_w
        canvas.setFont("Helvetica-Bold", 7)
        canvas.setFillColor(MGRAY)
        canvas.drawString(x, by_y + 6, label.upper())
        canvas.setFont("Times-Roman", 11)
        canvas.setFillColor(BLACK)
        canvas.drawString(x, by_y - 8, value)

    canvas.restoreState()


def draw_page(canvas, doc):
    """Footer for interior pages."""
    canvas.saveState()
    canvas.setFillColor(CREAM)
    canvas.rect(0, 0, W, H, fill=1, stroke=0)
    canvas.setStrokeColor(LGRAY)
    canvas.setLineWidth(0.5)
    canvas.line(MARGIN, 0.75 * inch, W - MARGIN, 0.75 * inch)
    canvas.setFont("Times-Italic", 9)
    canvas.setFillColor(MGRAY)
    canvas.drawCentredString(
        W / 2, 0.55 * inch,
        f"LinkedIn Warm Leads Playbook   •   LeadGrow   •   {doc.page}"
    )
    canvas.restoreState()


# ---------------------------------------------------------------------------
# COMPONENT BUILDERS
# ---------------------------------------------------------------------------
def hr(color=LGRAY, thickness=0.5):
    return HRFlowable(width="100%", thickness=thickness, color=color, spaceAfter=0, spaceBefore=0)


def callout(label, body, styles):
    data = [[
        Paragraph(f"<b>{label.upper()}</b>", styles["callout_label"]),
        "",
    ], [
        Paragraph(body, styles["callout_body"]),
        "",
    ]]
    # Use a single-column table with left orange border simulation
    inner = Table(
        [[Paragraph(f"<font color='#{ORANGE.hexval()[2:]}' name='Helvetica-Bold'><b>{label.upper()}</b></font>", styles["callout_label"])],
         [Paragraph(body, styles["callout_body"])]],
        colWidths=[W - 2 * MARGIN - 0.18 * inch],
    )
    inner.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), LGRAY),
        ("TOPPADDING", (0, 0), (-1, -1), 10),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
        ("LEFTPADDING", (0, 0), (-1, -1), 14),
        ("RIGHTPADDING", (0, 0), (-1, -1), 14),
    ]))
    # Wrap with orange left bar
    outer = Table(
        [["", inner]],
        colWidths=[0.12 * inch, W - 2 * MARGIN - 0.12 * inch],
        rowHeights=None,
    )
    outer.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), ORANGE),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    return KeepTogether([Spacer(1, 10), outer, Spacer(1, 10)])


def step_row(num, title, body, styles):
    num_cell = Paragraph(str(num), styles["step_num"])
    content = [
        Paragraph(title, styles["step_title"]),
        Paragraph(body, styles["step_body"]),
    ]
    content_cell = Table(
        [[p] for p in content],
        colWidths=[W - 2 * MARGIN - 0.6 * inch],
    )
    content_cell.setStyle(TableStyle([
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
    ]))
    row = Table(
        [[num_cell, content_cell]],
        colWidths=[0.5 * inch, W - 2 * MARGIN - 0.5 * inch],
    )
    row.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 10),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
        ("LINEBELOW", (0, 0), (-1, -1), 0.5, LGRAY),
    ]))
    return KeepTogether([row])


def code_block(label, lines, styles):
    label_p = Paragraph(label.upper(), styles["code_label"])
    code_paras = [Paragraph(line.replace(" ", "&nbsp;").replace("<", "&lt;").replace(">", "&gt;"), styles["code"])
                  for line in lines]
    inner = Table(
        [[p] for p in code_paras],
        colWidths=[W - 2 * MARGIN - 0.3 * inch],
    )
    inner.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), BLACK),
        ("LEFTPADDING", (0, 0), (-1, -1), 12),
        ("RIGHTPADDING", (0, 0), (-1, -1), 12),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    # First row has extra top padding
    inner.setStyle(TableStyle([
        ("TOPPADDING", (0, 0), (0, 0), 10),
        ("BOTTOMPADDING", (0, -1), (0, -1), 10),
    ]))
    outer = Table(
        [["", inner]],
        colWidths=[0.12 * inch, W - 2 * MARGIN - 0.12 * inch],
    )
    outer.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), ORANGE),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    return KeepTogether([Spacer(1, 8), label_p, outer, Spacer(1, 12)])


def tool_row(name, meta, desc, styles):
    rows = [
        [Paragraph(name, styles["tool_name"])],
        [Paragraph(meta, styles["tool_meta"])],
        [Paragraph(desc, styles["tool_desc"])],
    ]
    t = Table(rows, colWidths=[W - 2 * MARGIN])
    t.setStyle(TableStyle([
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (0, 0), (0, 0), 10),
        ("BOTTOMPADDING", (0, -1), (0, -1), 10),
        ("LINEABOVE", (0, 0), (-1, 0), 0.5, LGRAY),
    ]))
    return t


def checklist_row(num, text, styles, last=False):
    num_p = Paragraph(f"{num:02d}", styles["checklist_num"])
    body_p = Paragraph(text, styles["checklist_body"])
    row = Table(
        [[num_p, body_p]],
        colWidths=[0.45 * inch, W - 2 * MARGIN - 0.45 * inch],
    )
    style = [
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ("LINEABOVE", (0, 0), (-1, 0), 0.5, LGRAY),
    ]
    if last:
        style.append(("LINEBELOW", (0, 0), (-1, -1), 0.5, LGRAY))
    row.setStyle(TableStyle(style))
    return row


# ---------------------------------------------------------------------------
# BUILD
# ---------------------------------------------------------------------------
def build():
    styles = make_styles()

    # ---- Document ----
    doc = BaseDocTemplate(
        str(OUT),
        pagesize=LETTER,
        leftMargin=MARGIN,
        rightMargin=MARGIN,
        topMargin=MARGIN,
        bottomMargin=MARGIN,
    )

    cover_frame = Frame(0, 0, W, H, leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    content_frame = Frame(MARGIN, MARGIN, W - 2 * MARGIN, H - 2 * MARGIN)

    doc.addPageTemplates([
        PageTemplate(id="Cover", frames=[cover_frame], onPage=draw_cover),
        PageTemplate(id="Interior", frames=[content_frame], onPage=draw_page),
    ])

    story = []

    # ---- COVER (blank — drawn by draw_cover) ----
    story.append(PageBreak())  # advances past cover to Interior

    # ---- SECTION 1: The Play ----
    story.append(Paragraph("The Play", styles["h2"]))
    story.append(Paragraph(
        "Every time a competitor founder, industry influencer, or adjacent thought leader "
        "posts on LinkedIn, their buyers engage. They like. They comment. They reveal intent. "
        "This tool harvests every one of those engagers, scores them against your ICP using "
        "GPT, and hands you a ranked CSV of warm buyers who are already in the market "
        "before you have written a single message. One run costs $2-5 and takes under five minutes.",
        styles["body"]
    ))
    story.append(callout(
        "Core insight",
        "Engagement on a competitor's post is a buying signal. "
        "The person already knows the space, feels the pain, and is actively paying attention. "
        "You are not interrupting a cold stranger. You are reaching out to someone who just raised their hand.",
        styles,
    ))

    # ---- SECTION 2: Prerequisites + Cost ----
    story.append(Paragraph("Prerequisites and Cost", styles["h2"]))
    story.append(Paragraph("<b>Required:</b>", styles["body"]))
    story.append(Paragraph(
        "Python 3.11 or later, an Apify account (free tier works), and an OpenAI API key.",
        styles["body"]
    ))
    story.append(Paragraph("<b>Optional (for email + outreach push):</b>", styles["body"]))
    story.append(Paragraph(
        "Firecrawl (auto-derive your ICP from your website), LeadMagic (find and verify work emails), "
        "HeyReach (push to LinkedIn sequences), Instantly (push to email sequences).",
        styles["body"]
    ))

    # Cost table
    cost_data = [
        [Paragraph("<b>Step</b>", styles["step_title"]), Paragraph("<b>Cost</b>", styles["step_title"])],
        [Paragraph("Harvest posts + engagers (Apify)", styles["body"]),
         Paragraph("~$0.00175/item. 8 posts x 200 engagers ~ $2-4 per run", styles["body"])],
        [Paragraph("Ranking (OpenAI gpt-4.1-mini)", styles["body"]),
         Paragraph("~$0.40/M input + $1.60/M output. Negligible per run.", styles["body"])],
        [Paragraph("Email find (LeadMagic)", styles["body"]),
         Paragraph("Per-credit. Check your plan.", styles["body"])],
        [Paragraph("Company enrich (--enrich flag)", styles["body"]),
         Paragraph("Additional per-item Apify cost. Optional.", styles["body"])],
    ]
    cost_table = Table(cost_data, colWidths=[3.5 * inch, W - 2 * MARGIN - 3.5 * inch])
    cost_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), LGRAY),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [CREAM, LGRAY]),
        ("GRID", (0, 0), (-1, -1), 0.5, MGRAY),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    story.append(Spacer(1, 8))
    story.append(cost_table)
    story.append(Spacer(1, 8))

    # ---- SECTION 3: Apify Setup ----
    story.append(Paragraph("Apify CLI Setup", styles["h2"]))
    story.append(Paragraph(
        "The harvest step runs the <b>harvestapi/linkedin-profile-posts</b> actor on Apify. "
        "You need an API token. Two options:",
        styles["body"]
    ))
    story.append(step_row(1, "Install the Apify CLI",
        "Run the install command below. Node.js 18+ required.",
        styles))
    story.append(code_block("TERMINAL", [
        "npm install -g apify-cli",
        "apify login",
    ], styles))
    story.append(step_row(2, "Or skip the CLI entirely",
        "Go to console.apify.com/account/integrations, copy your Personal API Token, "
        "and paste it into .env as APIFY_TOKEN. The CLI is optional.",
        styles))
    story.append(step_row(3, "Verify the token works",
        "The harvest step prints a clear error at runtime if the token is missing or invalid. "
        "You will see it before any credits are spent.",
        styles))

    # ---- SECTION 3.5: Two Ways to Run This ----
    story.append(Paragraph("Two Ways to Run This", styles["h2"]))
    story.append(Paragraph(
        "Same Apify-led engine, two operating modes. Pick the one that fits how you work. "
        "Both pull from the same source: the people already engaging your competitors in public.",
        styles["body"]
    ))
    story.append(Paragraph("<b>Path A - Human-led.</b>", styles["body"]))
    story.append(Paragraph(
        "You drive. Load up the competitor and influencer profiles you care about, then chain the "
        "steps yourself: harvest the engagers, score them against your ICP, enrich the emails, push "
        "to your sequencer. Full control, run it whenever you want. This is the 4-Step Manual Play "
        "in Section 5.",
        styles["body"]
    ))
    story.append(Paragraph("<b>Path B - Claude Code, on a weekly cadence.</b>", styles["body"]))
    story.append(Paragraph(
        "Hands off. The repo ships a Claude Code command at <b>.claude/commands/weekly-sweep.md</b>. "
        "Drop your target profiles into <b>targets.txt</b>, one per line, then run the command once a "
        "week. Claude works the whole list, skips anyone you have already seen, and hands you a fresh "
        "ranked CSV of new engagers every cycle.",
        styles["body"]
    ))
    story.append(code_block("CLAUDE CODE", [
        "/weekly-sweep        # reads targets.txt, runs the pipeline per profile, dedupes",
    ], styles))
    story.append(callout(
        "Either is good",
        "Path A if you want to learn the motion and stay close to the data. "
        "Path B once you trust it and want it running without you. "
        "Most people start with A and graduate to B.",
        styles,
    ))

    # ---- SECTION 4: Running from Claude Code ----
    story.append(Paragraph("Running It from Claude Code", styles["h2"]))
    story.append(Paragraph(
        "The repo ships a CLAUDE.md that turns Claude Code into an interactive orchestrator. "
        "Open the repo folder in Claude Code and it walks you through every step in order, "
        "confirming before it moves on. Here is the full manual sequence if you prefer the terminal:",
        styles["body"]
    ))
    story.append(code_block("SETUP COMMANDS", [
        "git clone https://github.com/LeadGrowGTM/linkedin-warm-leads",
        "cd linkedin-warm-leads",
        "pip install -r requirements.txt",
        "cp .env.example .env   # then add your keys",
    ], styles))
    story.append(Paragraph(
        "Build your ICP interactively. The setup script asks eight questions (titles, industries, "
        "company size, geos, buying triggers, disqualifiers). If your OpenAI key is set, it offers "
        "to clean and summarise your answers with gpt-4.1-mini before writing icp.yaml.",
        styles["body"]
    ))
    story.append(code_block("BUILD ICP", ["python setup_icp.py"], styles))
    story.append(Paragraph(
        "Then run the full pipeline. Replace the profile URL with your target and choose a short slug "
        "for the output folder.",
        styles["body"]
    ))
    story.append(code_block("RUN PIPELINE", [
        "python run.py \\",
        "  --profile https://www.linkedin.com/in/target-founder \\",
        "  --slug founder-run-1 \\",
        "  --icp icp.yaml",
    ], styles))
    story.append(Paragraph(
        "The run takes 2-5 minutes. It polls Apify every 8 seconds until the actor finishes, "
        "then scores every engager and writes <b>output/founder-run-1/ranked_engagers.csv</b>.",
        styles["body"]
    ))

    # Flag table
    flag_data = [
        [Paragraph("<b>Flag</b>", styles["step_title"]),
         Paragraph("<b>Default</b>", styles["step_title"]),
         Paragraph("<b>What it does</b>", styles["step_title"])],
        [Paragraph("--profile", styles["body"]), Paragraph("required", styles["body"]),
         Paragraph("LinkedIn profile URL to harvest", styles["body"])],
        [Paragraph("--slug", styles["body"]), Paragraph("required", styles["body"]),
         Paragraph("Short name for this run (becomes the output folder)", styles["body"])],
        [Paragraph("--icp", styles["body"]), Paragraph("-", styles["body"]),
         Paragraph("Path to your icp.yaml. Mutually exclusive with --domain.", styles["body"])],
        [Paragraph("--domain", styles["body"]), Paragraph("-", styles["body"]),
         Paragraph("Auto-derive ICP from your website via Firecrawl + OpenAI.", styles["body"])],
        [Paragraph("--max-reactions", styles["body"]), Paragraph("100", styles["body"]),
         Paragraph("Max reactions per post. Increase for deeper pools (costs more).", styles["body"])],
        [Paragraph("--max-comments", styles["body"]), Paragraph("50", styles["body"]),
         Paragraph("Max comments per post.", styles["body"])],
        [Paragraph("--posted-limit", styles["body"]), Paragraph("month", styles["body"]),
         Paragraph("Time window: 24h, week, or month.", styles["body"])],
        [Paragraph("--enrich", styles["body"]), Paragraph("off", styles["body"]),
         Paragraph("Also pull company-level data on top engagers (extra Apify credits).", styles["body"])],
    ]
    col1 = 1.4 * inch
    col2 = 0.9 * inch
    col3 = W - 2 * MARGIN - col1 - col2
    flag_table = Table(flag_data, colWidths=[col1, col2, col3])
    flag_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), LGRAY),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [CREAM, LGRAY]),
        ("GRID", (0, 0), (-1, -1), 0.5, MGRAY),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    story.append(Spacer(1, 8))
    story.append(flag_table)

    # ---- SECTION 5: The 4-Step Manual Play ----
    story.append(Paragraph("The 4-Step Manual Play", styles["h2"]))
    story.append(Paragraph(
        "This is the repeatable motion. Run it once to learn it, then automate it on a schedule (Section 7).",
        styles["body"]
    ))
    story.append(step_row(1, "Pull engagers",
        "Point run.py at a competitor founder or influencer whose audience overlaps with your buyers. "
        "The harvest step pulls every liker and commenter from their last month of posts via Apify.",
        styles))
    story.append(step_row(2, "Qualify to your ICP",
        "The rank step scores every engager 1-5 on ICP fit and tags intent as high, medium, or low "
        "based on their comment text (or reaction weight if no comment). "
        "Open output/<slug>/ranked_engagers.csv and work from the top.",
        styles))
    story.append(step_row(3, "Reach out on assumed knowledge",
        "You know what they engaged with. You know their company and title. "
        "Your opener references the content they interacted with. "
        "This is not cold outreach. It is a warm intro from someone watching the same conversation.",
        styles))
    story.append(step_row(4, "Run on a cadence",
        "One run is a snapshot. The leverage is watching 5-10 profiles weekly and "
        "catching new engagers before your competitors do. Section 7 covers the automated version.",
        styles))

    # ---- SECTION 6: Email Enrichment + Push ----
    story.append(Paragraph("Email Enrichment and Push", styles["h2"]))
    story.append(Paragraph(
        "Once you have a ranked CSV, two optional steps get contacts into your sequences.",
        styles["body"]
    ))
    story.append(Paragraph("<b>Find and verify work emails (LeadMagic):</b>", styles["body"]))
    story.append(code_block("EMAIL ENRICH", [
        "python src/email_enrich.py \\",
        "  --input output/founder-run-1/ranked_engagers.csv \\",
        "  --output output/founder-run-1/enriched.csv",
    ], styles))
    story.append(Paragraph(
        "Adds email, email_status, sendable, and email_provider columns. "
        "Only rows where <b>sendable=true</b> have verified deliverable addresses. "
        "Requires LEADMAGIC_API_KEY in .env.",
        styles["body"]
    ))
    story.append(Paragraph("<b>Push to HeyReach (LinkedIn):</b>", styles["body"]))
    story.append(code_block("PUSH TO HEYREACH", [
        "python src/push.py \\",
        "  --input output/founder-run-1/enriched.csv \\",
        "  --to heyreach \\",
        "  --list-id YOUR_LIST_ID",
    ], styles))
    story.append(Paragraph("<b>Push to Instantly (email):</b>", styles["body"]))
    story.append(code_block("PUSH TO INSTANTLY", [
        "python src/push.py \\",
        "  --input output/founder-run-1/enriched.csv \\",
        "  --to instantly \\",
        "  --campaign-id YOUR_CAMPAIGN_ID",
    ], styles))
    story.append(Paragraph(
        "Instantly only pushes sendable=true rows by default. "
        "Add --include-unsendable to push everyone with an email address.",
        styles["body"]
    ))

    # ---- SECTION 7: Automated Monitoring ----
    story.append(Paragraph("Automated Monitoring on a Schedule", styles["h2"]))
    story.append(callout(
        "The real leverage",
        "A single run is a snapshot of who engaged this month. "
        "The real edge is watching 5-10 profiles daily, deduplicating so you only see new engagers, "
        "and auto-pushing them into sequences the moment they appear. "
        "That is an always-on sourcing channel that runs without you.",
        styles,
    ))
    story.append(Paragraph(
        "The companion dashboard handles scheduling, deduplication, and a web UI showing engagement "
        "trends over time. Run this tool once to validate the play, then move to the dashboard for "
        "the automated version.",
        styles["body"]
    ))
    story.append(Paragraph("<b>Monitoring dashboard repo:</b>", styles["body"]))
    story.append(Paragraph(
        "github.com/LeadGrowGTM/linkedin-engagements",
        styles["body"]
    ))
    story.append(Paragraph("<b>Live demo:</b>", styles["body"]))
    story.append(Paragraph(
        "leadgrow.ai/claude-code/linkedin-monitoring",
        styles["body"]
    ))

    # ---- SECTION 8: Adjacent Plays ----
    story.append(Paragraph("Adjacent Plays", styles["h2"]))
    story.append(Paragraph(
        "Two other signal sources that complement this tool:",
        styles["body"]
    ))

    story.append(tool_row(
        "Method 1: Followers via followingg.co (no-code)",
        "followingg.co",
        "The no-code on-ramp. Export the full follower list for any LinkedIn profile without "
        "touching the terminal. Useful when you want audience breadth rather than post-specific "
        "engagement, or when you just want a list to feed in fast. Run the export, then drop the "
        "CSV into the ICP scoring in this repo to rank it by fit.",
        styles,
    ))
    story.append(tool_row(
        "Method 2: Job-Posting Tech Stack via Clay",
        "clay.com",
        "Pull active job postings for target companies and extract the tech stack from "
        "the requirements section. A company hiring a Salesforce admin is not the same buyer "
        "as one hiring a HubSpot admin. Use Clay to filter by stack, then feed the matching "
        "companies into your outreach.",
        styles,
    ))
    story.append(HRFlowable(width="100%", thickness=0.5, color=LGRAY, spaceAfter=0, spaceBefore=8))

    # ---- SECTION 9: Quick-Start Checklist ----
    story.append(Paragraph("Quick-Start Checklist", styles["h2"]))
    items = [
        "Create an Apify account and grab your API token from console.apify.com/account/integrations.",
        "Clone the repo, pip install -r requirements.txt, and copy .env.example to .env.",
        "Run python setup_icp.py and answer the 8 questions about who you sell to.",
        "Pick a target: a competitor founder or influencer whose audience matches your ICP.",
        "Run python run.py --profile <url> --slug run-1 --icp icp.yaml and wait 2-5 minutes.",
        "Open output/run-1/ranked_engagers.csv. Work the top 20 rows.",
        "Run email_enrich.py if you need emails, then push.py to load into your sequencer.",
        "Schedule daily monitoring via github.com/LeadGrowGTM/linkedin-engagements.",
    ]
    for i, item in enumerate(items, 1):
        story.append(checklist_row(i, item, styles, last=(i == len(items))))

    # ---- TOOLS SUMMARY ----
    story.append(Paragraph("Tools at a Glance", styles["h2"]))
    tools = [
        ("Apify", "apify.com  -  from $5/mo or pay-as-you-go",
         "Runs the LinkedIn scraper actor that harvests posts and engagers. "
         "Free tier is enough for early runs."),
        ("OpenAI", "platform.openai.com  -  pay-as-you-go",
         "Powers ICP derivation (gpt-4.1-mini) and the scoring step. "
         "Cost per run is negligible."),
        ("Firecrawl", "firecrawl.dev  -  optional",
         "Scrapes your website so the tool can auto-derive your ICP. "
         "Skip it if you prefer to build icp.yaml manually via setup_icp.py."),
        ("LeadMagic", "leadmagic.io  -  per-credit",
         "Finds and verifies work emails for ranked engagers. "
         "Only needed if you want email outreach."),
        ("HeyReach", "heyreach.io  -  optional",
         "LinkedIn sequencer. The push step loads contacts directly into a HeyReach list."),
        ("Instantly", "instantly.ai  -  optional",
         "Email sequencer. Receives sendable contacts from push.py."),
    ]
    for name, meta, desc in tools:
        story.append(tool_row(name, meta, desc, styles))

    # ---- TROUBLESHOOTING ----
    story.append(Paragraph("Troubleshooting", styles["h2"]))
    trouble = [
        ("No engagers found",
         "The actor ran but returned 0 reactions or comments. "
         "The profile likely has privacy settings that block reaction scraping. "
         "Try a different target or check the raw dataset in your Apify console."),
        ("Rate limit / TIMED-OUT",
         "The Apify actor timed out. Reduce --max-reactions and --max-comments, "
         "or narrow the window with --posted-limit week."),
        ("Missing key errors",
         "Every required key is validated at runtime with a clear message. "
         "Check your .env. Keys needed per step: APIFY_TOKEN (harvest), "
         "OPENAI_API_KEY (ICP + rank), FIRECRAWL_API_KEY (--domain mode), "
         "LEADMAGIC_API_KEY (email_enrich), HEYREACH_API_KEY or INSTANTLY_API_KEY (push)."),
        ("recipient_icp.json not found",
         "Run with --icp or --domain. The ICP step writes this file before rank runs."),
        ("icp.yaml keys wrong",
         "The file must contain: titles, industries, company_size, geos, summary. "
         "Run python setup_icp.py to rebuild it interactively."),
    ]
    for title, body in trouble:
        story.append(KeepTogether([
            Paragraph(title, styles["h3"]),
            Paragraph(body, styles["body"]),
        ]))

    # ---- ICP YAML SCHEMA ----
    story.append(Paragraph("ICP YAML Schema", styles["h2"]))
    story.append(Paragraph(
        "The icp.yaml file is what the rank step uses to score every engager. "
        "Here is the full schema with example values:",
        styles["body"]
    ))
    story.append(code_block("ICP.YAML EXAMPLE", [
        "titles:",
        "  - VP of Sales",
        "  - Head of Revenue Operations",
        "  - Chief Revenue Officer",
        "industries:",
        "  - B2B SaaS",
        "  - Fintech",
        "industries_out:",
        "  - Staffing",
        "  - Recruiting agencies",
        "company_size: 50-500 employees",
        "geos:",
        "  - United States",
        "  - Canada",
        "triggers:",
        "  - Raised Series A or B",
        "  - New VP of Sales hired in last 90 days",
        "disqualifiers:",
        "  - Direct competitors",
        "  - Existing customers",
        "summary: >",
        "  We sell to B2B SaaS revenue leaders at Series A-B companies",
        "  who are building their first repeatable outbound motion.",
    ], styles))
    story.append(Paragraph(
        "All fields are optional except <b>titles</b>, <b>industries</b>, and <b>summary</b>. "
        "The richer the ICP the better the scoring. Spending five minutes on setup_icp.py "
        "before your first run makes a measurable difference in result quality.",
        styles["body"]
    ))

    # ---- OUTPUT COLUMNS ----
    story.append(Paragraph("Output Columns (ranked_engagers.csv)", styles["h2"]))
    story.append(Paragraph(
        "Key columns in the output CSV. Open it sorted by rank ascending.",
        styles["body"]
    ))
    col_data = [
        [Paragraph("<b>Column</b>", styles["step_title"]),
         Paragraph("<b>What it means</b>", styles["step_title"])],
        [Paragraph("rank", styles["body"]),
         Paragraph("Overall rank. 1 = best fit. Work from the top.", styles["body"])],
        [Paragraph("icp_fit", styles["body"]),
         Paragraph("1-5 score. Semantic match to ICP titles and industries.", styles["body"])],
        [Paragraph("intent", styles["body"]),
         Paragraph("high / medium / low. Derived from comment text, or reaction weight if no comment.", styles["body"])],
        [Paragraph("rank_score", styles["body"]),
         Paragraph("Composite score used for ordering. Higher is better.", styles["body"])],
        [Paragraph("comment_excerpt", styles["body"]),
         Paragraph("First 160 chars of their comment, if they left one. "
                   "Use this as context for your opener.", styles["body"])],
        [Paragraph("full_name, headline, location", styles["body"]),
         Paragraph("Basic profile fields pulled from the engagement data.", styles["body"])],
    ]
    col_table = Table(col_data, colWidths=[1.8 * inch, W - 2 * MARGIN - 1.8 * inch])
    col_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), LGRAY),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [CREAM, LGRAY]),
        ("GRID", (0, 0), (-1, -1), 0.5, MGRAY),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    story.append(col_table)

    # ---- SIGNOFF ----
    story.append(Spacer(1, 24))
    story.append(hr(BLACK, 0.75))
    story.append(Spacer(1, 16))
    story.append(Paragraph(
        "Or we run it for you every week.",
        styles["signoff_text"]
    ))
    story.append(Paragraph("leadgrow.ai", styles["signoff_name"]))

    # ---- BUILD ----
    doc.build(story)
    size = OUT.stat().st_size
    print(f"Wrote {OUT}  ({size:,} bytes)")


if __name__ == "__main__":
    build()
