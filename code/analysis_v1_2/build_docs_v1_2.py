"""Build the submission documents (docx, then PDF via LibreOffice).
manuscript: line numbers, page numbers, figures appended one per page with their legends.
"""
import copy, re, subprocess, sys
from pathlib import Path
from docx import Document
from docx.shared import Cm, Pt
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.text import WD_BREAK

HERE = Path(__file__).parent
FIG = Path("/home/claude/nullddi-revision/drafts/v1.2-draft2/figures")
OUT = HERE / "out"; OUT.mkdir(exist_ok=True)


def pandoc(md, docx):
    subprocess.run(["pandoc", str(md), "-o", str(docx), "--reference-doc", str(HERE / "ref.docx")], check=True)


def page_setup(doc, line_numbers):
    for sec in doc.sections:
        sec.page_width, sec.page_height = Cm(21.59), Cm(27.94)
        sec.left_margin = sec.right_margin = Cm(2.54); sec.top_margin = sec.bottom_margin = Cm(2.54)
        sp = sec._sectPr
        if line_numbers:
            ln = OxmlElement("w:lnNumType"); ln.set(qn("w:countBy"), "1"); ln.set(qn("w:restart"), "continuous"); ln.set(qn("w:distance"), "340")
            sp.append(ln)
        p = sec.footer.paragraphs[0]; p.alignment = 1
        sup = OxmlElement('w:suppressLineNumbers'); p._p.get_or_add_pPr().append(sup)
        r = p.add_run()
        for t, txt in (("begin", None), (None, "PAGE"), ("end", None)):
            if t:
                fc = OxmlElement("w:fldChar"); fc.set(qn("w:fldCharType"), t); r._r.append(fc)
            else:
                it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = txt; r._r.append(it)


def legends(md_text):
    part = md_text.split("## Figure legends", 1)[1]
    out = {}
    for m in re.finditer(r"\*\*Fig\. (\d)\.(.*?)\*\*(.*?)(?=\n\n\*\*Fig\.|\Z)", part, re.S):
        out[int(m.group(1))] = (m.group(2).strip(), m.group(3).strip())
    return out


def add_figures(doc, md_text):
    L = legends(md_text)
    names = {1: "Fig1_pipeline.png", 2: "Fig2_directionality.png", 3: "Fig3_population.png", 4: "Fig4_models.png"}
    width = {1: 17.0, 2: 15.0, 3: 16.5, 4: 17.0}
    for k in (1, 2, 3, 4):
        p = doc.add_paragraph(); p.add_run().add_break(WD_BREAK.PAGE)
        doc.add_picture(str(FIG / names[k]), width=Cm(width[k]))
        cap = doc.add_paragraph(); r = cap.add_run(f"Fig. {k}. {L[k][0]}"); r.bold = True
        txt = re.sub(r"\*([^*]+)\*", r"\1", L[k][1]); cap.add_run(" " + txt)


def to_pdf(docx):
    subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", str(OUT), str(docx)], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def build(md, stem, line_numbers=False, figures=False):
    md = Path(md); dx = OUT / f"{stem}.docx"
    tmp = OUT / (stem + ".md")
    txt = re.sub(r"<!--\s*(PENDING.*?)\s*-->", lambda m: "**[" + m.group(1) + "]**", md.read_text(encoding="utf-8"), flags=re.S)
    tmp.write_text(txt, encoding="utf-8")
    pandoc(tmp, dx)
    d = Document(dx); page_setup(d, line_numbers)
    if figures:
        add_figures(d, md.read_text(encoding="utf-8"))
    d.save(dx); to_pdf(dx)
    print("built", dx.name)


if __name__ == "__main__":
    D = "/home/claude/nullddi-revision/drafts/v1.2-draft2/"
    build(D + "manuscript_v1_2_draft2.md", "01_NullDDI_Manuscript_PNAS_v1_2_draft2", line_numbers=True, figures=True)
    build(D + "si_appendix_v1_2_draft2.md", "02_NullDDI_SI_Appendix_v1_2_draft2")
    build(D + "cover_letter_v1_2_draft3.md", "04_NullDDI_Cover_Letter_v1_2_draft3")
