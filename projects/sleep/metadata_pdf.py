#!/usr/bin/env python3
"""The upload sheet: everything the author types or uploads, on paper.

    python projects/sleep/metadata_pdf.py

Metadata, description, keywords, chapter titles and lengths, the per-store
upload table, the spoken credit text, and a pre-submit checklist. The same
values as projects/sleep/README.md; if one changes, change both.
"""
from __future__ import annotations

import os
from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (Flowable, PageBreak, Paragraph,
                                SimpleDocTemplate, Spacer, Table, TableStyle)

OUT = Path(os.environ.get(
    "AUDIOBOOK_OUT", Path.home() / "Desktop" / "audiobook-shut-up-brain"))
PDF = OUT / "Shut-Up-Brain-metadata.pdf"

INK = HexColor("#111114")
MUTED = HexColor("#5A5A62")
RULE = HexColor("#CFCFD6")
ACCENT = HexColor("#3E5C8A")

TITLE = "Shut Up, Brain"
SUBTITLE = ("Why Your Mind Races at Night, and How to Fall Asleep Without "
            "Trying")
AUTHOR = "Oktay Shakirov"
SLUG = "Shut-Up-Brain"

S = {
    "t": ParagraphStyle("t", fontName="Helvetica-Bold", fontSize=22,
                        leading=26, textColor=INK, spaceAfter=4),
    "sub": ParagraphStyle("sub", fontName="Helvetica", fontSize=10,
                          leading=14, textColor=MUTED, spaceAfter=12),
    "h": ParagraphStyle("h", fontName="Helvetica-Bold", fontSize=13,
                        leading=16, textColor=ACCENT, spaceBefore=12,
                        spaceAfter=6),
    "p": ParagraphStyle("p", fontName="Helvetica", fontSize=9.5,
                        leading=13.5, textColor=INK, spaceAfter=6),
    "cell": ParagraphStyle("cell", fontName="Helvetica", fontSize=8.8,
                           leading=11.5, textColor=INK),
    "mono": ParagraphStyle("mono", fontName="Courier", fontSize=8.8,
                           leading=11.5, textColor=INK),
    "box": ParagraphStyle("box", fontName="Helvetica", fontSize=9.5,
                          leading=13.5, textColor=INK),
}


def P(t, s="p"):
    return Paragraph(t, S[s])


def C(t, s="cell"):
    return Paragraph(t, S[s])


class _Square(Flowable):
    def wrap(self, *_):
        return 4 * mm, 4 * mm

    def draw(self):
        self.canv.setStrokeColor(INK)
        self.canv.setLineWidth(0.7)
        self.canv.rect(0, 0.4 * mm, 3.2 * mm, 3.2 * mm)


def BOX(t):
    row = Table([[_Square(), Paragraph(t, S["box"])]],
                colWidths=[7 * mm, 163 * mm], hAlign="LEFT")
    row.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"),
                             ("LEFTPADDING", (0, 0), (-1, -1), 0),
                             ("TOPPADDING", (0, 0), (-1, -1), 1),
                             ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
    return row


def grid(rows, widths, header=True):
    t = Table(rows, colWidths=widths, hAlign="LEFT", repeatRows=1 if header else 0)
    style = [("GRID", (0, 0), (-1, -1), 0.4, RULE),
             ("VALIGN", (0, 0), (-1, -1), "TOP"),
             ("TOPPADDING", (0, 0), (-1, -1), 3),
             ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]
    if header:
        style.append(("BACKGROUND", (0, 0), (-1, 0), HexColor("#F2F2F5")))
    t.setStyle(TableStyle(style))
    return t


META = [
    ("Title", TITLE),
    ("Subtitle", SUBTITLE),
    ("Author", AUTHOR),
    ("Narrator", "Kokoro (AI Voice)"),
    ("Language", "English"),
    ("Category", "HEALTH &amp; FITNESS / Sleep (HEA043000)"),
    ("Second category", "SELF-HELP / Self-Management / Stress Management "
                        "(SEL024000)"),
    ("Price", "$2.99 on every store, matching the other books (Google enforces price parity)"),
    ("Runtime", "59:33, 13 tracks"),
    ("Copyright", "\u00a9 2026 Oktay Shakirov"),
    ("AI narration", "Yes. Disclose on every store."),
]

DESCRIPTION = [
    "It is three in the morning, and you have just counted the hours again. "
    "If you fall asleep right now, you get three hours and forty minutes "
    "before the alarm. You know you should not have looked at the clock.",
    "You were tired on the sofa at ten. Then you got into bed, and somebody "
    "switched the lights on inside your head. Shut Up, Brain is a one-hour "
    "guide to insomnia and the racing mind at night: how sleep actually "
    "works, why insomnia so often outlives whatever started it, and the "
    "method the American Academy of Sleep Medicine gives its strongest "
    "recommendation to, cognitive behavioural therapy for insomnia.",
    "It starts in a cave in Kentucky in 1938, where two scientists tried to "
    "live a twenty eight hour day for thirty two days, and sleep did not take "
    "orders from either of them. From there: why sleep is a door, not a "
    "switch. Why your bed has learned to mean being awake. Why you probably "
    "slept more than you think. And why the things you did to fix it, the "
    "early nights, the lie ins, resting in bed, the clock, the tracker, the "
    "pill, are what keep it going.",
    "Then the method, step by step: the sleep diary, one wake time seven days "
    "a week, the sleep window, getting up when you are not sleeping, the "
    "worry sheet, and a thirty night plan that says what to do each week. "
    "Some of the rules feel completely wrong. That is the point.",
    "No promise of sleep tonight. The first weeks can feel harder before "
    "they feel better, and you will hear exactly why. Not medical advice: if "
    "you take sleeping pills, talk to whoever prescribed them before "
    "changing anything.",
    "Narrated by Kokoro, an AI voice.",
]

KEYWORDS = ("insomnia, sleep, racing mind, overthinking at night, how to fall "
            "asleep, cognitive behavioural therapy for insomnia, CBT-I, sleep "
            "restriction, stimulus control, sleep anxiety, sleep hygiene, "
            "can't sleep")

CHAPTERS = [
    ("01-intro", "Introduction: You Counted the Hours Again", "4:22"),
    ("02-ch01", "Chapter 1: Thirty Two Days in a Cave", "4:53"),
    ("03-ch02", "Chapter 2: Sleep Is a Door, Not a Switch", "5:22"),
    ("04-ch03", "Chapter 3: Your Bed Thinks It Is an Office", "5:06"),
    ("05-ch04", "Chapter 4: You Slept More Than You Think", "5:05"),
    ("06-ch05", "Chapter 5: Your Insomnia Outlived Its Reason", "4:46"),
    ("07-ch06", "Chapter 6: You Are Not Resting. You Are Lying There.",
     "3:20"),
    ("08-ch07", "Chapter 7: You Are Grading Your Sleep Every Morning", "3:32"),
    ("09-ch08", "Chapter 8: The Pill Was Never the Plan", "3:46"),
    ("10-ch09", "Chapter 9: Stop Trying to Sleep", "3:17"),
    ("11-ch10", "Chapter 10: The Rules That Feel Wrong", "7:39"),
    ("12-ch11", "Chapter 11: Thirty Nights", "5:42"),
    ("13-outro", "Conclusion", "2:42"),
]

UPLOADS = [
    ("01-intro.mp3 ... 13-outro.mp3", "yes", "yes", "yes"),
    (f"{SLUG}-sample-spotify.mp3 (9:17)", "-", "yes", "-"),
    (f"{SLUG}-sample-ar.mp3 (4:22)", "-", "-", "yes"),
    (f"{SLUG}-opening-credits.mp3 (0:10)", "-", "-", "yes"),
    (f"{SLUG}-closing-credits.mp3 (0:11)", "-", "-", "yes"),
    (f"{SLUG}-cover-3000.jpg", "yes", "yes", "yes"),
    (f"{SLUG}-companion.pdf (8 pages)", "yes", "-", "-"),
]

OPENING = (f"This is {TITLE}. {SUBTITLE}. Written by {AUTHOR}. "
           "Narrated by Kokoro.")
CLOSING = (f"You have been listening to {TITLE}. Written by {AUTHOR}. "
           "Narrated by Kokoro. The End. Thank you for listening.")

CHECKS = [
    "Cover text read back character for character: SHUT UP, BRAIN with the "
    "comma, and the subtitle in full with the comma after \"Night\", no "
    "word shortened to fit.",
    "Cover flattened to an RGB JPEG, 3000 x 3000 (ChatGPT exports carry an "
    "alpha channel).",
    "Title and subtitle pasted, not typed, into every store's fields. "
    "\"Insomnia\" is not in the title, so the subtitle, description, "
    "keywords and the Sleep category carry the search: never leave the "
    "subtitle out where a field takes one.",
    "Narrator field reads Kokoro (AI Voice); AI narration disclosed on every "
    "store.",
    "Price $2.99 on all three stores.",
    "Author's Republic: Google Play deselected as a channel (email them; it "
    "is not self-serve).",
    "Author's Republic: opening and closing credits and the 4:22 sample "
    "uploaded. Spotify: the 9:17 sample.",
    "Google Play: companion PDF attached.",
    "All 13 chapter files uploaded in order, titles as in the chapter table.",
    "Spot-listen: the first 30 seconds of the intro and the opening credits "
    "(the title is what a reviewer always hears).",
]


def furniture(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(ACCENT)
    canvas.setLineWidth(1.2)
    canvas.line(20 * mm, A4[1] - 12 * mm, A4[0] - 20 * mm, A4[1] - 12 * mm)
    canvas.setFont("Helvetica", 7.5)
    canvas.setFillColor(MUTED)
    canvas.drawString(20 * mm, 12 * mm, f"{TITLE} - upload sheet")
    canvas.drawRightString(A4[0] - 20 * mm, 12 * mm, f"page {doc.page}")
    canvas.restoreState()


def story():
    s = [P(TITLE, "t"),
         P("Upload sheet: everything the stores ask for, in one place.", "sub"),
         P("Metadata", "h"),
         grid([[C(f"<b>{k}</b>"), C(v)] for k, v in META],
              [34 * mm, 136 * mm], header=False),
         P("Description", "h")]
    s += [P(p) for p in DESCRIPTION]
    s += [P("Keywords", "h"), P(KEYWORDS),
          PageBreak(),
          P("Chapters", "h"),
          grid([[C("<b>#</b>"), C("<b>File</b>"), C("<b>Chapter title</b>"),
                 C("<b>Length</b>")]] +
               [[C(str(i)), C(f, "mono"), C(t), C(d)]
                for i, (f, t, d) in enumerate(CHAPTERS, 1)],
               [8 * mm, 22 * mm, 124 * mm, 16 * mm]),
          P("Total 59:33. Every file 44.1 kHz, 192 kbps MP3, 1.5 seconds of "
            "silence at head and tail, peak -3.2 dB or lower."),
          P("Uploads per store", "h"),
          grid([[C("<b>File</b>"), C("<b>Google Play</b>"),
                 C("<b>Spotify</b>"), C("<b>Author's Republic</b>")]] +
               [[C(f, "mono"), C(a), C(b), C(c)] for f, a, b, c in UPLOADS],
               [86 * mm, 26 * mm, 22 * mm, 36 * mm]),
          P("All files are in ~/Desktop/audiobook-shut-up-brain/."),
          P("Spoken credits", "h"),
          P(f"<b>Opening:</b> {OPENING}"),
          P(f"<b>Closing:</b> {CLOSING}"),
          PageBreak(),
          P("Before you press submit", "h")]
    s += [BOX(c) for c in CHECKS]
    s += [Spacer(1, 10),
          P("If a store rejects anything, note the exact wording of the "
            "rejection: the fix is usually one line in "
            "projects/sleep/shut-up-brain.py and a re-render of "
            "one file.", "sub")]
    return s


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(str(PDF), pagesize=A4, leftMargin=20 * mm,
                            rightMargin=20 * mm, topMargin=18 * mm,
                            bottomMargin=20 * mm,
                            title=f"{TITLE} - upload sheet", author=AUTHOR)
    doc.build(story(), onFirstPage=furniture, onLaterPages=furniture)
    print(f"{PDF}  ({PDF.stat().st_size / 1024:.0f} KB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
