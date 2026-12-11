# Shut Up, Brain

The sixth title built with this pipeline, after *Shut Up, Tinnitus*, *Stop
Losing Money in Crypto*, *Stop Making AI Slop*, *Job Hunting in the Age of
AI* and *The Art of Not Caring What They Think*, and the sibling of the
first one. 13 tracks, 59:33, narrated locally with Kokoro. Built on the
insomnia research and the clinical guidelines for cognitive behavioural
therapy for insomnia; every claim is cited in the git-ignored
`book/SOURCES.md`.

## Listing metadata

Public once listed, so it lives here rather than in the git-ignored `book/`.
**Title and subtitle must be typed character for character** - they match the
cover art and the spoken credits, and a mismatch is a rejection.

| Field | Value |
|---|---|
| Title | `Shut Up, Brain` |
| Subtitle | `Why Your Mind Races at Night, and How to Fall Asleep Without Trying` |
| Author | `Oktay Shakirov` |
| Narrator | `Kokoro (AI Voice)` |
| Language | English |
| Category | HEALTH & FITNESS / Sleep (HEA043000) |
| Second category | SELF-HELP / Self-Management / Stress Management (SEL024000) |
| Price | $2.99, the same on every store, matching the other books (Google enforces price parity) |
| Runtime | 59:33 |
| Copyright | © 2026 Oktay Shakirov |
| AI narration | Yes - disclose on every store |

Codes checked against the BISG lists 2026-12-11; confirm them in each
store's picker. Comma after "Shut Up" in the title and after "Night" in the subtitle.

"Insomnia" is not in the title or subtitle, so the description's second
paragraph, the keywords and the Sleep category carry the search. The
closest book in angle is *Goodnight Mind* (Carney and Manber), a
full-length workbook; this one is the one-hour version.

### Description

> It is three in the morning, and you have just counted the hours again. If you fall asleep right now, you get three hours and forty minutes before the alarm. You know you should not have looked at the clock.
>
> You were tired on the sofa at ten. Then you got into bed, and somebody switched the lights on inside your head. Shut Up, Brain is a one-hour guide to insomnia and the racing mind at night: how sleep actually works, why insomnia so often outlives whatever started it, and the method the American Academy of Sleep Medicine gives its strongest recommendation to, cognitive behavioural therapy for insomnia.
>
> It starts in a cave in Kentucky in 1938, where two scientists tried to live a twenty eight hour day for thirty two days, and sleep did not take orders from either of them. From there: why sleep is a door, not a switch. Why your bed has learned to mean being awake. Why you probably slept more than you think. And why the things you did to fix it, the early nights, the lie ins, resting in bed, the clock, the tracker, the pill, are what keep it going.
>
> Then the method, step by step: the sleep diary, one wake time seven days a week, the sleep window, getting up when you are not sleeping, the worry sheet, and a thirty night plan that says what to do each week. Some of the rules feel completely wrong. That is the point.
>
> No promise of sleep tonight. The first weeks can feel harder before they feel better, and you will hear exactly why. Not medical advice: if you take sleeping pills, talk to whoever prescribed them before changing anything.
>
> Narrated by Kokoro, an AI voice.

### Keywords

insomnia, sleep, racing mind, overthinking at night, how to fall asleep,
cognitive behavioural therapy for insomnia, CBT-I, sleep restriction,
stimulus control, sleep anxiety, sleep hygiene, can't sleep

### Chapters

| # | File | Chapter | Length |
|---|---|---|---|
| 1 | `01-intro` | Introduction: You Counted the Hours Again | 4:22 |
| 2 | `02-ch01` | Chapter 1: Thirty Two Days in a Cave | 4:53 |
| 3 | `03-ch02` | Chapter 2: Sleep Is a Door, Not a Switch | 5:22 |
| 4 | `04-ch03` | Chapter 3: Your Bed Thinks It Is an Office | 5:06 |
| 5 | `05-ch04` | Chapter 4: You Slept More Than You Think | 5:05 |
| 6 | `06-ch05` | Chapter 5: Your Insomnia Outlived Its Reason | 4:46 |
| 7 | `07-ch06` | Chapter 6: You Are Not Resting. You Are Lying There. | 3:20 |
| 8 | `08-ch07` | Chapter 7: You Are Grading Your Sleep Every Morning | 3:32 |
| 9 | `09-ch08` | Chapter 8: The Pill Was Never the Plan | 3:46 |
| 10 | `10-ch09` | Chapter 9: Stop Trying to Sleep | 3:17 |
| 11 | `11-ch10` | Chapter 10: The Rules That Feel Wrong | 7:39 |
| 12 | `12-ch11` | Chapter 11: Thirty Nights | 5:42 |
| 13 | `13-outro` | Conclusion | 2:42 |

## Upload kit

Built in `~/Desktop/audiobook-shut-up-brain/` (delete after publishing;
rebuild with the commands below).

| File | Google Play | Spotify | Author's Republic |
|---|---|---|---|
| `01-intro.mp3` ... `13-outro.mp3` | yes | yes | yes |
| `Shut-Up-Brain-sample-spotify.mp3` (9:17) | - | yes | - |
| `Shut-Up-Brain-sample-ar.mp3` (4:22) | - | - | yes |
| `Shut-Up-Brain-opening-credits.mp3` (0:10) | - | - | yes |
| `Shut-Up-Brain-closing-credits.mp3` (0:11) | - | - | yes |
| `Shut-Up-Brain-cover-3000.jpg` | yes | yes | yes |
| `Shut-Up-Brain-companion.pdf` | yes | - | - |

Every audio file: 44.1 kHz, 192 kbps MP3, 1.5s silence at head and tail,
-21 LUFS, true peak -3.2 dB or lower.

**Do not distribute to Google Play through Author's Republic.** This title
goes to Google Play direct, so deselect that channel there or there will be
two competing listings. Their opt-out needs an email.

## Rebuilding

```bash
python projects/sleep/shut-up-brain.py                 # all 13 tracks, ~45 min
python projects/sleep/shut-up-brain.py --track 11-ch10.md
python projects/sleep/shut-up-brain.py --names         # the respelled names, one clip
python projects/sleep/shut-up-brain.py --credits
python projects/sleep/shut-up-brain.py --preview       # both samples
python projects/sleep/supplemental_pdf.py              # companion PDF
python projects/sleep/metadata_pdf.py                  # upload sheet
```

Run a full render in a terminal, not an agent background task. **The samples
are built from the chapter files**: re-render the intro or chapter 1 and
rebuild them.

## Decisions worth not relitigating

**Same narrator and pace as the series** (`atlas`, setting 4.38 syl/sec).
Auditioned on ch10 only to confirm; every track measured 4.24 to 4.40, inside
the calibration's dead band around 4.32.

**An 11,500-word budget, not 10,000.** The Diogenes book's 9,562 words
rendered to only 50:21 at the series pace; this one's 11,484 came out at
59:33, back in the series range.

**Credits at 1.22 (opening) and 1.12 (closing line).** Probed against this
book's chapters (median 4.93 syl/sec on the probe's scale). "The End." and
"Thank you for listening." stay at 1.00: they already measure faster than
any chapter there.

**Names respelled globally** in `core/pronounce.py`: Kleitman, Borbely,
Rafinesque, Espie, benzodiazepines, apnea. Kleitman as KLITE-man is a
judgement: no source gave his own pronunciation. Words misread in context
(close, live, use, estimate) were reworded in the script, not respelled.

**Red flags once, in the introduction**; the sleep window's exclusions
(high-risk jobs, epilepsy, sleep breathing problems, parasomnias, bipolar
disorder) sit in the chapter that teaches it, as the guidelines and
Spielman's own chapter list them. The book never tells anyone to stop a
sleeping pill: only to talk to the prescriber first.

**The method predicts its own hard weeks.** Kyle and others (2014) measured
more than an hour less sleep in the first weeks of sleep restriction; the
book says so twice, so week two does not read as failure.
