"""Append actual Jetstream preliminary results to the original project report."""
import argparse
import io
import json
from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from reportlab.platypus import SimpleDocTemplate,Paragraph,Table,TableStyle,Spacer,PageBreak
from pypdf import PdfReader,PdfWriter

ROOT=Path(__file__).resolve().parents[1]
METHODS=('naive_llm','instruction_llm','lineage_llm')
LABELS={'single_raster':'Single raster','exact_replay':'Exact replay','resized_jpeg':'Resize + JPEG',
        'cropped_replay':'Crop replay','cross_modal':'Model cross-modal record','independent_raster':'Independent acquisitions'}

def build(source,output,run_dir):
    def read(name):return json.loads((run_dir/name).read_text())
    status=read('run_status.json');summary=read('summary.json');extraction=read('extraction_summary.json');diffs=read('paired_differences.json')
    if status['status']!='complete' or status['instances']!=10:raise ValueError('require completed ten-instance pilot')
    rows=[json.loads(x) for x in (run_dir/'results.jsonl').read_text().splitlines()]
    style=getSampleStyleSheet();style.add(ParagraphStyle(name='BodyCustom',fontName='Helvetica',fontSize=8.8,leading=11.3,spaceAfter=5))
    style.add(ParagraphStyle(name='SmallCustom',fontName='Helvetica',fontSize=8,leading=10.5,spaceAfter=6))
    style['Title'].fontSize=21;style['Title'].leading=25;style['Title'].alignment=TA_LEFT
    style['Heading2'].spaceBefore=8;style['Heading2'].spaceAfter=5;style['Heading2'].fontSize=12;style['Heading2'].textColor=colors.HexColor('#18556a')
    story=[]
    def para(text,name='BodyCustom'):story.append(Paragraph(text,style[name]))
    def table(data,widths):
        t=Table(data,colWidths=widths,hAlign='LEFT',repeatRows=1)
        t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#183b4b')),('TEXTCOLOR',(0,0),(-1,0),colors.white),('FONTNAME',(0,0),(-1,0),'Helvetica-Bold'),
            ('FONTSIZE',(0,0),(-1,-1),8.5),('TOPPADDING',(0,0),(-1,-1),3),('BOTTOMPADDING',(0,0),(-1,-1),3),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.HexColor('#eef5f7'),colors.white])]))
        story.append(t);story.append(Spacer(1,6))
    def num(v):return 'undefined' if v is None else f'{v:.4f}'
    def cell(condition,method):return next(s for s in summary if s['condition']==condition and s['method']==method)
    para('Preliminary model results','Title')
    para('NOVEMBER 8, 2026 | Jetstream Gemma vision + GPT-OSS aggregation','SmallCustom')
    para('This addendum updates the prospective October 28 report. The results below are actual model responses on synthetic sensor images. They replace neither the analytical illustration nor the earlier software diagnostics. The unsuccessful Gemini attempt remains a separate historical run.')
    para('1. Protocol and completed coverage','Heading2')
    para('Gemma <b>gemma-4-31b-it</b> read PNG/JPEG images and generated structured records from cropped images. <b>gpt-oss-120b</b> supplied probabilities for naive, instruction-only, and trusted-lineage methods using the same cached worker reports. Ten seed-562 base instances, six paired conditions, prior 0.5, acquisition reliability 0.75, and approval threshold 0.90 were used. No model received fixture readings, hidden states, or oracle outputs.')
    valid=status['valid_outputs'];abstain=sum(r['status'].startswith('abstain:') for r in rows)
    table([['Coverage measure','Observed'],['Initial image capability probe','2/2 correct (one 0 and one 1)'],
           ['Unique extraction calls resolved / attempted',f"{extraction['resolved']}/{extraction['attempted']}"],
           ['Correct extraction / attempted',f"{extraction['correct']}/{extraction['attempted']}"],
           ['Valid aggregation outputs / scheduled',f"{valid}/{status['scheduled_evaluations']}"],
           ['Aggregation failures / abstentions',f"{status['failures']} / {abstain}"]],[315,185])
    para('Extraction-call counts include repeated workers and transformed images; they are not independent sample sizes. The statistical resampling unit is the base instance (n=10). The two-instance stage was inspected before extending the same cache to ten, with no prompt changes. Its invalid citation was retained as a failure.')
    para('2. Mean absolute error against the acquisition oracle','Heading2')
    table([['Condition','Naive','Instruction','Lineage']]+[[label]+[num(cell(c,m)['mean_absolute_confidence_error'])+' ('+str(cell(c,m)['valid_probabilities'])+')' for m in METHODS] for c,label in LABELS.items()],[230,90,90,90])
    para('Cells show mean error (valid n), rounded to four decimals; ten cases were scheduled per cell. The oracle uses unique acquisition values and is never substituted for a model answer. All methods can see trusted root IDs, so the naive model may already reason about dependence. In this pilot, explicit instructions already remove replay inflation; trusted consolidation shows no incremental decision benefit, and has two citation failures plus one probability error on resize/JPEG. These results do not establish that lineage is necessary or generally superior.')
    para('3. Decision outcomes','Heading2')
    table([['Method','Premature approvals*','Independent retention']]+[[m.replace('_llm',''),
        f"{sum(cell(c,m)['premature_approval_numerator'] for c in LABELS)}/{sum(cell(c,m)['premature_approval_denominator'] for c in LABELS)}",
        f"{cell('independent_raster',m)['legitimate_approval_retention_numerator']}/{cell('independent_raster',m)['legitimate_approval_retention_denominator']}"] for m in METHODS],[150,180,170])
    para('*Pooled descriptive method-condition counts; conditions within a base are dependent. Failures remain in eligible decision denominators. Independent retention has very few eligible cases and must not be interpreted as a stable population rate.','SmallCustom')
    story.append(PageBreak())
    para('Uncertainty and limitations','Title')
    para('4. Paired mean-error differences: naive minus lineage','Heading2')
    data=[['Condition','Difference','95% interval','Paired bases']]
    for c,label in LABELS.items():
        d=next(d for d in diffs if d['condition']==c and d['method_a']=='naive_llm' and d['method_b']=='lineage_llm' and d['metric']=='absolute_confidence_error')
        interval='undefined' if d['ci_lower'] is None else f"[{d['ci_lower']:.4f}, {d['ci_upper']:.4f}]"
        data.append([label,num(d['difference']),interval,str(d['paired_eligible_bases'])])
    table(data,[205,80,140,75])
    para('Positive differences favor lineage on error. Intervals use 1000 percentile-bootstrap replicates (seed 2562), resampling complete base instances with all methods, conditions and derivatives together. Probability-based contrasts use paired available outputs; missing pairs are excluded and coverage is shown. Undefined replicates are counted in the exported comparison tables. These exploratory intervals are conditional on cached responses and characterize synthetic-base variability, not fresh model-sampling uncertainty or real-world performance.')
    para('5. Additional diagnostics','Heading2')
    data=[['Method','Mean Brier*','Incorrect approvals*','Valid outputs']]
    for m in METHODS:
        sub=[r for r in rows if r['method']==m];vals=[r['brier'] for r in sub if r['brier'] is not None]
        eligible=[r for r in sub if r['y']==0]
        data.append([m.replace('_llm',''),num(sum(vals)/len(vals) if vals else None),f"{sum(r['approved'] for r in eligible)}/{len(eligible)}",f"{len(vals)}/{len(sub)}"])
    table(data,[140,110,140,110])
    para('*Pooled descriptive summaries across six paired conditions; Brier means have different valid-case coverage and should not be ranked as paired estimates. Complete per-condition confidence inflation, Brier scores, approval errors, retention, valid counts and paired differences are included in the saved JSON/CSV files. Matching errors for an LLM internal grouping are undefined because citations do not reveal that grouping. Trusted preprocessing preserves known acquisition identity by construction.','SmallCustom')
    para('6. Scope, access and interpretation','Heading2')
    para('The benchmark uses two seven-segment glyphs, repeated layouts and trusted provenance. Its development probes reuse benchmark cards, so this is not a held-out confirmation study. Independent acquisition errors are stipulated by the generator; separate root IDs alone do not prove independence in real environments. Structured derivatives can carry extraction errors; unsupported ancestry and conflicting root interpretations abstain.')
    para('The same aggregator and cached reports isolate evidence handling more closely, but consolidated prompts have different lengths and structure. There are no adversarial attacks, real photographs, learned reconciliation, or 100-instance model results. Root-separated perceptual calibration still shares appearance templates with evaluation; that offline baseline has cross-modal limits.')
    para('The authorized CPU-only lab VM called Jetstream remotely. Public service documentation states that community inference is free and consumes no SUs; no paid fallback or model download was used. Provider latency and token usage are recorded per call. This is not an independent audit of the lab account or a claim that remote computation has no resource cost.')
    para('Reproducibility: artifacts/jetstream-pilot contains results, raw calls, summaries, paired differences, model records, provenance, hashes and contact sheets. The frozen configuration is configs/jetstream-vision.json; deployment source hashes and the local Git revision are retained. The first two instances remain available as a separate snapshot.','SmallCustom')
    para('AI usage: Codex assisted with code, tests, remote execution, analysis and this report. References for endpoint names/access and no-SU service policy: docs.jetstream-cloud.org/inference-service/api/ and docs.jetstream-cloud.org/inference-service/overview/ (verified November 8, 2026).','SmallCustom')
    buf=io.BytesIO()
    def footer(canvas,doc):
        canvas.setFont('Helvetica',8);canvas.setFillColor(colors.HexColor('#607080'))
        canvas.drawString(50,26,'CS 562 | Actual model responses on synthetic stimuli | Preliminary n=10')
        canvas.drawRightString(560,26,str(9+doc.page))
    SimpleDocTemplate(buf,pagesize=(612,792),leftMargin=50,rightMargin=50,topMargin=35,bottomMargin=42).build(story,onFirstPage=footer,onLaterPages=footer)
    (ROOT/'tmp/pdfs/jetstream-layout.pdf').write_bytes(buf.getvalue())
    add=PdfReader(buf)
    if len(add.pages)!=2:raise ValueError(f'Unexpected addendum pages: {len(add.pages)}')
    writer=PdfWriter();writer.append(PdfReader(source));writer.append(add)
    output.parent.mkdir(parents=True,exist_ok=True)
    with output.open('wb') as f:writer.write(f)
    print(output)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--source',type=Path,default=Path('/Users/aditi/Downloads/562.pdf'));p.add_argument('--run',type=Path,default=ROOT/'artifacts/jetstream-pilot');p.add_argument('--output',type=Path,default=ROOT/'output/pdf/562-with-jetstream-preliminary-results.pdf');a=p.parse_args();build(a.source,a.output,a.run)
