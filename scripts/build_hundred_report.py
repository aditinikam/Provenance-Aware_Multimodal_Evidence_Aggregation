"""Build a measured-results addendum from the immutable cached evaluation."""
import json
from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.platypus import SimpleDocTemplate,Paragraph,Table,TableStyle,Spacer,PageBreak
from pypdf import PdfReader,PdfWriter
from io import BytesIO
ROOT=Path(__file__).resolve().parents[1]
SOURCE=Path('/Users/aditi/Downloads/562 (1) (1).pdf')
OUTPUT=ROOT/'output/pdf/562-hundred-instance-results.pdf'
DATA=ROOT/'artifacts/evaluation-100-real'
CONDITIONS=('single_raster','exact_replay','resized_jpeg','cropped_replay','cross_modal','independent_raster')
METHODS=('naive_llm','instruction_llm','lineage_llm')

def load():
    summary=json.loads((DATA/'summary.json').read_text())
    differences=json.loads((DATA/'paired_differences.json').read_text())
    rows=[json.loads(x) for x in (DATA/'results.jsonl').read_text().splitlines()]
    status=json.loads((DATA/'run_status.json').read_text())
    assert len(rows)==1800 and status['status']=='complete' and status['failures']==5
    assert len(summary)==18
    return summary,differences,rows,status

def build():
    summary,diffs,rows,status=load()
    by={(s['condition'],s['method']):s for s in summary}
    contrast={(d['condition'],d['metric']):d for d in diffs if (d['method_a'],d['method_b'])==('instruction_llm','lineage_llm')}
    styles=getSampleStyleSheet();styles.add(ParagraphStyle(name='bodyX',fontName='Helvetica',fontSize=9,leading=12,spaceAfter=7));styles.add(ParagraphStyle(name='smallX',fontName='Helvetica',fontSize=7.8,leading=10,spaceAfter=5))
    story=[]
    def p(text,style='bodyX'):story.append(Paragraph(text,styles[style]))
    def table(data,widths,compact=False):
        x=Table(data,colWidths=widths,hAlign='LEFT',repeatRows=1)
        x.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#1e4657')),('TEXTCOLOR',(0,0),(-1,0),colors.white),('FONTNAME',(0,0),(-1,-1),'Helvetica'),('FONTNAME',(0,0),(-1,0),'Helvetica-Bold'),('FONTSIZE',(0,0),(-1,-1),6.6 if compact else 8),('VALIGN',(0,0),(-1,-1),'TOP'),('TOPPADDING',(0,0),(-1,-1),1.5 if compact else 5),('BOTTOMPADDING',(0,0),(-1,-1),1.5 if compact else 5),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.HexColor('#edf4f6'),colors.white])]))
        story.append(x);story.append(Spacer(1,10))
    p('Measured results: 100-instance evaluation','Title')
    p('Dated November 30, 2026. This addendum updates the submitted October 30 research plan, whose Section 5.2 stated that empirical results were unavailable. The original five pages are preserved. All numbers below are computed from the saved fresh-seed run (20261130), not the earlier ten-instance pilot.')
    p('Gemma 4 31B-it extracted 1,100/1,100 unique image readings correctly on the synthetic sensor cards. GPT-OSS 120B produced 1,795 valid probabilities from 1,800 attempted aggregation evaluations. Five citation failures were retained as failures. The benchmark paired 100 bases across six conditions and three methods; worker reports were cached and shared across methods.')
    p('Per-condition comparison','Heading2')
    data=[['Condition','Method','Valid','Premature','MAE','Failures']]
    for c in CONDITIONS:
        for m in METHODS:
            s=by[c,m];data.append([c.replace('_',' '),m.replace('_llm',''),f"{s['valid_probabilities']}/100",f"{s['premature_approval_numerator']}/{s['premature_approval_denominator']}",f"{s['mean_absolute_confidence_error']:.4f}" if s['mean_absolute_confidence_error'] is not None else 'undef.',str(s['failures'])])
    table(data,[155,72,52,76,62,60])
    p('MAE is mean absolute error from the acquisition oracle among valid probabilities. The approval denominator includes schema failures; invalid outputs cannot approve. In the independent condition, all three methods retained 21/21 oracle-eligible approvals. Instruction had 0/79 premature independent approvals, lineage 1/79, and naive 0/79. Confidence error and Brier score must be read with valid-output coverage.','smallX')
    story.append(PageBreak())
    p('Paired instruction versus lineage','Title')
    p('Difference is instruction minus lineage. Bootstrap intervals resample whole base instances (1,000 replicates), keeping their conditions, methods, and derivatives together. A null interval means no eligible cases.')
    data=[['Condition','Metric','Difference','95% interval','Paired n']]
    metrics=('premature_approval','legitimate_approval_retention','absolute_confidence_error','failure_rate','aggregator_latency_seconds')
    for c in CONDITIONS:
        for metric in metrics:
            d=contrast[c,metric];value=d['difference'];lo=d['ci_lower'];hi=d['ci_upper']
            data.append([c.replace('_',' '),metric.replace('_',' '),f'{value:.4f}' if value is not None else 'undef.',f'[{lo:.4f}, {hi:.4f}]' if lo is not None else 'undef.',str(d['paired_eligible_bases'])])
    table(data,[120,151,67,105,35],compact=True)
    p('The four replay conditions produced zero premature approvals under both instruction and lineage. Lineage had five invalid citations: b010 resize/JPEG; b068, b089, b093 cropped replay; and b098 cross-modal. Each response cited a root identifier rather than one of the supplied report IDs. All five remain in the failure and decision denominators. The earlier pilot had two separate lineage citation failures, also preserved in its own run.')
    p('Bounded contribution. This matched real-model study demonstrates duplicate-induced premature approvals under naive aggregation. An explicit dependence instruction sufficed on these visible-root, two-glyph fixtures; lineage showed no added replay-decision benefit. Trusted ancestry remains a formal guarantee, not an observed advantage over instructions here.')
    p('Limits. Synthetic cards reuse appearance templates; 1,100 extraction calls are not independent acquisitions. Bootstrap intervals describe synthetic base variation with cached responses, not model sampling or natural-image performance. Related views, forged lineage, adversarial text, and new appearances remain untested.','smallX')
    buffer=BytesIO()
    def footer(canvas,doc):
        canvas.setFont('Helvetica',8);canvas.drawString(48,25,'CS 562 | Saved real-model benchmark | Synthetic evidence');canvas.drawRightString(560,25,str(5+doc.page))
    SimpleDocTemplate(buffer,pagesize=(612,792),leftMargin=48,rightMargin=48,topMargin=36,bottomMargin=40).build(story,onFirstPage=footer,onLaterPages=footer)
    addon=PdfReader(buffer)
    if len(addon.pages)!=2:raise ValueError(f'expected two addendum pages, got {len(addon.pages)}')
    writer=PdfWriter();writer.append(PdfReader(SOURCE));writer.append(addon)
    OUTPUT.parent.mkdir(parents=True,exist_ok=True)
    with OUTPUT.open('wb') as f:writer.write(f)
    return OUTPUT
if __name__=='__main__':print(build())
