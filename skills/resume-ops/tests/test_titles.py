#!/usr/bin/env python3
"""A title is copied from the record, never paraphrased (2.8.3).

The defect: a page named a role the candidate never held. The record ran
warehouse associate, Warehouse Lead, then Shift Supervisor, and the summary
called the middle role a "receiving lead", read off the bullet "led a receiving
team of 12". An invented title is a factual misstatement on a document the
candidate sends, and a background check returns the formal title [S81, S83].

These tests fail if the rule leaves the instructions, or if the check stops
catching a title the candidate's roles do not hold.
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

# The summary line under test, and the page it sits on. The title line carries
# the parser-safe form of the record's title, with the same words reordered.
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


class ATitleReadOffTheDuties(unittest.TestCase):
    def test_it_fails(self):
        self.assertEqual(titles_flagged(page(BAD)),
                         [("title not in the record", "receiving lead")])

    def test_it_fails_with_no_record_too(self):
        """The roles on the page carry the check when no record is given."""
        self.assertEqual(titles_flagged(page(BAD), record=""),
                         [("title not in the record", "receiving lead")])

    def test_the_record_title_passes(self):
        self.assertFalse(titles_flagged(page(GOOD)))
        self.assertFalse(titles_flagged(page(GOOD), record=""))

    def test_the_finding_names_its_source(self):
        self.assertEqual(dr.basis("title not in the record"), "[S81, S83]")
        self.assertEqual(dr.basis("title word not in the record"), "[S81, S83]")


class WhatIsNotATitleClaim(unittest.TestCase):
    def test_a_role_noun_on_its_own_describes_the_work(self):
        for said in ("Picked, packed and received freight, and moved up to lead after two years.",
                     "Supervisor of a 32-person second shift on Manhattan WMS.",
                     "Runs a second shift and reports to the site supervisor."):
            self.assertFalse(titles_flagged(page(said)), said)

    def test_a_plural_names_other_people(self):
        said = "Trained 38 associates and 4 shift leads on Manhattan WMS scanners."
        self.assertFalse(titles_flagged(page(said)), said)

    def test_an_adjective_in_front_of_a_real_title_passes(self):
        said = ("Shift supervisor who opened a cross-dock. Former warehouse lead at Cedarline "
                "Freight, where the receiving team ran 11 associates.")
        self.assertFalse(titles_flagged(page(said)), said)

    def test_a_shorter_form_of_the_same_title_passes(self):
        """"Shift supervisor" uses only words the record's title holds."""
        said = ("Operations supervisor on second shift. Shift supervisor at Cedarline Freight since "
                "2022, after three years as a warehouse lead.")
        self.assertFalse(titles_flagged(page(said)), said)

    def test_certifications_are_not_titles(self):
        """"Forklift Operator" is a card, not a job."""
        self.assertFalse(titles_flagged(page(GOOD, certs=True)))


class ThePostingsTitleLanguage(unittest.TestCase):
    def test_it_opens_the_summary(self):
        """The opening phrase is the posting's words by rule, so it is left alone."""
        said = "Operations supervisor who runs a second shift and opened a cross-dock in 2022."
        self.assertFalse(titles_flagged(page(said)), said)

    def test_it_reaches_no_other_line(self):
        said = ("Shift supervisor who opened a cross-dock in 2022. Operations supervisor at "
                "Cedarline Freight on second shift.")
        self.assertEqual(titles_flagged(page(said)),
                         [("title not in the record", "operations supervisor")])


class TheTitleLineAgainstTheRecord(unittest.TestCase):
    def test_the_parser_safe_reorder_passes(self):
        """The same words, moved in front, with no punctuation [L01]."""
        self.assertFalse(titles_flagged(page(GOOD, "Distribution Center Shift Supervisor")))

    def test_a_word_the_record_never_used_fails(self):
        flagged = titles_flagged(page(GOOD, "Distribution Center Operations Manager"))
        self.assertEqual(flagged, [("title word not in the record", "Operations, Manager")])

    def test_it_needs_a_record(self):
        """With no record there is nothing to read the title line against."""
        self.assertFalse(titles_flagged(page(GOOD, "Distribution Center Operations Manager"),
                                        record=""))


class TitleParts(unittest.TestCase):
    def test_a_title_turns_on_its_noun(self):
        for title, noun in (("Warehouse Lead", "lead"),
                            ("Shift Supervisor, Distribution Center", "supervisor"),
                            ("Distribution Center Shift Supervisor", "supervisor"),
                            ("Director of Nursing", "director"),
                            ("Vice President of Operations", "president"),
                            ("Controller", "controller")):
            self.assertEqual(dr.title_noun(dr.title_words(title)[0]), noun, title)

    def test_the_record_gives_up_its_role_lines(self):
        self.assertEqual(dr.record_roles(RECORD),
                         ["Shift Supervisor, Distribution Center", "Warehouse Lead",
                          "Warehouse Associate"])


class TheFixturePage(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        self.json = self.dir / "src.json"
        self.json.write_text(json.dumps({"name": "Dana Reyes", "blocks": BLOCKS}), encoding="utf-8")

    def test_it_has_no_title_findings(self):
        """BLOCKS is a correct page: a check that fires on it is wrong."""
        self.assertFalse(titles_flagged(dr.load(self.json), record=""))

    def test_it_reads_the_record_from_a_file(self):
        record = self.dir / "career-record.txt"
        record.write_text(RECORD, encoding="utf-8")
        self.assertEqual(dr.record_roles(dr.load_record([record])),
                         ["Shift Supervisor, Distribution Center", "Warehouse Lead",
                          "Warehouse Associate"])
        self.assertEqual(dr.parse_args(["r.json", "--record", str(record)])[1]["record"],
                         [str(record)])


class TheRuleIsStated(unittest.TestCase):
    def read(self, name):
        return (ROOT / name).read_text(encoding="utf-8")

    def test_the_summary_rules_say_it(self):
        body = re.search(r"^## The summary\s*$(.*?)(?=^## )", self.read("references/writing.md"),
                         re.M | re.S).group(1)
        for needed in ("A title is copied, never paraphrased",
                       "the title the record states, word for word",
                       "read off",
                       "A role noun on its own describes the work and claims no title",
                       "It opens the summary and reaches no other line on the page",
                       "it names each role in the record's words"):
            self.assertIn(needed, body, needed)

    def test_the_document_rules_say_it_holds_everywhere(self):
        body = self.read("references/document.md")
        self.assertIn("The candidate's real title, everywhere it appears.", body)
        self.assertIn("never paraphrased, shortened, generalized, or inferred from the duties", body)

    def test_hard_rule_one_says_it(self):
        body = self.read("SKILL.md")
        self.assertIn("A title is copied from the record word for word, everywhere it reaches the "
                      "page", body)
        self.assertIn("--record", body)

    def test_the_latitude_is_closed(self):
        """The two rules that let a title be paraphrased now except it."""
        body = self.read("references/writing.md")
        self.assertIn("A job title inside the sentence is the exception: it is copied as it stands",
                      body)
        self.assertIn("A title is the one thing never said in simpler form", body)


if __name__ == "__main__":
    unittest.main(verbosity=2)
