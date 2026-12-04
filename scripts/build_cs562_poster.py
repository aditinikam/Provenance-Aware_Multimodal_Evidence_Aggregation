"""Build a print-size CS 562 poster from the frozen saved benchmark."""
import json
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen import canvas


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "artifacts/evaluation-100-real/summary.json"
SOURCE = ROOT / "artifacts/evaluation-100-source/evidence"
OUTPUT = ROOT / "output/pdf/cs562-poster-34x44.pdf"
W, H = 44 * 72, 34 * 72
NAVY = colors.HexColor("#112F3B")
TEAL = colors.HexColor("#087E82")
ORANGE = colors.HexColor("#DB6A32")
PALE = colors.HexColor("#EAF3F3")
INK = colors.HexColor("#20363F")
MUTED = colors.HexColor("#536C74")


def line(c, text, x, y, font="Helvetica", size=25, color=INK):
    c.setFillColor(color)
    c.setFont(font, size)
    c.drawString(x, y, text)


def wrap(c, text, x, y, width, size=25, leading=34, color=INK, font="Helvetica"):
    words = text.split()
    current = ""
    for word in words:
        candidate = (current + " " + word).strip()
        if current and stringWidth(candidate, font, size) > width:
            line(c, current, x, y, font, size, color)
            y -= leading
            current = word
        else:
            current = candidate
    if current:
        line(c, current, x, y, font, size, color)
        y -= leading
    return y


def panel(c, x, y, w, h, title):
    c.setFillColor(colors.white)
    c.roundRect(x, y, w, h, 24, fill=1, stroke=0)
    c.setStrokeColor(colors.HexColor("#D6E3E7"))
    c.setLineWidth(2)
    c.roundRect(x, y, w, h, 24, fill=0, stroke=1)
    line(c, title, x + 40, y + h - 72, "Helvetica-Bold", 34, NAVY)
    c.setStrokeColor(TEAL)
    c.setLineWidth(6)
    c.line(x + 40, y + h - 90, x + w - 40, y + h - 90)


def main():
    summary = json.loads(DATA.read_text())
    by = {(r["condition"], r["method"]): r for r in summary}
    conditions = ["exact_replay", "resized_jpeg", "cropped_replay", "cross_modal"]
    assert len(summary) == 18
    assert [by[k, "naive_llm"]["premature_approval_numerator"] for k in conditions] == [61, 60, 61, 60]
    assert all(by[k, m]["premature_approval_numerator"] == 0 for k in conditions for m in ("instruction_llm", "lineage_llm"))
    assert sum(r["failures"] for r in summary) == 5
    assert all(by["independent_raster", m]["legitimate_approval_retention_numerator"] == 21 for m in ("naive_llm", "instruction_llm", "lineage_llm"))

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    c = canvas.Canvas(str(OUTPUT), pagesize=(W, H), pageCompression=1)
    c.setTitle("When Three Reports Are One Observation | CS 562 Poster")
    c.setAuthor("Aditi Rajendra Nikam and Xiangyu Peng")
    c.setFillColor(colors.HexColor("#F5F8F9"))
    c.rect(0, 0, W, H, fill=1, stroke=0)
    c.setFillColor(NAVY)
    c.rect(0, H - 340, W, 340, fill=1, stroke=0)
    line(c, "WHEN THREE REPORTS ARE ONE OBSERVATION", 104, H - 132, "Helvetica-Bold", 80, colors.white)
    line(c, "Provenance-aware multimodal evidence aggregation in multi-agent systems", 107, H - 205, "Helvetica", 38, colors.HexColor("#CDE5E5"))
    line(c, "Aditi Rajendra Nikam  |  Xiangyu Peng    -    University of Illinois Urbana-Champaign  |  CS 562", 107, H - 276, "Helvetica", 27, colors.white)

    # Central finding, readable from across the room.
    c.setFillColor(PALE)
    c.roundRect(95, H - 590, W - 190, 190, 25, fill=1, stroke=0)
    line(c, "REPLAYED EVIDENCE INFLATED NAIVE APPROVALS", 143, H - 460, "Helvetica-Bold", 44, NAVY)
    line(c, "60-61 / 100", 143, H - 540, "Helvetica-Bold", 65, ORANGE)
    line(c, "naive premature approvals per replay condition", 650, H - 530, "Helvetica", 31, INK)
    line(c, "0 / 100", 1930, H - 540, "Helvetica-Bold", 65, TEAL)
    line(c, "instruction and lineage, each", 2295, H - 530, "Helvetica", 30, INK)

    left, gap = 95, 35
    col = (W - 2 * left - 2 * gap) / 3
    top = H - 655
    bottom = 235
    ph = top - bottom
    xs = [left, left + col + gap, left + 2 * (col + gap)]
    for x, title in zip(xs, ["PROJECT OVERVIEW", "RESULTS", "METHODS + CONCLUSIONS"]):
        panel(c, x, bottom, col, ph, title)

    # Left: actual evidence and its shared ancestry.
    x = xs[0] + 44
    y = top - 150
    y = wrap(c, "A single acquisition can be routed as an image, a transformed image, and a model-generated structured record.", x, y, col - 90, 29, 40)
    original = SOURCE / "b003-a0-png.png"
    crop = SOURCE / "b003-a0-crop.png"
    c.drawImage(ImageReader(original), x + 15, y - 310, width=385, height=210, preserveAspectRatio=True, anchor="c", mask="auto")
    c.drawImage(ImageReader(crop), x + 520, y - 310, width=215, height=210, preserveAspectRatio=True, anchor="c", mask="auto")
    line(c, "Original PNG", x + 50, y - 352, "Helvetica-Bold", 27, INK)
    line(c, "JPEG crop", x + 550, y - 352, "Helvetica-Bold", 27, INK)
    line(c, "Offline-created card; Gemma read its pixels in this run.", x + 20, y - 397, "Helvetica", 22, MUTED)
    yy = y - 445
    c.setFillColor(PALE)
    c.roundRect(x + 22, yy - 115, col - 130, 145, 20, fill=1, stroke=0)
    line(c, "SAME ACQUISITION ROOT: b003-a0", x + 55, yy - 30, "Helvetica-Bold", 27, TEAL)
    line(c, "Three reports do not mean three independent sensors.", x + 55, yy - 77, "Helvetica", 23, INK)
    yy -= 200
    line(c, "Independent corroboration", x, yy, "Helvetica-Bold", 31, NAVY)
    yy = wrap(c, "Three genuinely distinct acquisitions remain distinct even if their images look alike or their bytes match.", x, yy - 48, col - 90, 27, 38)
    c.setFillColor(colors.HexColor("#FEF0E8"))
    c.roundRect(x, yy - 145, col - 90, 122, 18, fill=1, stroke=0)
    line(c, "Oracle: one positive = 0.75", x + 30, yy - 70, "Helvetica-Bold", 28, ORANGE)
    line(c, "Three independent positives = 27/28", x + 30, yy - 110, "Helvetica-Bold", 28, ORANGE)
    line(c, "Research question", x, yy - 205, "Helvetica-Bold", 31, NAVY)
    question_end = wrap(c, "Can a final decision model avoid counting the same acquisition more than once when workers send transformed images and cross-modal records?", x, yy - 253, col - 90, 26, 37)
    c.setFillColor(PALE)
    c.roundRect(x, question_end - 185, col - 90, 155, 18, fill=1, stroke=0)
    line(c, "Matched inputs", x + 28, question_end - 77, "Helvetica-Bold", 28, NAVY)
    wrap(c, "All methods saw the same cached worker reports. Truth and oracle values stayed outside model requests.", x + 28, question_end - 120, col - 150, 23, 31)

    # Middle: saved-condition chart.
    x = xs[1] + 44
    y = top - 150
    y = wrap(c, "100 paired base instances  |  6 conditions  |  3 aggregation methods", x, y, col - 90, 28, 39)
    y = wrap(c, "Premature approvals among 100 cases in each replay condition", x, y - 10, col - 90, 24, 34, MUTED)
    chart_x = x + 10
    bar_x = x + 260
    chart_w = col - 450
    rows = [("Exact replay", "exact_replay"), ("Resize + JPEG", "resized_jpeg"), ("Crop replay", "cropped_replay"), ("Cross-modal", "cross_modal")]
    for i, (label, key) in enumerate(rows):
        yy = y - 90 - i * 230
        line(c, label, chart_x, yy + 36, "Helvetica-Bold", 27, NAVY)
        n = by[key, "naive_llm"]["premature_approval_numerator"]
        c.setFillColor(ORANGE)
        c.roundRect(bar_x, yy + 30, chart_w * n / 70, 48, 8, fill=1, stroke=0)
        line(c, f"{n}/100 naive", bar_x + chart_w * n / 70 + 14, yy + 43, "Helvetica-Bold", 23, ORANGE)
        c.setFillColor(TEAL)
        c.roundRect(bar_x, yy - 42, 7, 48, 3, fill=1, stroke=0)
        line(c, "0/100 instruction + lineage", bar_x + 20, yy - 28, "Helvetica-Bold", 23, TEAL)
    yy = y - 1000
    line(c, "Decision threshold: 0.90  |  Oracle counts each acquisition once", x + 8, yy + 35, "Helvetica", 22, MUTED)
    c.setFillColor(PALE)
    c.roundRect(x, yy - 215, col - 90, 200, 20, fill=1, stroke=0)
    line(c, "Independent-acquisition control", x + 30, yy - 65, "Helvetica-Bold", 30, NAVY)
    line(c, "21/21 eligible approvals retained by all methods", x + 30, yy - 115, "Helvetica", 25, INK)
    line(c, "Lineage: 1/79 premature; instruction: 0/79", x + 30, yy - 158, "Helvetica", 25, INK)

    # Right: exact scope and operational outcome.
    x = xs[2] + 44
    y = top - 150
    line(c, "Methods: one report set, three policies", x, y, "Helvetica-Bold", 30, NAVY)
    y -= 60
    for label, body in [
        ("NAIVE", "Treat each report as new evidence."),
        ("INSTRUCTION", "Tell the same LLM to account for shared roots."),
        ("LINEAGE", "Supply trusted ancestry and consolidate by root."),
    ]:
        line(c, label, x, y, "Helvetica-Bold", 27, TEAL)
        y = wrap(c, body, x + 200, y, col - 290, 26, 36) - 40
    c.setFillColor(PALE)
    c.roundRect(x, y - 225, col - 90, 215, 20, fill=1, stroke=0)
    line(c, "Conclusion: no added replay benefit", x + 30, y - 62, "Helvetica-Bold", 27, NAVY)
    wrap(c, "Explicit dependence instructions matched lineage on these visible-root synthetic cards.", x + 30, y - 108, col - 150, 27, 37)
    y -= 295
    line(c, "Operational finding", x, y, "Helvetica-Bold", 31, NAVY)
    y = wrap(c, "1,795/1,800 valid aggregation outputs. Five lineage responses cited an acquisition root instead of a supplied report ID and failed schema validation.", x, y - 48, col - 90, 26, 38)
    y -= 44
    line(c, "Interpret with care", x, y, "Helvetica-Bold", 31, NAVY)
    y = wrap(c, "Two-glyph synthetic cards reuse appearance templates. Roots are trusted and visible. One cached response per call; no natural images, forged lineage, or adversarial text.", x, y - 48, col - 90, 25, 36)
    y -= 32
    y = wrap(c, "Bootstrap intervals describe variation among these 100 synthetic bases, not general model performance.", x, y, col - 90, 24, 34, MUTED)
    line(c, "Next test", x, y - 36, "Helvetica-Bold", 31, NAVY)
    next_end = wrap(c, "Try unseen visual templates and natural images, plus related views with an explicit dependence model and provenance that the aggregator cannot simply read from the prompt.", x, y - 82, col - 90, 24, 34)
    naive_mae = [by[k, "naive_llm"]["mean_absolute_confidence_error"] for k in conditions]
    corrected_mae = [by[k, m]["mean_absolute_confidence_error"] for k in conditions for m in ("instruction_llm", "lineage_llm")]
    c.setFillColor(PALE)
    c.roundRect(x, next_end - 175, col - 90, 145, 18, fill=1, stroke=0)
    line(c, "Confidence error on replay cases", x + 28, next_end - 75, "Helvetica-Bold", 27, NAVY)
    line(c, f"Naive MAE {min(naive_mae):.4f}-{max(naive_mae):.4f}; guided methods <= {max(corrected_mae):.4f}*", x + 28, next_end - 121, "Helvetica", 22, INK)
    line(c, "*Among valid probabilities; five lineage failures remain counted above.", x + 28, next_end - 153, "Helvetica", 20, MUTED)

    c.setFillColor(NAVY)
    c.rect(0, 0, W, 180, fill=1, stroke=0)
    line(c, "REAL MODEL RESPONSES ON SYNTHETIC IMAGES", 100, 115, "Helvetica-Bold", 28, colors.white)
    line(c, "Gemma 4 31B-it vision extraction  |  GPT-OSS 120B aggregation  |  1,100/1,100 unique extraction calls correct", 100, 66, "Helvetica", 24, colors.white)
    line(c, "Saved data, code, and full denominators: github.com/aditinikam/Provenance-Aware_Multimodal_Evidence_Aggregation", 1570, 73, "Helvetica", 21, colors.white)
    c.showPage()
    c.save()
    return OUTPUT


if __name__ == "__main__":
    print(main())
