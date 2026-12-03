#!/usr/bin/env python3
"""Titles: copied from the record wherever a position is named (2.8.5).

The defect in 2.8.3: a page named a role the candidate never held. The record
ran warehouse associate, Warehouse Lead, then Shift Supervisor, and the summary
called the middle role a "receiving lead", read off the bullet "led a receiving
team of 12". An invented title is a factual misstatement on a document the
candidate sends, and a background check returns the formal title [S81, S83].

2.8.4 settles where the rule bites. Exact titles live in Experience. The summary
and the headline describe the work, so a role phrase there is a descriptor and
passes whatever the formal title was; it fails only where a word puts it forward
as a position ("as a warehouse lead", "moved up to receiving lead").

These tests fail if the rule leaves the instructions, if a descriptor starts
failing, or if the check stops catching a position the record does not hold.
"""
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, __import__("os").path.dirname(__file__))
from fixtures import BLOCKS, ROOT, SCRIPTS  # noqa: E402

sys.path.insert(0, str(SCRIPTS))
import draft_review as dr  # noqa: E402

# Hollis Nakamura's career record: a promotion track at one employer, with the
# title written the way a record writes it, qualifier after a comma.
RECORD = """HOLLIS NAKAMURA
Fresno, CA | (559) 555-0148 | hollis.nakamura@example.com

EXPERIENCE

Cedarline Freight, Fresno, CA
Shift Supervisor, Distribution Center | Jan 2022 to Present
- Supervise 32 associates on second shift in a 380,000-square-foot building.
- Opened the Madera cross-dock in March 2022 and brought on-time shipping from 81% to 97%.

Warehouse Lead | May 2018 to Dec 2021
- Led a receiving team of 11 and set its daily putaway plan.
- Trained 38 new associates on Manhattan WMS scanners and putaway rules.

Warehouse Associate | Jun 2016 to Apr 2018
- Picked, packed and received freight, and moved up to lead after two years.

CERTIFICATIONS
Forklift Operator, sit-down and reach truck, 2017
"""

# Tamsin Okonkwo's record, written as a register: a pipe table with the dates
# first, the title in no fixed column, and an id cell that is not a title.
TABLE_RECORD = """# Capabilities register

| Dates | Firm | Role | Place | Reference |
|---|---|---|---|---|
| 2009 - 2010 | CincyTech | Communication Strategist (an internship) | Cincinnati | CT-2009-ARC |
| 2014 - 2021 | Alterra | Director of Creative Strategy | Chicago | ALT-2014-ARC |
"""

BAD = ("Operations supervisor who opened a new cross-dock and brought it to 97% on-time shipping in "
       "five months. Moved up at Cedarline Freight from warehouse associate to receiving lead to "
       "supervisor of a 32-person second shift.")
GOOD = BAD.replace("receiving lead", "Warehouse Lead")


def page(summary=GOOD, top_title="Distribution Center Shift Supervisor", certs=False):
    blocks = [
        ("para", "Hollis Nakamura"),
        ("para", "Fresno, CA | (559) 555-0148 | hollis.nakamura@example.com"),
        ("header", "Summary"),
        ("para", summary),
        ("header", "Experience"),
        dr.role_block(top_title, "Cedarline Freight", "Fresno", "CA", "Jan 2022", "Present"),
        ("bullet", "Supervise 32 associates on second shift in a 380,000-square-foot building."),
        dr.role_block("Warehouse Lead", "Cedarline Freight", "Fresno", "CA", "May 2018", "Dec 2021"),
        ("bullet", "Led a receiving team of 11 and set its daily putaway plan."),
        ("bullet", "Trained 38 new associates on Manhattan WMS scanners and putaway rules."),
        dr.role_block("Warehouse Associate", "Cedarline Freight", "Fresno", "CA", "Jun 2016", "Apr 2018"),
        ("bullet", "Picked, packed and received freight."),
    ]
    if certs:
        blocks += [("header", "Certifications"),
                   ("para", "Forklift Operator, sit-down and reach truck, 2017")]
    return blocks


def titles_flagged(blocks, record=RECORD):
    """The title findings on a page, as (rule, hit)."""
    fails, _reviews = dr.review(blocks, record=record)
    return [(name, hit) for _n, name, hit, _fix in fails if name.startswith("title")]


def summary_hits(line, record=RECORD):
    """The title findings on one summary line, which is descriptor territory."""
    return dr.title_hits(line, dr.Titles([], record), descriptors=True)


class APositionTheRecordDoesNotHold(unittest.TestCase):
    def test_a_title_read_off_the_duties_fails(self):
        self.assertEqual(titles_flagged(page(BAD)),
                         [("title not in the record", "receiving lead")])

    def test_it_fails_with_no_record_too(self):
        """The roles on the page carry the check when no record is given."""
        self.assertEqual(titles_flagged(page(BAD), record=""),
                         [("title not in the record", "receiving lead")])

    def test_the_record_title_passes(self):
        self.assertFalse(titles_flagged(page(GOOD)))
        self.assertFalse(titles_flagged(page(GOOD), record=""))

    def test_a_named_position_is_read_whatever_else_the_record_holds(self):
        """A role word counts in the summary even when no title of theirs ends
        on it, or "receiving lead" would pass for anyone with no Lead role."""
        self.assertEqual(summary_hits("Moved up to receiving lead after two years.", TABLE_RECORD),
                         ["receiving lead"])

    def test_the_intro_words(self):
        for line in ("Worked as a brand strategist at Alterra.",
                     "Promoted to creative strategist in 2016.",
                     "Went from brand strategist to group planner in 2016."):
            self.assertTrue(summary_hits(line, TABLE_RECORD), line)

    def test_the_finding_names_its_source(self):
        self.assertEqual(dr.basis("title not in the record"), "[S81, S83]")
        self.assertEqual(dr.basis("title word not in the record"), "[S81, S83]")


class TheSummaryIsDescriptorTerritory(unittest.TestCase):
    """The owner's own lines. A descriptor says what the work was, whatever the
    formal title was, so these pass."""

    def test_a_descriptor_passes_though_the_formal_title_differs(self):
        line = ("Brand and creative strategist with 16 years building brands from customer research "
                "for SC Johnson, P&G, Marriott, Disney, and Alterra.")
        self.assertFalse(summary_hits(line, TABLE_RECORD), line)

    def test_a_descriptor_for_work_in_no_title_passes(self):
        line = ("AI enablement leader who has spent the last decade teaching teams and clients new "
                "ways to work.")
        self.assertFalse(summary_hits(line, TABLE_RECORD), line)

    def test_a_descriptor_after_a_conjunction_passes(self):
        for line in ("Marketing leader and brand strategist with 16 years in consumer goods.",
                     "Creative strategy leader for consumer brands.",
                     "Communication strategist who built the research practice."):
            self.assertFalse(summary_hits(line, TABLE_RECORD), line)

    def test_the_posting_title_language_passes_anywhere_in_the_summary(self):
        """2.8.3 exempted the opening phrase only. The ruling needs no exemption."""
        line = ("Shift supervisor who opened a cross-dock in 2022. Operations supervisor at "
                "Cedarline Freight on second shift.")
        self.assertFalse(titles_flagged(page(line)), line)


class WhatIsNotATitleClaim(unittest.TestCase):
    def test_a_role_noun_on_its_own_describes_the_work(self):
        for said in ("Picked, packed and received freight, and moved up to lead after two years.",
                     "Supervisor of a 32-person second shift on Manhattan WMS.",
                     "Runs a second shift and reports to the site supervisor."):
            self.assertFalse(titles_flagged(page(said)), said)

    def test_a_plural_names_other_people(self):
        said = "Trained 38 associates and 4 shift leads on Manhattan WMS scanners."
        self.assertFalse(titles_flagged(page(said)), said)

    def test_someone_elses_job_is_left_alone_and_the_verb_decides(self):
        """Not the determiner: "worked as the operations lead" is the
        candidate's, "reports to the site supervisor" is their manager's."""
        t = dr.Titles([], RECORD)
        for line in ("Runs a second shift and reports to the site supervisor.",
                     "Reported to the site supervisor and ran the second shift.",
                     "Briefed the operations lead every Monday on the week's volume.",
                     "Promoted to shift supervisor in 2022 and now reports to the site director."):
            self.assertFalse(dr.title_hits(line, t, descriptors=True), line)
            self.assertFalse(dr.title_hits(line, t), line)

    def test_a_claim_behind_the_is_still_read(self):
        """2.8.4 skipped any phrase behind a determiner, which let a real claim
        through: "worked as the operations lead" is a position, not a mention."""
        for line in ("Worked as the operations lead for Cedarline Freight.",
                     "Worked as an operations lead for Cedarline Freight.",
                     "Hired as the receiving lead in 2019."):
            self.assertTrue(summary_hits(line), line)
        for line in ("Worked as the warehouse lead for Cedarline Freight.",
                     "Promoted to shift supervisor at Cedarline Freight in 2022."):
            self.assertFalse(summary_hits(line), line)

    def test_the_headline_is_the_one_title_that_may_flex(self):
        """It names what the candidate does now, so it is never read against
        the record."""
        blocks = [("para", "Hollis Nakamura"),
                  ("para", "AI Enablement Leader for Distribution Operations"),
                  ("para", "Fresno, CA | (559) 555-0148 | hollis.nakamura@example.com")] + page()[2:]
        self.assertFalse(titles_flagged(blocks))
        for headline in ("Receiving Lead and Distribution Generalist",
                         "Operations Supervisor, Distribution"):
            bl = list(blocks)
            bl[1] = ("para", headline)
            self.assertFalse(titles_flagged(bl), headline)

    def test_an_adjective_in_front_of_a_real_title_passes(self):
        said = ("Shift supervisor who opened a cross-dock. Worked as a former warehouse lead at "
                "Cedarline Freight, where the receiving team ran 11 associates.")
        self.assertFalse(titles_flagged(page(said)), said)

    def test_a_shorter_form_of_the_same_title_passes(self):
        """"shift supervisor" uses only words the record's title holds."""
        self.assertFalse(summary_hits("Promoted to shift supervisor at Cedarline Freight in 2022."))

    def test_certifications_are_not_titles(self):
        """"Forklift Operator" is a card, not a job."""
        self.assertFalse(titles_flagged(page(GOOD, certs=True)))


class ExperienceStaysStrict(unittest.TestCase):
    def test_the_earlier_career_line_is_experience(self):
        """That line is work history, so it needs no intro word to be read."""
        titles = dr.Titles([], RECORD)
        self.assertEqual(
            dr.title_hits("Earlier career: Receiving Lead at Cedarline Freight, 2014 to 2016.",
                          titles), ["receiving lead"])
        self.assertFalse(
            dr.title_hits("Earlier career: Warehouse Associate at Cedarline Freight, 2016 to 2018.",
                          titles))

    def test_the_parser_safe_reorder_passes(self):
        """The same words, moved in front, with no punctuation [L01]."""
        self.assertFalse(titles_flagged(page(GOOD, "Distribution Center Shift Supervisor")))

    def test_a_word_the_record_never_used_fails(self):
        flagged = titles_flagged(page(GOOD, "Distribution Center Operations Manager"))
        self.assertEqual(flagged, [("title word not in the record", "Operations, Manager")])

    def test_the_title_line_check_needs_a_record(self):
        self.assertFalse(titles_flagged(page(GOOD, "Distribution Center Operations Manager"),
                                        record=""))


class ReadingTheRecord(unittest.TestCase):
    def test_a_role_line_record(self):
        self.assertEqual(dr.record_roles(RECORD),
                         ["Shift Supervisor, Distribution Center", "Warehouse Lead",
                          "Warehouse Associate"])

    def test_a_pipe_table_record_with_the_dates_first(self):
        """The title sits in no fixed column, and a date, a place and an id cell
        are not titles. A trailing aside comes off."""
        self.assertEqual(dr.record_roles(TABLE_RECORD),
                         ["Communication Strategist", "Director of Creative Strategy"])

    def test_a_title_turns_on_its_noun(self):
        for title, noun in (("Warehouse Lead", "lead"),
                            ("Shift Supervisor, Distribution Center", "supervisor"),
                            ("Distribution Center Shift Supervisor", "supervisor"),
                            ("Director of Nursing", "director"),
                            ("Vice President of Operations", "president"),
                            ("Controller", "controller")):
            self.assertEqual(dr.title_noun(dr.title_words(title)[0]), noun, title)


class TheReportSaysWhatItRead(unittest.TestCase):
    """A record it cannot parse fell back to the page in silence through 2.8.3,
    so every title finding pointed at the wrong thing."""

    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())

    def written(self, name, text):
        f = self.dir / name
        f.write_text(text, encoding="utf-8")
        return f

    def test_no_record(self):
        said = " ".join(dr.titles_read_from([], ""))
        self.assertIn("read against the roles on this page", said)

    def test_a_record_it_read(self):
        said = " ".join(dr.titles_read_from(["r.md"], TABLE_RECORD))
        self.assertIn("read against the record", said)
        self.assertIn("Director of Creative Strategy", said)

    def test_a_record_it_could_not_read_says_so(self):
        said = " ".join(dr.titles_read_from(["notes.md"], "Notes with no work history at all.\n"))
        self.assertIn("THE RECORD GAVE NO TITLES", said)
        self.assertIn("read against the roles on this", said)

    def test_the_record_loads_from_a_file(self):
        f = self.written("register.md", TABLE_RECORD)
        self.assertEqual(dr.record_roles(dr.load_record([f])),
                         ["Communication Strategist", "Director of Creative Strategy"])
        self.assertEqual(dr.parse_args(["r.json", "--record", str(f)])[1]["record"], [str(f)])


class TheFixturePage(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        self.json = self.dir / "src.json"
        self.json.write_text(json.dumps({"name": "Dana Reyes", "blocks": BLOCKS}), encoding="utf-8")

    def test_it_has_no_title_findings(self):
        """BLOCKS is a correct page: a check that fires on it is wrong."""
        self.assertFalse(titles_flagged(dr.load(self.json), record=""))


class TheRuleIsStated(unittest.TestCase):
    def read(self, name):
        return (ROOT / name).read_text(encoding="utf-8")

    def test_the_summary_rules_say_it(self):
        body = re.search(r"^## The summary\s*$(.*?)(?=^## )", self.read("references/writing.md"),
                         re.M | re.S).group(1)
        for needed in ("The summary is descriptor territory",
                       "The exact titles live in Experience",
                       "take the shape of a job title for a role the candidate did not hold",
                       "puts the phrase forward as a position",
                       "read off",
                       "A role noun on its own still describes the work",
                       "it names each role in the record's words"):
            self.assertIn(needed, body, needed)

    def test_the_opening_phrase_exemption_is_gone(self):
        body = self.read("references/writing.md")
        self.assertNotIn("reaches no other line on the page", body)
        self.assertNotIn("A title is copied, never paraphrased", body)

    def test_the_document_rules_place_titles_in_experience(self):
        body = self.read("references/document.md")
        self.assertIn("The candidate's real title, wherever a position is named.", body)
        self.assertIn("never paraphrased, shortened, generalized, or inferred from the duties", body)
        self.assertIn("Every title in Experience is the record's", body)
        self.assertIn("the one role title on the page that may flex to the target", body)
        self.assertIn("never read against the record", body)

    def test_hard_rule_one_says_it(self):
        body = self.read("SKILL.md")
        self.assertIn("A title is copied from the record word for word wherever a position is named",
                      body)
        self.assertIn("--record", body)

    def test_the_latitude_is_closed(self):
        """The two rules that let a title be paraphrased now except a position."""
        body = self.read("references/writing.md")
        self.assertIn("A position named in the sentence is the exception", body)
        self.assertIn("A position the candidate held is the one thing never said in simpler form",
                      body)


class SkillsSitsUnderTheSummary(unittest.TestCase):
    def read(self, name):
        return (ROOT / name).read_text(encoding="utf-8")

    def test_the_order_is_stated(self):
        body = self.read("references/document.md")
        order = re.search(r"^## Sections and order\s*$(.*?)(?=^One resume)", body,
                          re.M | re.S).group(1)
        heads = re.findall(r"^\d+\. (\w+)", order, re.M)
        self.assertEqual(heads, ["Contact", "Summary", "Skills", "Experience", "Education",
                                 "Certifications"])
        self.assertIn("**Summary, Skills, Experience, Education, Certifications,**", body)
        self.assertIn("Skills under the Summary, one line.", body)
        self.assertNotIn("Skills last, one line.", body)

    def test_the_reason_and_its_cost_are_both_written_down(self):
        body = self.read("references/document.md")
        self.assertIn("No source tests top against bottom,", body)
        self.assertIn("a recruiter never reaches it", body)
        self.assertIn("four lines of page one at the build's default type", body)

    def test_L05_still_holds(self):
        """Moving the block does not credit a skill that sits only in it."""
        body = self.read("references/document.md")
        self.assertIn("the proof stays in the bullets", body)
        self.assertIn("[L05]", self.read("references/readers.md"))

    def test_the_fixture_page_is_in_that_order(self):
        heads = [b["text"] for b in BLOCKS if b["kind"] == "header"]
        self.assertEqual(heads, ["Summary", "Skills", "Experience", "Education"])


# A real register holds more than one table. The roles table names the column
# the title sits in; the index of the work names none, and 2.8.5 read both --
# 37 cells where 13 were titles, and the descriptions' own nouns then failed
# ordinary bullet prose with 5 hard FAILs.
REGISTER = """# Capabilities register

## Roles

| Years | Firm | Title | City | Register ID |
| --- | --- | --- | --- | --- |
| 2009 - 2010 | CincyTech | Communication Strategist (an internship) | Cincinnati, OH | CT-2009-ARC |
| 2014 - 2021 | Alterra | Director of Creative Strategy | Chicago, IL | ALT-2014-ARC |

## Index of work

| ID | Name | Client | Firm | Year | Description | Outcome | Sources |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ALT-2019-WC | Wearcast launch | Wearcast | Alterra | 2019 | Built the business idea into a product and ran a turning workshop with the county open space's executive team | Brand positioning landed | C:\\work\\wearcast\\brief.docx |
| ALT-2020-OS | Open space rebrand | County Open Space | Alterra | 2020 | Ran the brand positioning work and briefed the county open space's executive team | Report filed | https://github.com/example/notes |
"""

# The ordinary prose 2.8.5 failed, with the junk title nouns it had invented
# ("idea", "workshop", "positioning", "product", "executive").
PROSE = [
    "Built a founder's idea into a product people paid for.",
    "Ran a quarterly workshop for 30 people in two cities.",
    "Rebuilt the launch positioning on 40 customer interviews.",
    "Shipped Wearcast's product page and cut bounce from 71% to 38%.",
    "Ran workshops with the county open space's executive team.",
]


def register_page(bullets=PROSE):
    blocks = [("para", "Tamsin Okonkwo"),
              ("para", "Chicago, IL | (312) 555-0170 | tamsin@example.com"),
              ("header", "Summary"),
              ("para", "Brand and creative strategist with 16 years building brands from customer research."),
              ("header", "Experience"),
              dr.role_block("Director of Creative Strategy", "Alterra", "Chicago", "IL",
                            "Jan 2014", "Dec 2021")]
    return blocks + [("bullet", b) for b in bullets]


class TheRecordHasMoreThanOneTable(unittest.TestCase):
    """2.8.6, D1. Passing --record at the register the reader was built for gave
    5 hard FAILs on ordinary prose, where the same page with no record gave
    none, so the documented usage made the page worse than leaving it off."""

    def test_only_the_roles_table_gives_titles(self):
        self.assertEqual(dr.record_roles(REGISTER),
                         ["Communication Strategist", "Director of Creative Strategy"])

    def test_the_prose_a_description_cell_used_to_fail_passes(self):
        self.assertFalse(titles_flagged(register_page(), record=REGISTER))

    def test_the_record_is_no_worse_than_no_record(self):
        """The point of the defect: --record has to help, or at least not hurt."""
        self.assertEqual(titles_flagged(register_page(), record=REGISTER),
                         titles_flagged(register_page(), record=""))

    def test_a_table_that_names_no_title_column_gives_none(self):
        self.assertEqual(dr.record_roles("""| ID | Name | Client | Year |
| --- | --- | --- | --- |
| A-1 | Wearcast launch | Wearcast | 2019 |
"""), [])

    def test_the_header_decides_which_cell_not_the_look_of_it(self):
        """A date, a place and an id sit in columns of their own, so none of
        them is read, and a title with no role word in it still is."""
        self.assertEqual(dr.record_roles("""| Dates | Firm | Position | Place | Reference |
|---|---|---|---|---|
| 2009 - 2010 | Harlow Mill | Owner | Dayton | HM-2009 |
"""), ["Owner"])

    def test_a_row_outside_a_table_with_a_title_column_is_not_read(self):
        for row in ("| 2009 - 2010 | CincyTech | Cincinnati | CT-2009-ARC |",
                    "|---|---|---|",
                    "| Dates | Firm | Place |"):
            self.assertEqual(dr.record_roles(row), [], row)

    def test_the_fallback_message_says_what_shape_to_write(self):
        said = " ".join(dr.titles_read_from(["register.md"], "no roles here"))
        self.assertIn("THE RECORD GAVE NO TITLES", said)
        self.assertIn("names the column the title sits in", said)


class ABulletDescribesTheWork(unittest.TestCase):
    """2.8.6, D2. The verb gate reached the summary and not the bullets, so one
    sentence passed in the summary and failed as a bullet."""

    SAID = ("Managed Wearcast's product build end to end, and ran workshops with the county "
            "open space's executive team.")

    def test_the_same_sentence_reads_the_same_in_both_places(self):
        t = dr.Titles([], RECORD)
        self.assertEqual(dr.title_hits(self.SAID, t, descriptors=True), [])
        self.assertFalse(titles_flagged(page(self.SAID)))
        blocks = page()
        blocks.append(("bullet", self.SAID))
        self.assertFalse(titles_flagged(blocks))

    def test_a_bullet_may_name_a_colleague(self):
        for said in ("Partnered with the brand director to launch the rebrand.",
                     "Briefed the plant manager on the week's volume.",
                     "Trained the incoming warehouse lead over six weeks."):
            blocks = page()
            blocks.append(("bullet", said))
            self.assertFalse(titles_flagged(blocks), said)

    def test_a_bullet_that_claims_a_position_still_fails(self):
        blocks = page()
        blocks.append(("bullet", "Promoted to receiving lead in 2019 and kept the putaway plan."))
        self.assertEqual(titles_flagged(blocks),
                         [("title not in the record", "receiving lead")])

    def test_the_earlier_career_line_is_still_read_whole(self):
        """It names positions outright, so it needs no intro word."""
        t = dr.Titles([], RECORD)
        self.assertEqual(
            dr.title_hits("Earlier career: Receiving Lead at Cedarline Freight, 2014 to 2016.", t),
            ["receiving lead"])


class ARoleWordInFrontOfANoun(unittest.TestCase):
    """2.8.6, D2. "the county open space's executive team" names a team, so the
    head of the phrase is "team" and no title is claimed."""

    def test_a_group_noun_takes_the_head(self):
        t = dr.Titles([], RECORD)
        for said in ("Ran workshops with the executive team every quarter.",
                     "Moved up to the lead position in 2019.",
                     "Sat on the supervisor board for two years."):
            self.assertFalse(dr.title_hits(said, t, descriptors=True), said)

    def test_a_role_word_in_front_of_another_is_read_with_it(self):
        """Not on its own, or "senior lead engineer" would fail as "senior
        lead"."""
        t = dr.Titles([], RECORD)
        self.assertEqual(dr.title_hits("Hired as a senior lead engineer in 2019.", t,
                                       descriptors=True), ["senior lead engineer"])

    def test_the_head_is_still_the_head_where_nothing_follows_it(self):
        t = dr.Titles([], RECORD)
        for said in ("Moved up to receiving lead after two years.",
                     "Worked as the operations lead for Cedarline Freight.",
                     "Hired as a receiving lead, second shift, in 2019."):
            self.assertTrue(dr.title_hits(said, t, descriptors=True), said)


class TheHeadlineExampleKeepsItsOwnRule(unittest.TestCase):
    """2.8.6, D6. The rule forbids claiming a level the candidate has not
    reached, and the example claimed one."""

    def test_the_example_does_not_break_the_sentence_it_illustrates(self):
        body = (ROOT / "references" / "document.md").read_text(encoding="utf-8")
        head = [ln for ln in body.splitlines() if "**headline** is optional" in ln][0]
        self.assertIn("claim a level or a scope the candidate has not reached", head)
        self.assertIn("AI Enablement Strategist", head)
        self.assertNotIn('today ("AI Enablement Leader")', head)


class TheSkillsLineStaysToOneRenderedLine(unittest.TestCase):
    """2.8.6, D3. The cost was stated as a flat four lines. On a real page it
    was six, because that candidate's Skills line wrapped to three."""

    def test_the_cost_depends_on_the_render(self):
        body = (ROOT / "references" / "document.md").read_text(encoding="utf-8")
        self.assertIn("the Skills line stays to one rendered line", body)
        self.assertIn("Every line it wraps to costs another", body)
        self.assertIn("a three-line Skills list took six", body)

    def test_a_check_enforces_it(self):
        body = (ROOT / "references" / "document.md").read_text(encoding="utf-8")
        self.assertIn("`widow_check.py` fails it when the render wraps it", body)
        self.assertIn("SKILLS_MAX_LINES",
                      (SCRIPTS / "widow_check.py").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
