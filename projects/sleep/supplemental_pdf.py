#!/usr/bin/env python3
"""The supplemental PDF that ships beside the audiobook.

    python projects/sleep/supplemental_pdf.py

Eight pages: the idea on one page, who should not do the sleep window
alone, the sleep diary, working out the window, the nine steps, the worry
sheet, the thirty nights, and the sources. Written out rather than
generated from the manuscript, because a listener wants a working
document, not a transcript.

Boxes to tick and lines to write on, like the earlier companions. Every
claim matches the audiobook and its audit in `book/SOURCES.md`.

Google Play Books takes one PDF per audiobook, under 100MB. Spotify has no
documented supplemental upload.
"""
from __future__ import annotations

import os
from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (BaseDocTemplate, Flowable, Frame, HRFlowable,
                                PageBreak, PageTemplate, Paragraph, Spacer,
                                Table, TableStyle)

OUT = Path(os.environ.get(
    "AUDIOBOOK_OUT", Path.home() / "Desktop" / "audiobook-shut-up-brain"))
PDF = OUT / "Shut-Up-Brain-companion.pdf"

TITLE = "Shut Up, Brain"
AUTHOR = "Oktay Shakirov"

INK = HexColor("#111114")
MUTED = HexColor("#5A5A62")
RULE = HexColor("#CFCFD6")
ACCENT = HexColor("#3E5C8A")    # one accent colour, a night blue

# White page, dark ink: a companion gets printed.
S = {
    "title": ParagraphStyle("title", fontName="Helvetica-Bold", fontSize=26,
                            leading=29, textColor=INK, spaceAfter=4),
    "sub": ParagraphStyle("sub", fontName="Helvetica", fontSize=10.5,
                          leading=15, textColor=MUTED, spaceAfter=18),
    "h": ParagraphStyle("h", fontName="Helvetica-Bold", fontSize=14,
                        leading=17, textColor=INK, spaceBefore=16,
                        spaceAfter=7),
    "h2": ParagraphStyle("h2", fontName="Helvetica-Bold", fontSize=10.5,
                         leading=14, textColor=INK, spaceBefore=11,
                         spaceAfter=4),
    "p": ParagraphStyle("p", fontName="Helvetica", fontSize=10, leading=15,
                        textColor=INK, spaceAfter=8, alignment=TA_LEFT),
    "lead": ParagraphStyle("lead", fontName="Helvetica", fontSize=11.5,
                           leading=17, textColor=INK, spaceAfter=10),
    "li": ParagraphStyle("li", fontName="Helvetica", fontSize=10, leading=15,
                         textColor=INK, leftIndent=11, bulletIndent=1,
                         spaceAfter=5),
    "box": ParagraphStyle("box", fontName="Helvetica", fontSize=10,
                          leading=14.5, textColor=INK),
    "ref": ParagraphStyle("ref", fontName="Helvetica", fontSize=8.4,
                          leading=12, textColor=INK, leftIndent=11,
                          firstLineIndent=-11, spaceAfter=6),
    "note": ParagraphStyle("note", fontName="Helvetica-Oblique", fontSize=9,
                           leading=13.5, textColor=MUTED, spaceBefore=6,
                           spaceAfter=8),
    "q": ParagraphStyle("q", fontName="Helvetica-Bold", fontSize=10,
                        leading=14, textColor=INK, spaceBefore=8,
                        spaceAfter=2),
    "cell": ParagraphStyle("cell", fontName="Helvetica-Bold", fontSize=8.2,
                           leading=10, textColor=INK),
}


def P(t, s="p"):
    return Paragraph(t, S[s])


def LI(t):
    return Paragraph(t, S["li"], bulletText="•")


class _Square(Flowable):
    """An empty tick box, drawn rather than typed.

    Helvetica has no empty-box glyph and substitutes a filled square, which
    reads as "already done"; a ZapfDingbats box rendered filled as well.
    """

    def wrap(self, *_):
        return 4 * mm, 4 * mm

    def draw(self):
        self.canv.setStrokeColor(INK)
        self.canv.setLineWidth(0.7)
        self.canv.rect(0, 0.4 * mm, 3.2 * mm, 3.2 * mm)


def BOX(t):
    """A check or a one-off job, with a box to tick when it is done."""
    row = Table([[_Square(), Paragraph(t, S["box"])]],
                colWidths=[7 * mm, 159 * mm], hAlign="LEFT")
    row.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"),
                             ("LEFTPADDING", (0, 0), (-1, -1), 0),
                             ("TOPPADDING", (0, 0), (-1, -1), 1),
                             ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
    return row


def rule():
    return HRFlowable(width="100%", thickness=0.6, color=RULE,
                      spaceBefore=4, spaceAfter=10)


def write_lines(n=2):
    """Blank ruled lines to write an answer on."""
    t = Table([[""] for _ in range(n)], colWidths=[166 * mm],
              rowHeights=[8 * mm] * n, hAlign="LEFT")
    t.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, -1), 0.5, RULE)]))
    return t


def page_furniture(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(ACCENT)
    canvas.setLineWidth(1.2)
    canvas.line(20 * mm, A4[1] - 12 * mm, A4[0] - 20 * mm, A4[1] - 12 * mm)
    canvas.setFont("Helvetica", 7.5)
    canvas.setFillColor(MUTED)
    canvas.drawString(20 * mm, 12 * mm, TITLE)
    canvas.drawRightString(A4[0] - 20 * mm, 12 * mm, AUTHOR)
    canvas.restoreState()


def grid(header, n_rows, widths, row_h=9, header_h=8):
    """A blank log: a header row and empty rows to write in."""
    rows = [[Paragraph(h, S["cell"]) for h in header]]
    rows += [[""] * len(header) for _ in range(n_rows)]
    t = Table(rows, colWidths=[w * mm for w in widths],
              rowHeights=[header_h * mm] + [row_h * mm] * n_rows, hAlign="LEFT")
    t.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.5, RULE),
        ("BACKGROUND", (0, 0), (-1, 0), HexColor("#ECEFF5")),
        ("VALIGN", (0, 0), (-1, 0), "MIDDLE"),
    ]))
    return t


def rules_table(rows):
    """A small filled table: header row, then rule rows."""
    data = [[Paragraph(c, S["cell"]) for c in rows[0]]]
    data += [[Paragraph(c, S["box"]) for c in r] for r in rows[1:]]
    t = Table(data, colWidths=[38 * mm, 32 * mm, 96 * mm], hAlign="LEFT")
    t.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.5, RULE),
        ("BACKGROUND", (0, 0), (-1, 0), HexColor("#ECEFF5")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    return t


def story():
    s = []

    # --- 1. The idea on one page -------------------------------------------
    s += [P(TITLE, "title"),
          P("Why Your Mind Races at Night, and How to Fall Asleep Without "
            "Trying. Companion to the audiobook: the idea on one page, then "
            "the sheets for the method and the thirty nights.", "sub"),
          P("Sleep is not something you do. It is something you stop "
            "preventing.", "lead"),
          P("Sleep is a door, not a switch", "h"),
          P("You cannot push it open. It opens on its own when three things "
            "line up."),
          LI("<b>Pressure.</b> It builds with every hour awake and drains "
             "during sleep. Naps, lie ins and long hours in bed spend it "
             "early or spread it thin."),
          LI("<b>The clock.</b> A rhythm of roughly twenty four hours that "
             "opens a window for sleep at some hours and pushes you awake at "
             "others. It likes regular hours, and its strongest signal is "
             "light."),
          LI("<b>The guard.</b> Arousal: worry, effort, checking. When the "
             "guard is standing at the door, high pressure and the right "
             "hour are not enough."),
          P("What keeps insomnia going", "h"),
          P("What started your insomnia and what keeps it going are usually "
            "different things. What keeps it going is often the coping:"),
          LI("Going to bed early, lying in, napping, staying in bed \"to at "
             "least rest\". More time in bed spreads the same sleep thinner."),
          LI("A bed that has learned to mean being awake: the phone, the "
             "planning, the worrying, the clock."),
          LI("Watching the clock and grading the night. In one study, "
             "watching a clock made people worry more and take longer to "
             "fall asleep, good sleepers included."),
          LI("Trying. Sleep is a largely automatic process, and attention "
             "and effort can block it."),
          P("The rules that feel wrong", "h"),
          P("Less time in bed, not more. Get up when you are not sleeping. "
            "The same alarm on Sunday as on Monday. And stop trying. The "
            "first weeks of the sleep window are usually harder; that is the "
            "pressure building, not the method failing."),
          rule(),
          P("This companion is not medical advice and does not promise "
            "sleep tonight. See a doctor first if you snore loudly or someone "
            "has heard you gasp or stop breathing in your sleep and you are "
            "sleepy all day (ask about sleep apnea); if you take sleeping "
            "pills (change nothing without whoever prescribed them); if you "
            "drift off while driving (do not drive tired); or if your nights "
            "come with a low mood that will not lift or thoughts of not "
            "wanting to be here (talk to a doctor or someone you trust, "
            "today).", "note"),
          PageBreak()]

    # --- 2. Before you start ------------------------------------------------
    s += [P("Before you start", "title"),
          P("The sleep window makes you sleepier before it makes you better. "
            "Read this page before night one.", "sub"),
          P("Do not do the sleep window on your own if", "h"),
          BOX("Your work depends on staying alert to avoid serious accidents: "
              "you drive for a living, operate heavy machinery, or do anything "
              "where a lapse of attention could hurt someone."),
          BOX("You have epilepsy."),
          BOX("You have a breathing problem in sleep, such as sleep apnea."),
          BOX("You act out your dreams or walk in your sleep."),
          BOX("You have bipolar disorder: the guidelines warn that restricting "
              "sleep can raise the risk of mania."),
          P("If any box is ticked, take the method to a doctor and do it "
            "together. The rest of the sheets still help you keep a diary and "
            "a steady wake time.", "note"),
          P("For everyone", "h"),
          LI("In the first weeks, if you feel sleepy, do not drive."),
          LI("Never go below five hours in bed, however little you think you "
             "sleep."),
          LI("If you are dangerously sleepy, take the safe option. The "
             "method's own revised protocol allows an extra half hour in bed "
             "to head off severe sleepiness."),
          LI("If you take sleeping pills, talk to whoever prescribed them "
             "before changing anything. Some kinds can cause withdrawal "
             "reactions if stopped suddenly."),
          P("Tell the people you live with", "h"),
          P("You are about to go to bed later, get up at the same time on "
            "Sunday, and sometimes leave the bedroom in the night. It helps "
            "if nobody thinks something is wrong, and it helps to have one "
            "person who knows what you are doing and why."),
          P("Who knows about the plan:", "q"),
          write_lines(1),
          P("If you can, do not do this alone. Ask your doctor whether "
            "cognitive behavioural therapy for insomnia is available where "
            "you live; digital versions exist too. The steps are the same.",
            "note"),
          PageBreak()]

    # --- 3. Sleep diary ------------------------------------------------------
    s += [P("Sleep diary", "title"),
          P("Fill it in every morning, never during the night. Every number "
            "is a rough guess, and rough is fine: do not check the clock in "
            "the night to make it accurate. Print one sheet per two weeks.",
            "sub"),
          grid(["Day", "Into bed", "Minutes to fall asleep",
                "Minutes awake in the night", "Woke for good",
                "Out of bed", "Hours in bed", "Hours asleep"],
               14, [12, 19, 22, 24, 21, 19, 24, 25], row_h=9.5, header_h=12),
          P("Hours in bed: from into bed to out of bed. Hours asleep: hours "
            "in bed, minus the minutes to fall asleep, minus the minutes awake "
            "in the night, minus any time between waking for good and getting "
            "up.", "note"),
          PageBreak()]

    # --- 4. Your window ------------------------------------------------------
    s += [P("Working out your window", "title"),
          P("After one to two weeks of the diary. Then once a week, by the "
            "numbers, never after one bad night.", "sub"),
          P("Sleep efficiency = average hours asleep ÷ average hours in "
            "bed. Eight hours in bed and six asleep is seventy five percent. "
            "The method is meant for people under eighty five percent, or "
            "under eighty for older adults.", "lead"),
          grid(["Average hours asleep", "Average hours in bed",
                "Efficiency (%)", "Wake time (every day)",
                "Window (= hours asleep, at least 5)", "Bedtime (wake time "
                "minus window)"], 1, [27, 27, 26, 28, 30, 28], row_h=14,
               header_h=14),
          P("Example", "h2"),
          P("Seven and a half hours in bed, about five and three quarter hours "
            "asleep. Wake time half past six. Count back five and three "
            "quarter hours: the new bedtime is a quarter to one. You can go to "
            "bed later than the window, never earlier, and only when sleepy."),
          P("The weekly adjustment", "h"),
          rules_table([
              ("Efficiency this week", "Older adults", "What to do"),
              ("90% or more", "85% or more",
               "Move bedtime fifteen minutes earlier."),
              ("85% to 90%", "80% to 85%", "Change nothing."),
              ("Under 85%", "Under 80%",
               "Set time in bed to this week's average sleep, never below "
               "five hours."),
          ]),
          P("The wake time never moves.", "note"),
          P("Weekly log", "h"),
          grid(["Week", "Average asleep", "Average in bed", "Efficiency",
                "Change (+15, none, back)", "New bedtime"], 6,
               [16, 28, 28, 26, 40, 28], row_h=9),
          PageBreak()]

    # --- 5. The nine steps ---------------------------------------------------
    steps = [
        ("Keep a sleep diary for one to two weeks.",
         "Five rough guesses every morning. Never check the clock at night."),
        ("Choose one wake time, seven days a week.",
         "One you can hold on your earliest working day. No lie ins. If "
         "everything else slips, keep this one."),
        ("Set your sleep window.",
         "Time in bed equal to your average sleep, never under five hours. "
         "Count back from the wake time."),
        ("Go to bed only when sleepy, never before the window opens.",
         "Sleepy means heavy eyes and a nodding head, not just tired."),
        ("If you are not sleeping, get up.",
         "Another room, something quiet and dull, low light. Back to bed "
         "when sleepy. As often as it takes. Do not time it: wide awake, "
         "frustrated or arguing with the night is the signal."),
        ("The bed is for sleep.",
         "No phone, television, reading, scrolling or planning in bed; sex "
         "is the one exception. Clock to the wall, phone out of reach, "
         "tracker off or unread."),
        ("No napping, no lying down outside the window.",
         "Not on the sofa at nine, not after lunch. Safety comes first: if "
         "you are dangerously sleepy, do not drive."),
        ("Give your worries somewhere else to go.",
         "The worry sheet in the evening, the to do list closer to bed (next "
         "page)."),
        ("Adjust once a week, by the numbers.",
         "Not by how you feel. The window grows only as fast as your sleep "
         "fills it."),
    ]
    s += [P("The nine steps", "title"),
          P("Bootzin's rules for the bed (1972) and Spielman's sleep window "
            "(1987, refined since): the core of the insomnia therapy.",
            "sub")]
    for i, (head, body) in enumerate(steps, 1):
        s += [P(f"{i}. {head}", "h2"), P(body)]
    s += [rule(),
          P("The honest part: in a laboratory study, people starting the sleep "
            "window slept more than an hour less in the first weeks and were "
            "sleepier by day. By three months the sleepiness was back to "
            "normal and their insomnia had improved. A few hard weeks, for "
            "sleep that is more solid.", "note"),
          PageBreak()]

    # --- 6. Worry sheet ------------------------------------------------------
    s += [P("The worry sheet", "title"),
          P("Some time in the evening, well before your window. A few minutes "
            "with this page, so the bed is not the first quiet moment of the "
            "day. Next to each worry, one possible next step.", "sub"),
          grid(["What is on my mind", "One possible next step"], 8, [83, 83],
               row_h=12),
          P("Tomorrow's to do list", "h"),
          P("Closer to bed, five minutes. Be specific: in a small one night "
            "study of good sleepers, the more specific the list, the faster "
            "they fell asleep.", "p"),
          write_lines(7),
          PageBreak()]

    # --- 7. Thirty nights ----------------------------------------------------
    s += [P("Thirty nights", "title"),
          P("The nine steps, laid out in time. The honest prediction: week two "
            "is the hard one, and thirty nights is a beginning, not a finish "
            "line.", "sub"),
          P("Week one, nights 1 to 7: watch, change only the easy things", "h2"),
          BOX("Diary every morning."),
          BOX("Wake time from the first morning, weekends included."),
          BOX("Clock to the wall, phone out of reach, bed for sleep, get up "
              "when wide awake."),
          BOX("Worry sheet in the evening; to do list closer to bed."),
          P("Week two, nights 8 to 14: open the window", "h2"),
          BOX("Work out the window and bedtime from the diary."),
          BOX("No naps, no lying down on the sofa in the evening."),
          BOX("Keep the week light. Do not drive if drowsy."),
          P("Week three, nights 15 to 21: the first adjustment", "h2"),
          BOX("Efficiency from last week's diary; adjust once, by the rule."),
          BOX("Never adjust after one bad night."),
          P("Week four, nights 22 to 28: keep going", "h2"),
          BOX("Same routine. One adjustment at the end of the week: up, down "
              "or none."),
          P("Nights 29 and 30: look back", "h2"),
          BOX("Lay the four weeks of the diary side by side: time to fall "
              "asleep, time awake, efficiency, against week one."),
          P("The months after", "h"),
          LI("<b>Bad nights still happen.</b> The next day: same wake time, no "
             "nap, no early night to catch up."),
          LI("<b>The old urges come back under stress.</b> Run week one again, "
             "then the window if you need it."),
          LI("<b>You will be tempted to try.</b> That is the guard standing "
             "up. Get up, do something dull, come back when sleepy."),
          P("Keep adjusting the window, fifteen minutes at a time, until it "
            "stops growing. Then keep the wake time and the bed rules.",
            "note"),
          PageBreak()]

    # --- 8. Sources ----------------------------------------------------------
    s += [P("Sources", "title"),
          P("Where a study was small, or ran on good sleepers or students "
            "rather than people with insomnia, the audiobook says so.", "sub")]
    refs = [
        ("How sleep works",
         ["National Park Service, \"Dreaming Underground: The Mammoth Cave "
          "Sleep Study\"; The Scientist, \"Cave Dwellers, 1938\".",
          "Borbely, \"A two process model of sleep regulation\", Human "
          "Neurobiology 1, 1982; Borbely, Journal of Sleep Research, 2022.",
          "Riemann and others, \"The hyperarousal model of insomnia\", Sleep "
          "Medicine Reviews 14(1), 2010.",
          "Harvey, \"A cognitive model of insomnia\", Behaviour Research and "
          "Therapy 40, 2002."]),
        ("How insomnia keeps going",
         ["Morin and Jarrin, \"Epidemiology of insomnia\", Sleep Medicine "
          "Clinics, 2022.",
          "Bootzin, \"Stimulus control treatment for insomnia\", Proceedings "
          "of the 80th Annual Convention of the APA, 1972.",
          "Harvey and Tang, \"(Mis)perception of sleep in insomnia\", "
          "Psychological Bulletin 138, 2012.",
          "Spielman, Caruso and Glovinsky, Psychiatric Clinics of North "
          "America 10, 1987.",
          "Tang, Schmidt and Harvey, \"Sleeping with the enemy: clock "
          "monitoring in the maintenance of insomnia\", Journal of Behavior "
          "Therapy and Experimental Psychiatry 38, 2007.",
          "Baron and others, \"Orthosomnia\", Journal of Clinical Sleep "
          "Medicine 13, 2017.",
          "Espie and others, \"The attention-intention-effort pathway\", "
          "Sleep Medicine Reviews 10, 2006."]),
        ("Pills and guidelines",
         ["Edinger and others, American Academy of Sleep Medicine clinical "
          "practice guideline, Journal of Clinical Sleep Medicine 17(2), "
          "2021.",
          "Qaseem and others, American College of Physicians guideline, "
          "Annals of Internal Medicine 165, 2016.",
          "US Food and Drug Administration, Drug Safety Communication on "
          "benzodiazepines, 23 September 2020.",
          "NHS, \"Insomnia\" (reviewed March 2024); NHLBI, \"Sleep Apnea: "
          "Symptoms\" (2025)."]),
        ("The method",
         ["Spielman, Saskin and Thorpy, \"Treatment of chronic insomnia by "
          "restriction of time in bed\", Sleep 10(1), 1987.",
          "Spielman, Yang and Glovinsky, \"Sleep restriction therapy\", in "
          "Behavioral Treatments for Sleep Disorders (Elsevier, 2011).",
          "Kyle and others, \"Sleep restriction therapy for insomnia is "
          "associated with reduced objective total sleep time\", Sleep 37, "
          "2014.",
          "Kyle and others, the HABIT trial, The Lancet 402, 2023.",
          "Carney and Waters, \"Effects of a structured problem-solving "
          "procedure on pre-sleep cognitive arousal\", Behavioral Sleep "
          "Medicine 4, 2006.",
          "Scullin and others, \"The effects of bedtime writing on difficulty "
          "falling asleep\", Journal of Experimental Psychology: General "
          "147, 2018.",
          "Freeman and others, digital CBT for insomnia in university "
          "students, The Lancet Psychiatry 4, 2017."]),
    ]
    for heading, items in refs:
        s.append(P(heading, "h2"))
        for it in items:
            s.append(Paragraph(it, S["ref"]))
    s += [rule(),
          P("Narration is synthetic: the audiobook is read by Kokoro, an AI "
            "voice, from a script a person chose, checked and signed off.",
            "note")]
    return s


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    doc = BaseDocTemplate(
        str(PDF), pagesize=A4,
        leftMargin=20 * mm, rightMargin=20 * mm,
        topMargin=18 * mm, bottomMargin=20 * mm,
        title=f"{TITLE} - companion", author=AUTHOR,
        subject=f"Companion to the audiobook {TITLE}")
    frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height,
                  id="body")
    doc.addPageTemplates([PageTemplate(id="p", frames=[frame],
                                       onPage=page_furniture)])
    doc.build(story())
    print(f"{PDF}  ({PDF.stat().st_size / 1024:.0f} KB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
