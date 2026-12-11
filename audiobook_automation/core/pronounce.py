"""Pronunciation control for the synthesiser.

Kokoro phonemizes with espeak, which reads from **spelling**. So a word the
model gets wrong is fixed by respelling it for the engine, not by annotating
it. This module keeps the respellings in one place and, crucially, keeps them
*checkable*: every entry records the IPA espeak produced before and after, and
`verify()` re-runs espeak to confirm the respelling still does what the comment
claims.

The written manuscript is never altered. Respelling happens on the way into the
synthesiser only, because the manuscript is also a document a human reads.

    python -m audiobook_automation pronounce verify
    python -m audiobook_automation pronounce check <file.md> ...
"""
from __future__ import annotations

import re
import shutil
import subprocess
from dataclasses import dataclass


@dataclass(frozen=True)
class Fix:
    """One respelling, with the evidence for it."""
    respell: str
    was: str        # IPA espeak gave for the real spelling
    now: str        # IPA espeak gives for the respelling
    why: str


# Words espeak gets wrong. Measured with:
#     espeak-ng -q --ipa -v en-us "<word>"
LEXICON: dict[str, Fix] = {
    "Ludwig": Fix(
        "Loodvig", "lˈʌdwɪɡ", "lˈuːdvɪɡ",
        "Hard English W. Should be a V, as in LOOD-vig."),
    "Wegeler": Fix(
        "Vaygueler", "wˈɛdʒəlɚ", "vˈeɪɡɛlɚ",
        "Read as WEJ-uh-ler. German: VAY-guh-ler, hard g."),
    "Heiligenstadt": Fix(
        "Hyliggenshtat", "hˈaɪlaɪdʒənstˌæt", "hˈaɪlɪɡˌɛnʃtæt",
        "Soft g and a flat st. German has a hard g and a sht."),
    "Pawel": Fix(
        "Pahvel", "pˈɔːl", "pˈɑːvəl",
        "espeak says 'Paul'. The Polish name is PAH-vel."),
    "anechoic": Fix(
        "annekoic", "eɪntʃˈoʊɪk", "ˌænɪkˈoʊɪk",
        "Read with a CH. The ch is a hard k."),
    "cochlear": Fix(
        "cocklear", "kˈɑːtʃlɪɹ", "kˈɑːklɪɹ",
        "Same CH error. Note 'cochlea' on its own is already correct."),
    "Cochrane": Fix(
        "Kockrun", "kˈɑːkɹeɪn", "kˈɑːkɹʌn",
        "Rhymed with 'rain'. The organisation is KOK-run."),
    "ginkgo": Fix(
        "ghinkgo", "dʒˈɪŋkɡoʊ", "ɡˈɪŋkɡoʊ",
        "Soft g: JINK-go. Should be a hard GINK-go."),
    "percept": Fix(
        "persept", "pɚsˈɛpt", "pˈɜːsɛpt",
        "Verb stress. As a noun it is PER-cept."),

    # Names. Check the native language rather than guessing at the English:
    #   espeak-ng -q --ipa -v tr "Oktay"      -> ɔktˈaj
    #   espeak-ng -q --ipa -v bg "Шакиров"   -> ʃakˈirof
    #   espeak-ng -q --ipa -v ja "こころ"        -> ko̞kˈo̞ɺo̞
    # English defaults got the stress wrong on all three, which on an author
    # credit is the one place a listener is certain to notice.
    "Oktay": Fix(
        "ahk-tie", "ˈɑːkteɪ", "ˈɑːktˈaɪ",
        "Turkish. Was OCK-tay, rhyming with day. It is ok-TIE."),
    "Shakirov": Fix(
        "sha-keyroff", "ʃˈækɪɹˌɑːv", "ʃˈɑːkˈiːɹɔf",
        "Bulgarian. Was SHACK-ir-ov. It is sha-KEE-rof, long ee, final f."),
    "Kokoro": Fix(
        "ko-kohro", "kəkˈɔːɹoʊ", "kˈoʊkˈoʊɹoʊ",
        "Japanese. Was kuh-KOR-oh with a schwa. Both o sounds are clear."),

    # Crypto book (2026-10-20). Measured with espeak-ng en-us.
    "Aretwo": Fix(
        "Artoo", "æɹˈɛtwoʊ", "ˈɑːɹɾuː",
        "a-RET-wo. It is the R2 of R2-D2, a Quadriga alias account: AR-too."),
    "Deetwo": Fix(
        "Deetoo", "dˈiːtwoʊ", "dˈiːɾuː",
        "DEE-two-oh read as a word. It is the D2 of R2-D2: DEE-too."),
    "memecoin": Fix(
        "meemcoin", "mˈɛmɪkˌɔɪn", "mˈiːmkɔɪn",
        "MEM-i-coin. A meme is MEEM, so MEEM-coin."),
    "memecoins": Fix(
        "meemcoins", "mˈɛmɪkˌɔɪnz", "mˈiːmkɔɪnz",
        "Same error. Matching is whole-word, so the plural needs its own entry."),
    "Alameda": Fix(
        "Alla-meeda", "ɐlˈeɪmdə", "ˈæləmˈiːdə",
        "a-LAYM-da. Alameda Research is al-uh-MEE-duh."),
    "Khaled": Fix(
        "Kahlid", "kˈɑːld", "kˈɑːlɪd",
        "Collapsed to one syllable, KAHLD. DJ Khaled is KAH-lid."),
    "Goodrow": Fix(
        "Goodro", "ɡˈʊdɹaʊ", "ɡˈʊdɹoʊ",
        "Rhymes with cow. Cristos Goodrow (YouTube) is GOOD-roh."),
    "Akon": Fix(
        "A-kon", "ˈækən", "ˈeɪkˈɑːn",
        "AK-en. The singer is AY-kahn."),

    # Job search book (2026-11-11). Measured with espeak-ng en-us.
    # The lexicon is applied everywhere, so a manuscript that has this entry
    # can never use "resume" as a verb ("resume the search"): write
    # "continue" or "pick up" instead.
    "resume": Fix(
        "rezzumay", "ɹᵻzˈuːm", "ɹˈɛzjuːmˌeɪ",
        "Read as the verb, rih-ZOOM. The document is REZ-yoo-may."),
    "resumes": Fix(
        "rezzumays", "ɹᵻzˈuːmz", "ɹˈɛzjuːmˌeɪz",
        "Same error. Matching is whole-word, so the plural needs its own entry."),
    "Preptel": Fix(
        "Prepptel", "pɹɪptˈɛl", "pɹˈɛptəl",
        "prip-TEL, stress on the end. The company is PREP-tel."),

    # Diogenes book (2026-11-22). Measured with espeak-ng en-us. Greek
    # names: espeak reads them as English spelling and gets most wrong.
    "Diogenes": Fix(
        "dye-odgineez", "dɪˈoʊdʒiːnz", "dˈaɪˈɑːdʒɪnˌiːz",
        "Three syllables, dih-OH-jeenz. It is dye-ODJ-ih-neez. In the subtitle."),
    "Plato": Fix(
        "Playto", "plˈɑːɾoʊ", "plˈeɪɾoʊ",
        "PLAH-toh. In English it is PLAY-toh."),
    "Plato's": Fix(
        "Playto's", "plˈɑːɾoʊz", "plˈeɪɾoʊz",
        "Same error; the possessive is a separate whole word."),
    # Applied everywhere: a later book that says "crates" (boxes) must move
    # this entry into its own recipe or write "boxes".
    "Crates": Fix(
        "Krayteez", "kɹˈeɪts", "kɹˈeɪɾiːz",
        "The word for boxes. The philosopher is KRAY-teez."),
    "Sinope": Fix(
        "sih-nohpee", "sˈɪnoʊp", "sˈɪnˈoʊpiː",
        "Two syllables, SIN-ope. The city is sih-NOH-pee."),
    "Antisthenes": Fix(
        "an-tisthineez", "ˌæntɪsθˈiːnz", "æntˈɪsθɪnˌiːz",
        "Stress on the end, ant-iss-THEENZ. It is an-TISS-thih-neez."),
    "Xeniades": Fix(
        "zeh-nyadeez", "zˈiːnɪˌeɪdz", "zˈeɪnˈaɪɐdˌiːz",
        "ZEE-nee-aydz. It is zeh-NYE-uh-deez."),
    # Wikipedia gives lay-UR-shee-əs, four syllables (checked 2026-11-23);
    # the first fix, "Lay-urshus", dropped the ee and was re-rendered.
    "Laertius": Fix(
        "lay-ursheeus", "lˈɛɹɾɪəs", "lˈeɪˈɜːʃiːəs",
        "LAIR-dee-us. It is lay-UR-shee-us."),
    "Menippus": Fix(
        "meh-nippus", "mˈɛnɪpəs", "mˈɛnˈɪpəs",
        "MEN-ip-us. It is meh-NIP-us."),
    "Gilovich": Fix(
        "Gillovitch", "dʒaɪlˈoʊvɪtʃ", "ɡˈɪləvˌɪtʃ",
        "Soft g, jy-LOH-vich. Thomas Gilovich is GILL-uh-vitch."),
    "Isthmus": Fix(
        "Issmus", "ˈɪsθməs", "ˈɪsməs",
        "Sounds the th. The word is ISS-mus."),
    "drachmas": Fix(
        "drakmuz", "dɹˈætʃməz", "dɹˈækmʌz",
        "DRATCH-muz. The ch is a k: DRAK-muz."),
    "nomisma": Fix(
        "noh-mizmah", "nˈɑːmɪsmə", "nˈoʊmˈɪzmə",
        "NAH-mis-muh. Greek: noh-MIZ-mah."),

    # Sleep book, Shut Up, Brain (2026-12-10). Measured with espeak-ng en-us.
    "Kleitman": Fix(
        "Klightman", "klˈeɪtmən", "klˈaɪtmən",
        "KLAYT-man. Unverified either way (no source gives it); the ei is read as in Klein, KLITE-man."),
    "Kleitman's": Fix(
        "Klightman's", "klˈeɪtmənz", "klˈaɪtmənz",
        "Same error; the possessive is a separate whole word."),
    "Borbely": Fix(
        "Bor-baylee", "bˈɔːɹbli", "bˈɔːɹbˈeɪliː",
        "Two syllables, BORB-lee. Alexander Borbély is BOR-bay-lee."),
    "Rafinesque": Fix(
        "Raff-inesk", "ɹˌæfaɪnˈɛsk", "ɹˈæfɪnˈɛsk",
        "raf-eye-NESK. The naturalist (Rafinesque Hall, Mammoth Cave) is RAF-ih-nesk."),
    "Espie": Fix(
        "Esspee", "ɛspˈaɪ", "ˈɛspiː",
        "ess-PIE. Colin Espie (Glasgow) is ESS-pee."),
    "benzodiazepines": Fix(
        "benzo-dye-azzapeens", "bˈɛnzoʊdˌɪeɪzpˌaɪnz", "bˈɛnzoʊdˈaɪˈæzɐpˌiːnz",
        "Garbled, BEN-zoh-dih-ayz-pines. It is ben-zoh-dye-AZ-uh-peenz."),
    "apnea": Fix(
        "appnia", "ɐpnˈiə", "ˈæpniə",
        "Stress on the second syllable, uh-PNEE-uh. American: AP-nee-uh."),
}

# Checked and deliberately NOT fixed. Kept here so nobody 'fixes' them later.
LEAVE_ALONE: dict[str, str] = {
    "tinnitus": "tˈɪnɪɾəs, the standard American pronunciation. The medial t "
                "is a flap, which is correct in en-us and is what any US "
                "dictionary gives.\n\n"
                "DO NOT 'fix' the flap. It was tried: a distributor's reviewer "
                "flagged the word, the flap was assumed to be the cause, and "
                "respelling it as 'tinnituss' produced tˈɪnɪtˌʌs - a stressed "
                "final syllable, TIN-ih-TUSS - which is audibly worse than what "
                "it replaced and was flagged again. No en-us respelling reaches "
                "tˈɪnɪtəs; espeak flaps it regardless, and the [[phoneme]] escape "
                "does not help either. en-gb gives it correctly, so rendering "
                "with lang='en-gb' is the only lever that works - at the cost "
                "of British phonemes for every other word in the utterance.",
    "Beethoven": "bˈeɪtoʊvən is already correct. Every respelling tried was "
                 "worse: 'Baytohven' turns the hard t into an American flap "
                 "(BAY-doh-ven) and hyphenated forms add a second stress. "
                 "When a listener says Beethoven sounds wrong, check the word "
                 "*before* it - it was 'Ludwig' - and check the speed.",
    "Jastreboff": "dʒˈæstɹɪbˌɔf. The Polish would be 'ya-', but he has "
                  "published in English for decades and clinicians say the J.",
    "cochlea": "kˈɑːkliːə. Correct, unlike 'cochlear'.",
    "audiologist": "ˌɔːdɪˈoʊlədʒˌɪst. Correct.",
    "a.m.": "'three a.m.' gives θɹˈiː ˌeɪˈɛm, which reads naturally.",
}


def say(text: str) -> str:
    """Manuscript text in, synthesiser text out.

    Matching is **case-insensitive, with the original case preserved**. It was
    two case-sensitive passes, and that shipped a real defect: the lexicon key
    `ginkgo` replaced the lowercase occurrences and silently missed the
    sentence-initial `Ginkgo`, so one chapter said "GINK-go" three times and
    "JINK-go" three times. A word at the start of a sentence is exactly where
    a listener notices.
    """
    def one(word: str, respell: str, s: str) -> str:
        def repl(m: re.Match) -> str:
            found = m.group(0)
            if found.isupper():
                return respell.upper()
            if found[0].isupper():
                return respell[0].upper() + respell[1:]
            return respell.lower()
        return re.sub(rf"\b{re.escape(word)}\b", repl, s, flags=re.IGNORECASE)

    for word, fix in LEXICON.items():
        text = one(word, fix.respell, text)
    return text


# Vowel symbols espeak emits. A run of them is one syllable nucleus.
_IPA_VOWELS = "aeiou\u026a\u028a\u025b\u0254\u00e6\u028c\u0251\u0259\u025c\u0250o\u028f\u00f8y\u0268\u0289\u026f\u0264\u0275\u0153\u0276\u0252"


def syllables(text: str) -> int:
    """Syllable count, for measuring *perceived* tempo.

    Words per minute is a poor proxy for how fast narration sounds, because it
    ignores word length. Two chapters of the same book measured an identical
    192 wpm but 4.07 and 4.24 syllables per second, because one used shorter
    words - and the slower one was audibly slower. Syllables per second is the
    metric that matches the ear.

    Counted from espeak's phonemes when it is available, since that is what the
    synthesiser itself will say. Falls back to a vowel-group heuristic on the
    spelling, which is close enough for a rate measurement.
    """
    phonemes = ipa(text)
    if phonemes:
        return len(re.findall(f"[{_IPA_VOWELS}]+", phonemes))
    return max(1, len(re.findall(r"[aeiouy]+", text.lower())))


def ipa(text: str) -> str:
    """What espeak will hand the model. Empty string if espeak is missing."""
    if not shutil.which("espeak-ng"):
        return ""
    return subprocess.run(["espeak-ng", "-q", "--ipa", "-v", "en-us", text],
                          capture_output=True, text=True).stdout.strip()


def verify() -> list[str]:
    """Re-measure every entry. Returns a list of problems, empty if clean."""
    if not shutil.which("espeak-ng"):
        return ["espeak-ng not installed, cannot verify"]
    bad = []
    for word, fix in LEXICON.items():
        was, now = ipa(word), ipa(fix.respell)
        if was != fix.was:
            bad.append(f"{word}: espeak now gives {was!r}, "
                       f"lexicon recorded {fix.was!r}")
        if now != fix.now:
            bad.append(f"{word} -> {fix.respell}: now {now!r}, "
                       f"recorded {fix.now!r}")
        if now == was:
            bad.append(f"{word}: respelling changes nothing")
    return bad


# Words worth a look in any manuscript: proper nouns, and the technical terms
# that recur in health writing. `check` reports what espeak does with each one
# found, so a human can judge. It cannot know what is *right* - only a person
# who knows the word can - so it reports rather than asserts.
def check(text: str) -> list[tuple[str, str, bool]]:
    """Return (word, ipa, is_handled) for unusual words found in `text`."""
    words = set(re.findall(r"\b[A-Za-z][A-Za-z'-]{3,}\b", text))
    interesting = {
        w for w in words
        if (w[0].isupper() and w.lower() not in _COMMON) or len(w) > 11
    }
    known = {k.lower() for k in LEXICON} | {k.lower() for k in LEAVE_ALONE}
    return sorted((w, ipa(w), w.lower() in known) for w in interesting)


_COMMON = {
    "the", "this", "that", "these", "those", "there", "then", "they", "their",
    "what", "when", "where", "which", "while", "with", "would", "your", "you",
    "and", "but", "for", "not", "now", "one", "two", "three", "four", "five",
    "six", "seven", "eight", "nine", "ten", "here", "have", "has", "had",
    "because", "before", "after", "about", "every", "most", "some", "something",
    "nothing", "anything", "everything", "chapter", "conclusion", "introduction",
}
