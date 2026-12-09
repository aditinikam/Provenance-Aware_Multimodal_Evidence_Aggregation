"""Render the integrated Markdown final report with a saved-data vector chart."""
import html
import json
import re
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import (
    Flowable, KeepTogether, LongTable, Paragraph, SimpleDocTemplate, Spacer,
    TableStyle,
)


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "docs/final-report.md"
SUMMARY = ROOT / "artifacts/evaluation-100-real/summary.json"
RESULTS = ROOT / "artifacts/evaluation-100-real/results.jsonl"
WORKERS = ROOT / "artifacts/evaluation-100-real/worker_reports.jsonl"
PAIRED = ROOT / "artifacts/evaluation-100-real/paired_differences.json"
CANONICAL = ROOT / "artifacts/canonical-lineage-20261206-complete/analysis.json"
OUTPUT = ROOT / "output/pdf/cs562-final-report.pdf"
NAVY = colors.HexColor("#15333e")
TEAL = colors.HexColor("#087e82")
ORANGE = colors.HexColor("#d76432")


def inline(text):
    text = html.escape(text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"(?<!\*)\*([^*]+)\*", r"<i>\1</i>", text)
    text = re.sub(r"`([^`]+)`", r"<font name='Courier'>\1</font>", text)
    return text.replace("  ", " ")


class ReplayChart(Flowable):
    def __init__(self, summary):
        super().__init__()
        self.width, self.height = 468, 227
        self.by = {(s["condition"], s["method"]): s for s in summary}

    def draw(self):
        c = self.canv
        c.setFillColor(colors.HexColor("#f1f6f7"))
        c.roundRect(0, 0, self.width, self.height, 8, fill=1, stroke=0)
        c.setFont("Helvetica-Bold", 10)
        c.setFillColor(NAVY)
        c.drawString(12, 203, "Premature approvals / 100 oracle-ineligible cases")
        names = [
            ("Exact replay", "exact_replay"),
            ("Resize/JPEG", "resized_jpeg"),
            ("Cropped replay", "cropped_replay"),
            ("Cross-modal", "cross_modal"),
        ]
        for i, (label, key) in enumerate(names):
            y = 162 - 44 * i
            n = self.by[key, "naive_llm"]["premature_approval_numerator"]
            assert n in (60, 61)
            c.setFont("Helvetica", 9)
            c.setFillColor(NAVY)
            c.drawString(12, y + 5, label)
            c.setFillColor(ORANGE)
            c.roundRect(118, y + 5, n * 3.6, 13, 3, fill=1, stroke=0)
            c.setFont("Helvetica-Bold", 8)
            c.drawString(124 + n * 3.6, y + 7, f"{n} naive")
            c.setFillColor(TEAL)
            c.circle(121, y - 9, 3, fill=1, stroke=0)
            c.drawString(132, y - 12, "0 instruction / 0 lineage")
        c.setFillColor(colors.HexColor("#51636a"))
        c.setFont("Helvetica", 7.5)
        c.drawString(12, 8, "Source: saved 100-instance real-model summary; failures remain in decision denominators.")


def validate_source(text, summary):
    by = {(s["condition"], s["method"]): s for s in summary}
    assert len(summary) == 18
    assert all(s["n"] == 100 for s in summary)
    assert sum(s["failures"] for s in summary) == 5
    conditions = ("exact_replay", "resized_jpeg", "cropped_replay", "cross_modal")
    assert [by[c, "naive_llm"]["premature_approval_numerator"] for c in conditions] == [61, 60, 61, 60]
    assert all(by[c, m]["premature_approval_numerator"] == 0 for c in conditions for m in ("instruction_llm", "lineage_llm"))
    assert all(by["independent_raster", m]["legitimate_approval_retention_numerator"] == 21 for m in ("naive_llm", "instruction_llm", "lineage_llm"))
    for name, condition in (("Single raster", "single_raster"), ("Exact replay", "exact_replay"),
                            ("Resize/JPEG", "resized_jpeg"), ("Cropped replay", "cropped_replay"),
                            ("Cross-modal", "cross_modal"), ("Independent raster", "independent_raster")):
        methods = ("naive_llm", "instruction_llm", "lineage_llm")
        expected = (
            f"| {name} | "
            + " | ".join(f"{by[condition, m]['premature_approval_numerator']}/{by[condition, m]['premature_approval_denominator']}" for m in methods)
            + " | " + "/".join(str(by[condition, m]["valid_probabilities"]) for m in methods)
            + " | " + " / ".join(f"{by[condition, m]['mean_absolute_confidence_error']:.4f}" for m in methods)
            + " |"
        )
        assert expected in text, name
    rows = [json.loads(line) for line in RESULTS.read_text().splitlines()]
    worker = {r["evidence_id"]: r for r in (json.loads(line) for line in WORKERS.read_text().splitlines())}
    for base, condition, method in (("b013", "exact_replay", "naive_llm"),
                                    ("b015", "cropped_replay", "naive_llm"),
                                    ("b057", "independent_raster", "lineage_llm")):
        case = next(r for r in rows if (r["base_id"], r["condition"], r["method"]) == (base, condition, method))
        assert all(worker[eid]["observation"] == 0 for eid in case["report_ids"])
        assert case["probability"] == 27/28 and case["approved"]
        assert base in text
    assert next(r for r in rows if (r["base_id"], r["condition"], r["method"]) ==
                ("b057", "independent_raster", "lineage_llm"))["oracle_posterior"] == 1/28
    failures = [(r["base_id"], r["condition"], r["method"]) for r in rows if r["status"].startswith("failure:")]
    assert failures == [("b010", "resized_jpeg", "lineage_llm"), ("b068", "cropped_replay", "lineage_llm"),
                        ("b089", "cropped_replay", "lineage_llm"), ("b093", "cropped_replay", "lineage_llm"),
                        ("b098", "cross_modal", "lineage_llm")]
    assert all(base in text for base, _, _ in failures)
    differences = json.loads(PAIRED.read_text())
    key = {(d["condition"], d["metric"]): d for d in differences if
           (d["method_a"], d["method_b"]) == ("instruction_llm", "lineage_llm")}
    for condition, metric in (("independent_raster", "premature_approval"),
                              ("independent_raster", "absolute_confidence_error"),
                              ("cropped_replay", "aggregator_latency_seconds")):
        assert f"{key[condition, metric]['difference']:+.4f}" in text
    diagnostic = json.loads(CANONICAL.read_text())["summary"]
    by_diagnostic = {r["condition"]: r for r in diagnostic}
    for label, key in (("Three reports, one root", "same_root_3"),
                       ("Six reports, one root", "same_root_6"),
                       ("Three independent roots", "independent_3")):
        row = by_diagnostic[key]
        eligible = (f"{row['legitimate_approval_numerator']}/{row['legitimate_approval_denominator']}"
                    if row["legitimate_approval_denominator"] else "Not applicable")
        expected = (f"| {label} | {row['attempted']} | {row['valid_probabilities']} | "
                    f"{row['premature_approval_numerator']}/{row['premature_approval_denominator']} | {eligible} |")
        assert expected in text, label
    assert sum(r["failures"] + r["abstentions"] for r in diagnostic) == 0


def styles():
    sheet = getSampleStyleSheet()
    sheet.add(ParagraphStyle(name="ReportTitle", parent=sheet["Title"], fontName="Helvetica-Bold",
                             fontSize=18, leading=22, textColor=NAVY, spaceAfter=13))
    sheet.add(ParagraphStyle(name="Authors", parent=sheet["Normal"], fontSize=10, leading=14,
                             alignment=TA_CENTER, spaceAfter=13, textColor=colors.HexColor("#42565e")))
    sheet.add(ParagraphStyle(name="SectionX", parent=sheet["Heading1"], fontSize=12.5, leading=16,
                             textColor=NAVY, spaceBefore=14, spaceAfter=6, keepWithNext=True))
    sheet.add(ParagraphStyle(name="SubsectionX", parent=sheet["Heading2"], fontSize=10.5, leading=14,
                             textColor=TEAL, spaceBefore=10, spaceAfter=5, keepWithNext=True))
    sheet.add(ParagraphStyle(name="BodyX", parent=sheet["BodyText"], fontSize=9, leading=12.5,
                             spaceAfter=6, textColor=colors.HexColor("#202c31")))
    sheet.add(ParagraphStyle(name="CaptionX", parent=sheet["BodyText"], fontSize=8, leading=11,
                             textColor=colors.HexColor("#4b5d64"), spaceAfter=8))
    sheet.add(ParagraphStyle(name="CellX", parent=sheet["Normal"], fontSize=7.2, leading=9.2,
                             textColor=colors.HexColor("#202c31")))
    sheet.add(ParagraphStyle(name="HeaderCellX", parent=sheet["Normal"], fontName="Helvetica-Bold",
                             fontSize=7.1, leading=9, textColor=colors.white))
    return sheet


def make_table(lines, style):
    rows = [[cell.strip() for cell in line.strip("|").split("|")] for line in lines]
    assert len(rows) >= 3 and all(set(c.replace(" ", "")) <= set(":-") for c in rows[1])
    rows.pop(1)
    cols = len(rows[0])
    assert all(len(r) == cols for r in rows)
    if cols == 3:
        widths = [104, 275, 89]
    elif cols == 6:
        widths = [85, 60, 66, 60, 85, 112]
    else:
        widths = [468 / cols] * cols
    data = [[Paragraph(inline(cell), style["HeaderCellX"] if i == 0 else style["CellX"])
             for cell in row] for i, row in enumerate(rows)]
    table = LongTable(data, colWidths=widths, repeatRows=1, hAlign="LEFT")
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.HexColor("#eef4f5"), colors.white]),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6), ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LINEBELOW", (0, 0), (-1, 0), 0.7, TEAL),
    ]))
    return table


def build():
    text = SOURCE.read_text()
    summary = json.loads(SUMMARY.read_text())
    validate_source(text, summary)
    style = styles()
    lines = text.splitlines()
    story = []
    i = 0
    while i < len(lines):
        raw = lines[i].strip()
        if not raw:
            i += 1
            continue
        if raw.startswith("| "):
            group = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                group.append(lines[i].strip())
                i += 1
            table_elements = [make_table(group, style), Spacer(1, 8)]
            story += [KeepTogether(table_elements)] if len(group[0].strip("|").split("|")) == 6 else table_elements
            continue
        if raw == "[FIGURE:replay]":
            story += [Spacer(1, 8), ReplayChart(summary), Spacer(1, 5)]
            i += 1
            continue
        if raw.startswith("# "):
            story.append(Paragraph(inline(raw[2:]), style["ReportTitle"]))
            i += 1
            continue
        if raw.startswith("### "):
            story.append(Paragraph(inline(raw[4:]), style["SubsectionX"]))
            i += 1
            continue
        if raw.startswith("## "):
            story.append(Paragraph(inline(raw[3:]), style["SectionX"]))
            i += 1
            continue
        para = [raw]
        i += 1
        while i < len(lines) and lines[i].strip() and not lines[i].startswith(("#", "|", "[FIGURE:")):
            para.append(lines[i].strip())
            i += 1
        content = " ".join(para)
        kind = "Authors" if "University of Illinois" in content and "CS 562" in content else ("CaptionX" if content.startswith("**Figure 1.") else "BodyX")
        rendered = inline(content)
        if kind == "Authors":
            rendered = rendered.replace("University of Illinois", "<br/>University of Illinois", 1)
        story.append(Paragraph(rendered, style[kind]))

    def footer(c, doc):
        c.setStrokeColor(colors.HexColor("#c9d8dc"))
        c.line(72, 45, 540, 45)
        c.setFont("Helvetica", 7.5)
        c.setFillColor(colors.HexColor("#5b6f76"))
        c.drawString(72, 32, "CS 562 | Completed project report | December 2026")
        c.drawRightString(540, 32, str(doc.page))

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(str(OUTPUT), pagesize=(612, 792), leftMargin=72, rightMargin=72,
                            topMargin=54, bottomMargin=54, title="CS 562 Final Report", author="Aditi Rajendra Nikam and Xiangyu Peng")
    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    return OUTPUT


if __name__ == "__main__":
    print(build())
