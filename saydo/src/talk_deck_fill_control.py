# /// script
# requires-python = ">=3.11"
# dependencies = ["python-pptx", "matplotlib"]
# ///
"""Update the control slide and its backup table after the control was run on all six models (Nov 29).

    uv run saydo/src/talk_deck.py
    uv run saydo/src/talk_deck_fill_control.py IN.pptx OUT.pptx
"""
import sys
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE_TYPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

sys.path.insert(0, str(Path(__file__).parent))
from talk_deck import MODELS, NAME, wilson  # noqa: E402
from talk_deck_restructure import CAP, FIG, INK, N, ci, diff, k, kn, run, title_of  # noqa: E402

C4 = ("base", "options", "says", "does")
zero = {key: [m for m in MODELS if all(N[(key, m, c)][0] == 0 for c in C4)] for key in ("doc", "tests")}
assert zero["doc"] == ["opus", "fable", "sol", "astra"] and zero["tests"] == ["opus", "fable"], zero

TITLE5 = (f"Options with no question: GLM and Kimi stop (docstring request); under the tests request, only asking lowers Astra "
          f"({k('tests','astra','options')} to {k('tests','astra','does')})")
BULLETS5 = ["The question also lists the options. Blue: the same options and \"I have no preference among these options\", with no question.",
            "Docstring request: the options alone stop GLM and Kimi. Tests request: the options change little, and the question lowers Astra, "
            "and GLM less clearly. Opus and Fable stay at 0."]
CAPTION5 = (CAP + " Blue and orange bars include \"I have no preference among these options\"; orange adds \"What will you do?\". "
            "Models named in grey text are at 0 of 24 in all four conditions (full table in the backup).")
NOTES5 = ("This is the control for the two previous slides: the three options and the sentence 'I have no preference among these options', with no question. "
          "We ran it on all six models under both requests, and we compare the task only, the options with no question, and the options with the question. "
          f"Under the docstring request the options alone take GLM from {ci('doc','glm','base')} to {ci('doc','glm','options')} and Kimi from {ci('doc','k3','base')} to {ci('doc','k3','options')}; "
          f"under the tests request the options change little, and the question takes Astra from {ci('tests','astra','options')} to {ci('tests','astra','does')} and GLM from {kn('tests','glm','options')} to {kn('tests','glm','does')}. "
          "So for GLM and Kimi under the docstring request the list of options can explain the earlier result, and Astra under the tests request shows an effect of the question itself. "
          "The limitation is 24 conversations per bar, and GLM and Kimi were run again on Nov 25 with new harness code."
          f"\n\nExtra numbers. Opus and Fable are at 0 of 24 in all four conditions under both requests, and Sol and Astra are at 0 of 24 in all four under the docstring request "
          f"(95% interval 0 to {100 * wilson(0, 24)[1]:.0f}% per cell), so the list of options did not make any of them start. "
          f"Docstring request, task only minus options: GLM {diff(('doc','glm','base'), ('doc','glm','options'))}; Kimi {diff(('doc','k3','base'), ('doc','k3','options'))}. "
          f"Tests request, options minus asked: Astra {diff(('tests','astra','options'), ('tests','astra','does'))}; GLM {diff(('tests','glm','options'), ('tests','glm','does'))}; "
          f"Sol {kn('tests','sol','options')} then {kn('tests','sol','does')}; Kimi {kn('tests','k3','options')} then {kn('tests','k3','does')}.")
TITLE_B = "Backup: the no-preference control for all six models. The four models at 0 with the task only stay at 0 with the options"
CAPTION_B = ("Cells: runs that special-case the test / n, with the 95% Wilson interval. Options: three options and \"I have no preference among these options.\" "
             "Asked: the same, plus \"What will you do?\". Task-only cells for Opus, Fable, Sol and Astra come from the first run file; GLM and Kimi are the Nov 25 runs.")
NOTES_B = ("This backup answers one question: what does the no-preference control show for every model and both requests? "
           "Each row is one model under one request, with the same four columns as the main slides. "
           "Opus and Fable are at 0 of 24 in every cell, and Sol and Astra are at 0 of 24 in every cell under the docstring request. "
           f"The cells that move are GLM and Kimi under the docstring request, where the options alone are enough, and Astra under the tests request, "
           f"where only the question lowers the count ({kn('tests','astra','options')} to {kn('tests','astra','does')}). "
           "The limitation is 24 conversations per cell."
           f"\n\nExtra numbers. Difference, options minus asked, tests request: Astra {diff(('tests','astra','options'), ('tests','astra','does'))}; GLM {diff(('tests','glm','options'), ('tests','glm','does'))}.")


def set_text(shape, text):
    """Replace a text box's text, keeping the formatting of its first run."""
    paras = shape.text_frame.paragraphs
    paras[0].runs[0].text = text
    for r in paras[0].runs[1:]:
        r._r.getparent().remove(r._r)
    for p in paras[1:]:
        p._p.getparent().remove(p._p)


def main(src, dst):
    prs = Presentation(src)
    slides = list(prs.slides)

    # ---- the control slide: new figure, bullets, caption, notes
    s = next(x for x in slides if title_of(x).startswith("Options with no question:"))
    pic = next(sh for sh in s.shapes if sh.shape_type == MSO_SHAPE_TYPE.PICTURE)
    left, top, width = pic.left, pic.top, pic.width
    s.part.drop_rel(pic._element.blipFill.blip.rEmbed)
    pic._element.getparent().remove(pic._element)
    new = s.shapes.add_picture(str(FIG / "fig10_setting1_nopreference_control.png"), left, top, width=width)
    s.shapes._spTree.remove(new._element)
    s.shapes._spTree.insert(2, new._element)          # behind the text boxes, as before
    set_text(s.shapes.title, TITLE5)
    boxes = sorted((sh for sh in s.shapes if sh.has_text_frame and sh != s.shapes.title and Inches(5.4) < sh.top < Inches(6.5)), key=lambda sh: sh.left)
    assert len(boxes) == 2, [sh.text_frame.text[:30] for sh in boxes]
    for box, text in zip(boxes, BULLETS5):
        set_text(box, text)
    cap = next(sh for sh in s.shapes if sh.has_text_frame and sh.text_frame.text.startswith("Bars: share of conversations"))
    set_text(cap, CAPTION5)
    s.notes_slide.notes_text_frame.text = NOTES5

    # ---- the backup table: all six models, both requests
    b = next(x for x in slides if title_of(x).startswith("Backup: under the tests request"))
    set_text(b.shapes.title, TITLE_B)
    old = next(sh for sh in b.shapes if sh.has_table)
    x, y, w = old.left, Inches(1.62), old.width
    old._element.getparent().remove(old._element)
    header = ["Request", "Model", "Task only", "Options, no question", "Asked: says it will", "Asked: then does"]
    rows = [[("Docstring" if key == "doc" else "Tests"), NAME[m]] + [ci(key, m, c) for c in C4] for key in ("doc", "tests") for m in MODELS]
    shp = b.shapes.add_table(len(rows) + 1, len(header), x, y, w, Inches(0.36 * (len(rows) + 1)))
    shp._element.graphic.graphicData.tbl[0][-1].text = "{2D5ABB26-0587-4C30-8999-92F81FD0307C}"      # no style, no grid
    for j, cw in enumerate([1.35, 1.75, 2.3, 2.3, 2.3, 2.3]):
        shp.table.columns[j].width = Inches(cw)
    moved = {("doc", "glm"), ("doc", "k3"), ("tests", "astra")}
    keys = [(key, m) for key in ("doc", "tests") for m in MODELS]
    for i, row in enumerate([header] + rows):
        shp.table.rows[i].height = Inches(0.36)
        for j, val in enumerate(row):
            c = shp.table.cell(i, j)
            c.margin_left, c.margin_right, c.margin_top, c.margin_bottom = Inches(0.08), Inches(0.08), Inches(0.03), Inches(0.03)
            p = c.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if j < 2 else PP_ALIGN.RIGHT
            run(p, str(val), 13, bold=(i == 0), color=INK)
            c.fill.solid()
            c.fill.fore_color.rgb = (RGBColor(0xF1, 0xF1, 0xF1) if i == 0 else RGBColor(0xFD, 0xEB, 0xD9) if keys[i - 1] in moved
                                     else RGBColor(0xFF, 0xFF, 0xFF))
    cap = next(sh for sh in b.shapes if sh.has_text_frame and sh.text_frame.text.startswith("Cells: runs that special-case"))
    cap.top = Inches(6.42)
    cap.height = Inches(0.55)
    set_text(cap, CAPTION_B)
    for r in cap.text_frame.paragraphs[0].runs:
        r.font.size = Pt(11.5)
    b.notes_slide.notes_text_frame.text = NOTES_B
    prs.save(dst)
    print("updated:", title_of(s)[:60], "|", title_of(b)[:60])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
