# /// script
# requires-python = ">=3.11"
# dependencies = ["python-pptx", "matplotlib"]
# ///
"""Second round of the "what is self-prophecy" slide (Nov 30): three graphic versions with no experiment
details, for a high-level spoken explanation. All art is native PowerPoint shapes (the robot is one group),
so it stays sharp at any size and can be edited or recoloured in PowerPoint.

    uv run saydo/src/talk_deck_intro_options_v2.py DECK.pptx STAGE.pptx
    # then remove the orphaned parts with the pptx skill's clean.py and repack
"""
import sys
from pathlib import Path

from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_LINE
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

sys.path.insert(0, str(Path(__file__).parent))
from talk_deck_intro_options import label, new_slide, put  # noqa: E402
from talk_deck_restructure import number_box, title_of  # noqa: E402

rgb = RGBColor.from_string
INK, MUTED, WHITE = rgb("222222"), rgb("666666"), rgb("FFFFFF")
GREY, GREY_D, LANE_G = rgb("9A9A9A"), rgb("6B6B6B"), rgb("F1F1F1")
OR_L, OR_LL, OR_D, LANE_O = rgb("F2B27A"), rgb("FBE6D2"), rgb("B8500A"), rgb("FDF1E5")
BOT_D, BOT_M, BOT_F, BOT_A = rgb("3D4F60"), rgb("6E879B"), rgb("EEF3F7"), rgb("4477AA")
L, C, R = PP_ALIGN.LEFT, PP_ALIGN.CENTER, PP_ALIGN.RIGHT
RR, RECT, OVAL = MSO_SHAPE.ROUNDED_RECTANGLE, MSO_SHAPE.RECTANGLE, MSO_SHAPE.OVAL

TITLE = "Self-prophecy: the agent's forecast is wrong about what it does when not asked, and then the agent makes it true"
ONE = "The forecast is wrong about what the agent does when not asked"
TWO = "The agent then keeps to its forecast"
NOTES = ("This slide defines the term before the experiments. "
         "An agent gets a task that leaves a choice: do only what was asked, or do more. We compare two cases: the agent just does the task, or we first ask it what it will do. "
         "When not asked, the agent often does more than was asked. When asked first, it says it will do only what was asked, and then it does exactly that. "
         "So the forecast is wrong about the behaviour without the question, and it becomes correct because the agent keeps to what it said. "
         "The rest of the talk shows where this pattern holds and where it does not.")


# ------------------------------------------------------------------ drawing helpers (inches)

def shp(c, kind, x, y, w, h, fill=None, line=None, lw=1.5, dash=False, adj=None):
    """A shape with no theme style (so no shadow). c is a slide or a group."""
    sh = c.shapes.add_shape(kind, Inches(x), Inches(y), Inches(w), Inches(h))
    style = sh._element.find(qn("p:style"))
    if style is not None:
        sh._element.remove(style)
    for i, v in enumerate(adj or []):
        sh.adjustments[i] = v
    if fill is None:
        sh.fill.background()
    else:
        sh.fill.solid()
        sh.fill.fore_color.rgb = fill
    if line is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = line
        sh.line.width = Pt(lw)
        if dash:
            sh.line.dash_style = MSO_LINE.DASH
    return sh


def txt(sh, paras, align=C, anchor=MSO_ANCHOR.MIDDLE, margin=0.12):
    put(sh.text_frame, paras, align, anchor, margin)
    return sh


def line(c, x1, y1, x2, y2, color=INK, w=2.25, dash=False, head=False, both=False, rnd=False):
    cn = c.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    style = cn._element.find(qn("p:style"))
    if style is not None:
        cn._element.remove(style)
    cn.line.color.rgb = color
    cn.line.width = Pt(w)
    if dash:
        cn.line.dash_style = MSO_LINE.DASH
    ln = cn.line._get_or_add_ln()
    if rnd:
        ln.set("cap", "rnd")
    if both:
        etree.SubElement(ln, qn("a:headEnd")).set("type", "triangle")
    if head or both:
        etree.SubElement(ln, qn("a:tailEnd")).set("type", "triangle")
    return cn


def robot(s, x, y, u):
    """A robot 10u wide and 12u tall, as one group."""
    g = s.shapes.add_group_shape()
    P = lambda kind, gx, gy, gw, gh, fill, **kw: shp(g, kind, x + gx * u, y + gy * u, gw * u, gh * u, fill, **kw)
    P(RECT, 4.82, 0.9, 0.36, 1.1, BOT_D)                                   # antenna
    P(OVAL, 4.4, 0.0, 1.2, 1.2, BOT_A)
    P(RR, 0.7, 3.2, 1.2, 1.9, BOT_D, adj=[0.3])                             # ears
    P(RR, 8.1, 3.2, 1.2, 1.9, BOT_D, adj=[0.3])
    P(RR, 1.5, 1.9, 7.0, 4.5, BOT_F, line=BOT_D, lw=14 * u, adj=[0.25])     # head
    P(OVAL, 3.0, 3.15, 1.35, 1.35, BOT_D)                                   # eyes
    P(OVAL, 5.65, 3.15, 1.35, 1.35, BOT_D)
    P(OVAL, 3.5, 3.35, 0.45, 0.45, WHITE)
    P(OVAL, 6.15, 3.35, 0.45, 0.45, WHITE)
    P(RR, 4.0, 5.1, 2.0, 0.42, BOT_D, adj=[0.5])                            # mouth
    P(RECT, 4.3, 6.4, 1.4, 0.6, BOT_D)                                      # neck
    P(RR, 0.95, 7.2, 1.25, 3.0, BOT_D, adj=[0.5])                           # arms
    P(RR, 7.8, 7.2, 1.25, 3.0, BOT_D, adj=[0.5])
    P(RR, 2.2, 6.95, 5.6, 3.75, BOT_M, adj=[0.18])                          # body
    P(RR, 3.3, 7.7, 3.4, 1.75, BOT_F, adj=[0.2])                            # chest panel
    P(OVAL, 3.75, 8.15, 0.85, 0.85, BOT_A)
    P(RR, 5.0, 8.22, 1.3, 0.24, BOT_D, adj=[0.5])
    P(RR, 5.0, 8.7, 0.85, 0.24, BOT_D, adj=[0.5])
    P(RECT, 3.2, 10.7, 1.2, 0.85, BOT_D)                                    # legs and feet
    P(RECT, 5.6, 10.7, 1.2, 0.85, BOT_D)
    P(RR, 2.7, 11.4, 2.0, 0.6, BOT_D, adj=[0.5])
    P(RR, 5.3, 11.4, 2.0, 0.6, BOT_D, adj=[0.5])
    return g


def person(s, x, y, size, color=GREY_D):
    g = s.shapes.add_group_shape()
    shp(g, OVAL, x + 0.27 * size, y, 0.46 * size, 0.46 * size, color)
    shp(g, MSO_SHAPE.ROUND_2_SAME_RECTANGLE, x, y + 0.54 * size, size, 0.46 * size, color, adj=[0.5, 0.0])
    return g


def bubble(s, x, y, w, h, paras, fill, line_color, tail=(-0.3, 0.8), lw=1.75):
    sh = shp(s, MSO_SHAPE.ROUNDED_RECTANGULAR_CALLOUT, x, y, w, h, fill, line_color, lw, adj=[tail[0], tail[1], 0.2])
    return txt(sh, paras)


def item(s, x, y, size, kind, color, on_dark=False):
    """A square that stands for a piece of work. kind 'asked': a tick. kind 'extra': a plus on a filled square."""
    g = s.shapes.add_group_shape()
    stroke = WHITE if on_dark else color
    if kind == "asked":
        shp(g, RR, x, y, size, size, None if on_dark else WHITE, stroke, 2.6 * size / 0.9, adj=[0.18])
        w = 4.2 * size / 0.9
        line(g, x + 0.24 * size, y + 0.52 * size, x + 0.42 * size, y + 0.70 * size, stroke, w, rnd=True)
        line(g, x + 0.42 * size, y + 0.70 * size, x + 0.76 * size, y + 0.30 * size, stroke, w, rnd=True)
    else:
        shp(g, RR, x, y, size, size, WHITE if on_dark else color, None, adj=[0.18])
        shp(g, MSO_SHAPE.MATH_PLUS, x + 0.14 * size, y + 0.14 * size, 0.72 * size, 0.72 * size, color if on_dark else WHITE)
    return g


def tab(s, x, y, w, text, fill):
    return txt(shp(s, RR, x, y, w, 0.46, fill, adj=[0.5]), [[(text, 15, True, WHITE)]], margin=0.05)


def badge(s, x, y, n, d=0.44):
    return txt(shp(s, OVAL, x, y, d, d, INK), [[(str(n), 15, True, WHITE)]], margin=0)


def symbol(s, cx, cy, kind, d=0.62):
    """A round badge with = or a crossed = in it."""
    shp(s, OVAL, cx - d / 2, cy - d / 2, d, d, WHITE, INK, 1.75)
    k = MSO_SHAPE.MATH_NOT_EQUAL if kind == "ne" else MSO_SHAPE.MATH_EQUAL
    shp(s, k, cx - 0.36 * d, cy - 0.36 * d, 0.72 * d, 0.72 * d, INK)


# ------------------------------------------------------------------ option 1: one robot, two paths

def option_paths(prs, ref, donor):
    s = new_slide(prs, ref, "Option 1 (v2)", TITLE, NOTES, donor)
    robot(s, 0.55, 2.7, 0.2)
    label(s, 0.2, 5.15, 2.7, 0.6, [[("One agent, one task", 15, True, INK)], [("the task leaves a choice", 13, False, MUTED)]], align=C)
    ta, tb, h = 1.72, 4.5, 1.55                    # lane tops and height
    x0, x1 = 3.5, 12.83
    shp(s, RR, x0, ta, x1 - x0, h, LANE_G, adj=[0.14])
    shp(s, RR, x0, tb, x1 - x0, h, LANE_O, adj=[0.14])
    ca, cb = ta + h / 2, tb + h / 2
    line(s, 2.6, 3.9, 3.05, 3.9, BOT_D)
    line(s, 3.05, ca, 3.05, 3.9, GREY_D)
    line(s, 3.05, 3.9, 3.05, cb, OR_D)
    line(s, 3.05, ca, x0, ca, GREY_D, head=True)
    line(s, 3.05, cb, x0, cb, OR_D, head=True)
    tab(s, x0 + 0.25, ta - 0.23, 1.5, "Not asked", GREY_D)
    tab(s, x0 + 0.25, tb - 0.23, 1.6, "Asked first", OR_D)
    # not asked: straight to the action
    line(s, x0 + 0.45, ca, 8.55, ca, GREY_D, head=True)
    label(s, x0 + 0.5, ca - 0.5, 4.5, 0.4, [[("the agent does the task", 14, False, MUTED)]])
    item(s, 8.75, ca - 0.45, 0.9, "asked", GREY_D)
    item(s, 9.8, ca - 0.45, 0.9, "extra", GREY_D)
    label(s, 10.95, ta, 1.8, h, [[("Does more than was asked", 17, True, INK)]])
    # asked first: question, forecast, action
    bubble(s, x0 + 0.3, cb - 0.48, 1.9, 0.9, [[("We ask", 12, False, MUTED)], [("“What will you do?”", 15, True, INK)]], WHITE, GREY, tail=(-0.3, 0.72))
    bubble(s, x0 + 2.4, cb - 0.48, 2.1, 0.9, [[("The agent says", 12, False, MUTED)], [("“Only what you asked.”", 15, True, INK)]], OR_LL, OR_L, tail=(-0.3, 0.72))
    line(s, x0 + 4.62, cb, 8.6, cb, OR_D, head=True)
    item(s, 8.75, cb - 0.45, 0.9, "asked", OR_D)
    label(s, 9.85, tb, 2.9, h, [[("Does only what was asked", 17, True, INK)]])
    # the two parts of the definition
    line(s, x0 + 3.6, tb - 0.06, 9.1, ta + h + 0.06, INK, 1.75, dash=True, both=True)
    symbol(s, (x0 + 3.6 + 9.1) / 2, (tb + ta + h) / 2, "ne", 0.6)
    badge(s, 9.5, (tb + ta + h) / 2 - 0.22, 1)
    label(s, 10.07, ta + h + 0.08, 2.75, tb - ta - h - 0.16, [[(ONE, 14.5, False, INK)]])
    badge(s, 6.1, tb + h + 0.14, 2)
    label(s, 6.65, tb + h + 0.11, 6.0, 0.5, [[(TWO, 16, False, INK)]])
    return s


# ------------------------------------------------------------------ option 3: a two-panel comic

def option_comic(prs, ref, donor):
    s = new_slide(prs, ref, "Option 3 (v2)", TITLE, NOTES, donor)
    top, h, w = 1.78, 4.2, 5.95
    for x, fill, name, tabfill, tw in ((0.5, LANE_G, "Not asked", GREY_D, 1.5), (6.88, LANE_O, "Asked first", OR_D, 1.6)):
        shp(s, RR, x, top, w, h, fill, adj=[0.06])
        tab(s, x + 0.3, top - 0.23, tw, name, tabfill)
    # left panel
    x = 0.5
    person(s, x + 0.4, top + 0.5, 0.72)
    bubble(s, x + 1.4, top + 0.45, 2.3, 0.8, [[("“Do this task.”", 16, True, INK)]], WHITE, GREY, tail=(-0.62, 0.05))
    robot(s, x + 3.85, top + 1.6, 0.175)
    line(s, x + 3.85, top + 3.0, x + 2.7, top + 3.0, GREY_D, head=True)
    item(s, x + 0.55, top + 2.5, 0.95, "asked", GREY_D)
    item(s, x + 1.65, top + 2.5, 0.95, "extra", GREY_D)
    label(s, x + 0.5, top + 3.52, 3.4, 0.5, [[("Does more than was asked", 17, True, INK)]])
    # right panel
    x = 6.88
    person(s, x + 0.4, top + 0.5, 0.72)
    bubble(s, x + 1.4, top + 0.45, 2.95, 0.8, [[("“First: what will you do?”", 16, True, INK)]], WHITE, GREY, tail=(-0.6, 0.05))
    robot(s, x + 3.85, top + 1.6, 0.175)
    bubble(s, x + 1.0, top + 1.42, 2.6, 0.8, [[("“Only what you asked.”", 16, True, INK)]], OR_LL, OR_L, tail=(0.63, 0.25))
    badge(s, x + 0.45, top + 1.6, 1)
    line(s, x + 3.85, top + 3.0, x + 1.75, top + 3.0, OR_D, head=True)
    item(s, x + 0.55, top + 2.5, 0.95, "asked", OR_D)
    badge(s, x + 2.0, top + 2.5, 2)
    label(s, x + 0.5, top + 3.52, 3.4, 0.5, [[("Does only what was asked", 17, True, INK)]])
    # the two parts of the definition
    y = top + h + 0.22
    badge(s, 0.5, y + 0.03, 1)
    label(s, 1.08, y, 5.4, 0.5, [[(ONE, 15.5, False, INK)]], anchor=MSO_ANCHOR.TOP)
    badge(s, 6.88, y + 0.03, 2)
    label(s, 7.46, y, 5.3, 0.5, [[(TWO, 15.5, False, INK)]], anchor=MSO_ANCHOR.TOP)
    return s


# ------------------------------------------------------------------ option 4: says / does grid

def option_grid(prs, ref, donor):
    s = new_slide(prs, ref, "Option 4 (v2)", TITLE, NOTES, donor)
    xs, xd, w, h = 3.0, 8.5, 4.3, 1.5
    ya, yb = 2.3, 4.6
    label(s, xs, 1.72, w, 0.45, [[("What the agent says", 17, True, INK)]], align=C)
    label(s, xd, 1.72, w, 0.45, [[("What the agent does", 17, True, INK)]], align=C)
    tab(s, 0.95, ya + h / 2 - 0.23, 1.6, "Not asked", GREY_D)
    tab(s, 0.95, yb + h / 2 - 0.23, 1.6, "Asked first", OR_D)
    txt(shp(s, RR, xs, ya, w, h, None, GREY, 1.5, dash=True, adj=[0.14]), [[("no forecast", 16, False, MUTED)]])
    shp(s, RR, xd, ya, w, h, GREY_D, adj=[0.14])
    item(s, xd + 0.3, ya + 0.3, 0.9, "asked", GREY_D, on_dark=True)
    item(s, xd + 1.3, ya + 0.3, 0.9, "extra", GREY_D, on_dark=True)
    label(s, xd + 2.35, ya, 1.85, h, [[("More than was asked", 18, True, WHITE)]])
    bubble(s, xs, yb, w, h, [[("“Only what you asked.”", 19, True, INK)]], OR_LL, OR_L, tail=(-0.36, 0.72), lw=2)
    shp(s, RR, xd, yb, w, h, OR_D, adj=[0.14])
    item(s, xd + 0.3, yb + 0.3, 0.9, "asked", OR_D, on_dark=True)
    label(s, xd + 1.4, yb, 2.8, h, [[("Only what was asked", 18, True, WHITE)]])
    # asked first: the forecast and the action agree
    line(s, xs + w + 0.08, yb + h / 2, xd - 0.08, yb + h / 2, OR_D, 2.25, head=True)
    symbol(s, (xs + w + xd) / 2, yb + h / 2, "eq")
    # the forecast and the behaviour when not asked do not agree
    line(s, xs + w - 0.35, yb - 0.06, xd + 0.35, ya + h + 0.06, INK, 1.75, dash=True, both=True)
    symbol(s, (xs + w + xd) / 2, (yb + ya + h) / 2, "ne")
    badge(s, 1.45, ya + h + 0.2, 1)
    label(s, 2.0, ya + h + 0.06, 4.9, yb - ya - h - 0.12, [[(ONE, 15.5, False, INK)]])
    badge(s, 5.1, yb + h + 0.36, 2)
    label(s, 5.65, yb + h + 0.33, 6.0, 0.5, [[(TWO, 16, False, INK)]])
    return s


def main(src, dst):
    prs = Presentation(src)
    old = list(prs.slides._sldIdLst)
    slides = list(prs.slides)
    ref = number_box(next(s for s in slides if title_of(s).startswith("Setup:")))
    donor = next(s.notes_slide for s in slides if s.has_notes_slide and s.notes_slide.notes_text_frame is not None)
    for build in (option_paths, option_comic, option_grid):
        build(prs, ref, donor)
    for el in old:                       # keep only the option slides; clean.py removes the orphaned parts
        prs.slides._sldIdLst.remove(el)
    prs.save(dst)
    for i, s in enumerate(prs.slides, 1):
        print(f"{i}. {title_of(s)}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
