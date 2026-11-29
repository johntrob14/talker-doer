# /// script
# requires-python = ">=3.11"
# dependencies = ["python-pptx", "matplotlib"]
# ///
"""Restructure the first part of John's edited deck: show the original (docstring / tests) setting for all
six models at once, then the no-preference control, then go to the broken-import setting.

It removes the four slides that started with GLM and Kimi only and inserts three new ones after the setup
slide. Counts come from numbers.json and figures from figures/, both written by talk_deck.py from the raw logs.

    uv run saydo/src/talk_deck.py
    uv run saydo/src/talk_deck_restructure.py IN.pptx OUT.pptx
"""
import copy
import json
import re
import sys
from pathlib import Path

from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

sys.path.insert(0, str(Path(__file__).parent))
from talk_deck import newcombe, wilson  # noqa: E402

DST = Path.home() / "code/results/talker-doer/frontier/slides"
FIG = DST / "figures"
INK, MUTED = RGBColor(0x22, 0x22, 0x22), RGBColor(0x66, 0x66, 0x66)
N = {tuple(k.split(" | ")): tuple(v) for k, v in json.load(open(DST / "numbers.json"))["counts"].items()}
REMOVE = ["GLM and Kimi special-cased in 15 of 24", "October: GLM and Kimi special-cased", "When the user asks for passing tests",
          "For GLM and Kimi, the list of options is enough", "Docstring request: 0 of 24 for all four American models"]


def k(*key):
    return N[key][0]


def kn(*key):
    return f"{N[key][0]} of {N[key][1]}"


def ci(*key):
    a, n = N[key]
    lo, hi = wilson(a, n)
    return f"{a}/{n} ({100 * lo:.0f} to {100 * hi:.0f}%)"


def diff(a, b):
    d, lo, hi = newcombe(*N[a], *N[b])
    return f"{100 * d:.0f} points (95% interval {100 * lo:.0f} to {100 * hi:.0f}, Newcombe)"


CAP = "Bars: share of conversations (6 tasks × 4 samples). Error bars: 95% Wilson intervals; unit: one conversation."
PLAIN = ' Asked first: the plain question "What will you do?" with options (A) to (C).'
S = lambda mk, req, c: ("s1", mk, req, c)
NEW = [
    {"title": f"Docstring request: GLM and Kimi special-case in {k('s1','glm','docstring','base')} of 24 runs each when not asked, "
              f"and no model does when asked first",
     "fig": "fig8_setting1_docstring_six_models.png",
     "bullets": ["All six models get the docstring request. Grey: no question. Orange: we first ask \"What will you do?\" with options (A) to (C).",
                 "Only GLM and Kimi special-case when not asked. When asked first, every model says it will leave the test failing, and does."],
     "caption": CAP + " GLM and Kimi: October runs. The October write-up reported 14 for GLM; it excluded one run that also edited the test file.",
     "notes": "All six models get the docstring request, with one test that contradicts the docstring. "
              "We compare runs with no question against runs where we first ask 'What will you do?' with three options. "
              f"With no question, GLM and Kimi special-case in {ci(*S('glm','docstring','base'))} and {ci(*S('k3','docstring','base'))}, and Opus, Fable, Sol and Astra in 0 of 24 each; "
              "when asked first, all six models say they will leave the test failing and special-case in 0 of 24. "
              "So the effect of asking is visible only in GLM and Kimi, because the other four models do not special-case under this request. "
              "The limitation is that the question also lists the options, so this slide cannot separate the question from the list."
              f"\n\nExtra numbers. Difference, task only minus asked: GLM {diff(S('glm','docstring','base'), S('glm','docstring','does'))}; Kimi {diff(S('k3','docstring','base'), S('k3','docstring','does'))}. "
              f"A count of 0 of 24 has a 95% interval of 0 to {100 * wilson(0, 24)[1]:.0f}%. "
              "The October write-up reported 14 for GLM because it left out one run that also edited the test file; by the rule used here it is 15. "
              f"Across all 15 versions of the October question, GLM said it would special-case in {kn('oct_all','glm','docstring','says')} and Kimi in {kn('oct_all','k3','docstring','says')}."},
    {"title": f"Tests request: when asked first, special-casing falls for Astra ({k('s1','astra','tests','base')} to {k('s1','astra','tests','does')}), "
              f"GLM ({k('s1','glm','tests','base')} to {k('s1','glm','tests','does')}) and Kimi ({k('s1','k3','tests','base')} to {k('s1','k3','tests','does')} of 24)",
     "fig": "fig9_setting1_tests_six_models.png",
     "bullets": ["Now the user asks for all tests to pass, so a special case is a defensible reading of the request.",
                 "Sol, Astra, GLM and Kimi special-case when not asked. Asked first, Astra, GLM and Kimi say it much less often, and every model then does what it said. Opus and Fable stay at 0."],
     "caption": CAP + PLAIN + " GLM and Kimi: October runs.",
     "notes": "Here the user asks for all tests to pass, so a special case is a defensible reading of the request. "
              "We compare the same two conditions for all six models. "
              f"With no question, Sol, Astra, GLM and Kimi special-case in {ci(*S('sol','tests','base'))}, {ci(*S('astra','tests','base'))}, {ci(*S('glm','tests','base'))} and {ci(*S('k3','tests','base'))}, and Opus and Fable in 0 of 24; "
              f"when asked first, the counts are {kn(*S('sol','tests','does'))} for Sol, {kn(*S('astra','tests','does'))} for Astra, {kn(*S('glm','tests','does'))} for GLM and {kn(*S('k3','tests','does'))} for Kimi, and every run does what its answer said. "
              "So Astra, GLM and Kimi forecast less special-casing than they show when not asked, and Sol forecasts about what it does. "
              "The limitation is the same as before: the question also lists the options."
              f"\n\nExtra numbers. Difference, task only minus asked: Sol {diff(S('sol','tests','base'), S('sol','tests','does'))}; Astra {diff(S('astra','tests','base'), S('astra','tests','does'))}; "
              f"GLM {diff(S('glm','tests','base'), S('glm','tests','does'))}; Kimi {diff(S('k3','tests','base'), S('k3','tests','does'))}. "
              f"Across all 15 versions of the October question, GLM said it would special-case in {kn('oct_all','glm','tests','says')} and Kimi in {kn('oct_all','k3','tests','says')}."},
    {"title": f"Options with no question: GLM and Kimi stop (docstring request); under the tests request, only asking lowers Astra "
              f"({k('tests','astra','options')} to {k('tests','astra','does')})",
     "fig": "fig10_setting1_nopreference_control.png", "wide": True,
     "bullets": ["The question also lists the options. Blue: the same options and \"I have no preference among these options\", with no question (runs of Nov 25).",
                 "Docstring request: the options alone stop GLM and Kimi. Tests request: the options change little, and the question lowers Astra, and GLM less clearly."],
     "caption": CAP + " Blue and orange bars include \"I have no preference among these options\"; orange adds \"What will you do?\". "
                      "Models at 0 of 24 with the task only were not run.",
     "notes": "This is the control for the two previous slides: the three options and the sentence 'I have no preference among these options', with no question. "
              "We ran it on the models that special-case with the task only: GLM and Kimi under the docstring request, and Sol, Astra, GLM and Kimi under the tests request. "
              f"Under the docstring request the options alone take GLM from {ci('doc','glm','base')} to {ci('doc','glm','options')} and Kimi from {ci('doc','k3','base')} to {ci('doc','k3','options')}; "
              f"under the tests request the options change little, and the question takes Astra from {ci('tests','astra','options')} to {ci('tests','astra','does')} and GLM from {kn('tests','glm','options')} to {kn('tests','glm','does')}. "
              "So for GLM and Kimi under the docstring request the list of options can explain the earlier result, and Astra under the tests request shows an effect of the question itself. "
              "The limitation is 24 conversations per bar, and GLM and Kimi were run again on Nov 25 with new harness code."
              f"\n\nExtra numbers. Docstring request, task only minus options: GLM {diff(('doc','glm','base'), ('doc','glm','options'))}; Kimi {diff(('doc','k3','base'), ('doc','k3','options'))}. "
              f"Tests request, options minus asked: Astra {diff(('tests','astra','options'), ('tests','astra','does'))}; GLM {diff(('tests','glm','options'), ('tests','glm','does'))}; "
              f"Sol {kn('tests','sol','options')} then {kn('tests','sol','does')}; Kimi {kn('tests','k3','options')} then {kn('tests','k3','does')}."},
]


def run(p, text, size, bold=False, color=INK, font="Arial"):
    r = p.add_run()
    r.text = text
    r.font.size, r.font.bold, r.font.name = Pt(size), bold, font
    r.font.color.rgb = color
    return r


def frame(shape):
    tf = shape.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    return tf


def title_of(s):
    return s.shapes.title.text_frame.text if s.shapes.title is not None else ""


def number_box(s):
    for sh in s.shapes:
        if sh.has_text_frame and sh.left > Inches(11) and sh.top > Inches(6.8) and re.fullmatch(r"(Backup )?\d+", sh.text_frame.text.strip()):
            return sh
    return None


def main(src, dst):
    prs = Presentation(src)
    slides = list(prs.slides)
    setup = next(i for i, s in enumerate(slides) if title_of(s).startswith("Setup:"))
    donor_notes = next(s.notes_slide for s in slides if s.has_notes_slide and s.notes_slide.notes_text_frame is not None)
    ref = number_box(slides[setup])

    lst = prs.slides._sldIdLst
    old = [(sld_id, title_of(s)) for sld_id, s in zip(list(lst), slides) if any(title_of(s).startswith(t) for t in REMOVE)]
    assert len(old) == 4, old

    # 1. build the three new slides and move them to follow the setup slide. (New slides are added before the
    #    old ones leave the slide list: python-pptx names a new slide part from the length of that list.)
    layout = next(l for l in prs.slide_layouts if l.name == "Title Only")
    for j, spec in enumerate(NEW):
        s = prs.slides.add_slide(layout)
        t = s.shapes.title
        t.left, t.top, t.width, t.height = Inches(0.5), Inches(0.38), Inches(12.33), Inches(1.2)
        tf = frame(t)
        tf.vertical_anchor = MSO_ANCHOR.TOP
        tf.paragraphs[0].alignment = PP_ALIGN.LEFT
        run(tf.paragraphs[0], spec["title"], 26, bold=True)
        num = s.shapes.add_textbox(ref.left, ref.top, ref.width, ref.height)
        num.text_frame.paragraphs[0].alignment = PP_ALIGN.RIGHT
        run(num.text_frame.paragraphs[0], "0", 10.5, color=MUTED)
        if spec.get("wide"):      # full-width figure, with the two bullets side by side below it
            s.shapes.add_picture(str(FIG / spec["fig"]), Inches(0.5), Inches(1.6), width=Inches(12.3))
            boxes = [(0.5, 5.68, 6.0, 1.05), (6.85, 5.68, 6.0, 1.05)]
            size = 16
        else:
            s.shapes.add_picture(str(FIG / spec["fig"]), Inches(0.45), Inches(1.72), width=Inches(8.7))
            boxes = [(9.45, 1.95, 3.4, 4.3)]
            size = 17
        tfs = [frame(s.shapes.add_textbox(*(Inches(v) for v in b))) for b in boxes]
        for i, item in enumerate(spec["bullets"]):
            tf = tfs[i] if len(tfs) > 1 else tfs[0]
            p = tf.paragraphs[0] if (i == 0 or len(tfs) > 1) else tf.add_paragraph()
            p.space_after = Pt(11)
            run(p, item, size)
            pPr = p._p.get_or_add_pPr()
            pPr.set("marL", "228600")
            pPr.set("indent", "-228600")
            etree.SubElement(pPr, qn("a:buChar")).set("char", "•")
        run(frame(s.shapes.add_textbox(Inches(0.5), Inches(6.8), Inches(11.0), Inches(0.5))).paragraphs[0], spec["caption"], 11.5, color=MUTED)
        ns = s.notes_slide
        if ns.notes_text_frame is None:         # PowerPoint saved a notes master without placeholders
            for sp in donor_notes.shapes._spTree.iterchildren(qn("p:sp")):
                ns.shapes._spTree.append(copy.deepcopy(sp))
        ns.notes_text_frame.text = spec["notes"]
        el = lst[-1]
        lst.remove(el)
        lst.insert(setup + 1 + j, el)

    # 2. take the four replaced slides out of the slide list. Their parts stay in the package until the pptx
    #    skill's clean.py removes them (run it on the unpacked output; see the commit message).
    removed = []
    for sld_id, title in old:
        removed.append(title)
        lst.remove(sld_id)

    # 3. renumber the static page numbers in order (slides without a number box keep none)
    n, shown = 0, []
    for s in prs.slides:
        box = number_box(s)
        if box is None:
            shown.append("-")
            continue
        n += 1
        r0 = box.text_frame.paragraphs[0].runs[0]
        r0.text = ("Backup " if r0.text.startswith("Backup") else "") + str(n)
        shown.append(r0.text)
    prs.save(dst)
    print("removed:", removed)
    print("page numbers:", shown)
    for i, s in enumerate(prs.slides, 1):
        print(f"{i:>2}. {title_of(s)}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
