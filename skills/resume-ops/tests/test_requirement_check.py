#!/usr/bin/env python3
"""requirement_check.py tests. The posting and the resume are invented."""
import datetime
import json
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fixtures import SCRIPTS, run, tiny_pdf, xpdf_run  # noqa: E402

sys.path.insert(0, str(SCRIPTS))
import requirement_check as rc  # noqa: E402

POSTING = """Source: https://boards.greenhouse.io/lakeshoreclinics/jobs/42
Title: Clinic Operations Manager
Location: Madison, WI
Pay: $80,000 - $95,000

About the role
You will run day-to-day operations for 4 outpatient clinics.

What you bring:
- 5+ years in outpatient clinic operations, including 2+ years supervising front desk staff
- Bachelor's degree in health administration or equivalent experience
- Hands-on experience with Epic scheduling and patient intake workflows
- Budget ownership for a multi-site operation. Lean training strongly preferred.

Nice to have
- Spanish fluency
- Experience with Cerner revenue cycle reporting
"""

NO_PREFERRED = """Title: Line Cook

Requirements
- 2+ years on a hot line
- Food handler permit
"""

RESUME = {"blocks": [
    {"kind": "name", "text": "Jordan Okafor"},
    {"kind": "contact", "text": "Madison, WI | 608-555-0142 | jordan@example.com"},
    {"kind": "header", "text": "Summary"},
    {"kind": "para", "text": "Clinic operations manager with 9 years running outpatient sites. Speaks "
                             "Spanish with patients and families every day."},
    {"kind": "header", "text": "Experience"},
    {"kind": "role", "title": "Clinic Operations Manager", "company": "Lakeview Family Medicine",
     "city": "Madison", "state": "WI", "start": "Mar 2019", "end": "Aug 2025"},
    {"kind": "bullet", "text": "Ran daily operations for 3 outpatient clinics with 42 staff and a $6M budget."},
    {"kind": "bullet", "text": "Rebuilt Epic scheduling templates and patient intake workflows, cutting "
                               "check-in time from 11 minutes to 4."},
    {"kind": "bullet", "text": "Supervised 18 front desk staff across 3 sites."},
    {"kind": "role", "title": "Front Desk Supervisor", "company": "Northside Pediatrics",
     "city": "Madison", "state": "WI", "start": "Jan 2016", "end": "Feb 2019"},
    {"kind": "bullet", "text": "Supervised 6 front desk staff and hired 12 of them."},
    {"kind": "header", "text": "Education"},
    {"kind": "para", "text": "BS, Health Administration | Lakeshore State University | 2015"},
    {"kind": "header", "text": "Skills"},
    {"kind": "para", "text": "Epic, Lean, Spanish"},
]}

TODAY = datetime.date(2026, 9, 1)


class Extraction(unittest.TestCase):
    def test_items_come_out_verbatim_and_numbered(self):
        q = rc.qualifications(POSTING)
        self.assertEqual(q["required"], [
            "5+ years in outpatient clinic operations, including 2+ years supervising front desk staff",
            "Bachelor's degree in health administration or equivalent experience",
            "Hands-on experience with Epic scheduling and patient intake workflows",
            "Budget ownership for a multi-site operation.",
        ])
        self.assertEqual(q["preferred"], ["Spanish fluency", "Experience with Cerner revenue cycle reporting",
                                          "Lean training strongly preferred."])

    def test_file_header_lines_and_duties_are_not_qualifications(self):
        q = rc.qualifications(POSTING)
        joined = " ".join(q["required"] + q["preferred"])
        self.assertNotIn("Madison", joined)
        self.assertNotIn("day-to-day", joined)

    def test_no_preferred_section_is_said_plainly(self):
        out = rc.build(self.write(NO_PREFERRED), today=TODAY)
        self.assertIn("No preferred section in this posting.", out)
        self.assertIn("| R2 | Required | Food handler permit |", out)

    def test_other_headings_are_read_the_same_way(self):
        for head in ("Required Skills & Experience", "Basic Qualifications:", "## What We're Looking For"):
            posting = f"Title: Line Cook\n\n{head}\n- Food handler permit\n\nPluses\n- Pastry work\n"
            q = rc.qualifications(posting)
            self.assertEqual((q["required"], q["preferred"]), (["Food handler permit"], ["Pastry work"]), head)

    def write(self, text, name="posting.md"):
        d = Path(tempfile.mkdtemp())
        p = d / name
        p.write_text(text, encoding="utf-8")
        return p


class WithResume(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        d = Path(tempfile.mkdtemp())
        cls.posting = d / "posting.md"
        cls.posting.write_text(POSTING, encoding="utf-8")
        cls.resume = d / "resume.json"
        cls.resume.write_text(json.dumps(RESUME), encoding="utf-8")
        cls.lines, cls.roles = rc.resume_lines(cls.resume)

    def status(self, item):
        return rc.check(item, self.lines, self.roles, TODAY)

    def test_a_role_bullet_makes_it_likely(self):
        status, proof, _n = self.status("Hands-on experience with Epic scheduling and patient intake workflows")
        self.assertEqual(status, "LIKELY")
        self.assertIn("role: Clinic Operations Manager @ Lakeview Family Medicine", proof[0][1])

    def test_summary_or_skills_only_is_weak(self):
        status, proof, notes = self.status("Spanish fluency")
        self.assertEqual(status, "WEAK")
        self.assertTrue({w for _t, w in proof} <= {"summary", "skills"}, proof)
        self.assertIn("AI graders may not credit", " ".join(notes))

    def test_nothing_shared_is_none(self):
        self.assertEqual(self.status("Experience with Cerner revenue cycle reporting")[0], "NONE")

    def test_years_come_from_role_dates(self):
        status, _p, notes = self.status(
            "5+ years in outpatient clinic operations, including 2+ years supervising front desk staff")
        self.assertEqual(status, "LIKELY")
        self.assertIn("9.7 years across all roles", notes[0])
        self.assertIn("since Jan 2016", notes[0])

    def test_too_few_years_is_none(self):
        status, _p, notes = self.status("12+ years in clinic operations")
        self.assertEqual(status, "NONE")
        self.assertIn("Asks for 12+ years", notes[0])

    def test_degree_is_checked_in_education(self):
        status, proof, _n = self.status("Bachelor's degree in health administration or equivalent experience")
        self.assertEqual(status, "LIKELY")
        self.assertEqual(proof[0][1], "education")
        status, _p, notes = self.status("Master's degree in health administration")
        self.assertEqual(status, "WEAK")
        self.assertIn("below the level asked", notes[0])

    def test_checklist_output(self):
        out = rc.build(self.posting, self.resume, today=TODAY)
        self.assertIn("word-overlap guess, not a grade", out)
        self.assertIn("| # | Type | Qualification | Status | Proof line (section) | Action |", out)
        self.assertIn("write into <role>", out)
        self.assertIn("## Required (4)", out)
        self.assertIn("## Preferred (3)", out)
        self.assertNotIn(chr(0x2014), out)

    def test_cli_writes_the_file(self):
        out_path = self.posting.parent / "checklist.md"
        code, out = run("requirement_check.py", self.posting, self.resume, "--out", out_path)
        self.assertEqual(code, 0, out)
        self.assertIn("not a grade", out)
        self.assertIn("| R1 | Required |", out_path.read_text(encoding="utf-8"))

    def test_cli_without_a_resume(self):
        code, out = run("requirement_check.py", self.posting)
        self.assertEqual(code, 0, out)
        self.assertIn("| # | Type | Qualification | Proof line (section) | Action |", out)


# Career notes, not a resume: evidence goes in, the resume comes out (2.2.0).
EVIDENCE = """# Career notes: Jordan Okafor

## Roles
Clinic Operations Manager, Lakeview Family Medicine, Madison, WI, Mar 2019 to Aug 2025
Front Desk Supervisor, Northside Pediatrics, Madison, WI, Jan 2016 to Feb 2019

## Lakeview Family Medicine

### Epic rebuild, 2021
We had long waits at every front desk.
Rebuilt the Epic scheduling templates and the patient intake workflow for all three clinics. Check-in time fell from 11 minutes to 4.

### Money
Owned the $6M operating budget for the three outpatient clinics, a multi-site operation.

### Front desk
- Supervised 18 front desk staff across 3 sites.
- Ran the weekly huddle.

## Northside Pediatrics
Supervised 6 front desk staff and hired 12 of them.

## Education
BS, Health Administration, Lakeshore State University, 2015

## Languages
Speaks Spanish with patients and families every day.
"""


def line_of(text, needle):
    for n, ln in enumerate(text.splitlines(), 1):
        if needle in ln:
            return n
    raise AssertionError(needle)


class Evidence(unittest.TestCase):
    """requirement_check.py reads evidence as well as a resume: it splits each
    file on its headings and returns, for each qualification, the best passages
    with the file, the heading and the line, so the builder opens only those."""

    @classmethod
    def setUpClass(cls):
        cls.dir = Path(tempfile.mkdtemp())
        cls.posting = cls.dir / "posting.md"
        cls.posting.write_text(POSTING, encoding="utf-8")
        cls.notes = cls.dir / "notes.md"
        cls.notes.write_text(EVIDENCE, encoding="utf-8")
        q = rc.qualifications(POSTING)
        cls.items = q["required"] + q["preferred"]
        cls.hits = rc.search_evidence(cls.items, [cls.notes])

    def hit(self, item):
        return self.hits[self.items.index(item)]

    def test_every_required_qualification_gets_file_heading_and_line(self):
        for item in rc.qualifications(POSTING)["required"]:
            found = self.hit(item)
            self.assertTrue(found, item)
            for h in found:
                self.assertEqual(h["file"], "notes.md")
                self.assertTrue(h["heading"], h)
                line = EVIDENCE.splitlines()[h["line"] - 1]
                self.assertIn(h["text"].split(".")[0][:30].lstrip("- "), line, (item, h))

    def test_the_passage_is_the_one_that_proves_it(self):
        epic = self.hit("Hands-on experience with Epic scheduling and patient intake workflows")[0]
        self.assertEqual(epic["line"], line_of(EVIDENCE, "Rebuilt the Epic scheduling"))
        self.assertIn("Epic rebuild, 2021", epic["heading"])
        self.assertIn("Lakeview Family Medicine", epic["heading"])
        budget = self.hit("Budget ownership for a multi-site operation.")[0]
        self.assertEqual(budget["line"], line_of(EVIDENCE, "Owned the $6M"))
        self.assertIn("Money", budget["heading"])
        degree = self.hit("Bachelor's degree in health administration or equivalent experience")[0]
        self.assertEqual(degree["line"], line_of(EVIDENCE, "BS, Health Administration"))

    def test_a_qualification_with_no_proof_has_no_passage_and_stays_listed(self):
        self.assertEqual(self.hit("Experience with Cerner revenue cycle reporting"), [])
        out = rc.build(self.posting, evidence=[self.notes], today=TODAY)
        self.assertIn("| P2 | Preferred | Experience with Cerner revenue cycle reporting |", out)
        self.assertIn("none found", out)

    def test_cli_with_evidence_and_no_resume(self):
        code, out = run("requirement_check.py", self.posting, "--evidence", self.notes)
        self.assertEqual(code, 0, out)
        self.assertIn("## Required (4)", out)
        for n in range(1, 5):
            self.assertIn(f"| R{n} | Required |", out)
        self.assertIn(f"notes.md, line {line_of(EVIDENCE, 'Rebuilt the Epic scheduling')}", out)
        self.assertIn("Epic rebuild, 2021", out)
        self.assertIn("## Evidence map", out)
        self.assertIn("read it all", out)

    def test_large_evidence_is_searched_and_nothing_is_dropped(self):
        big = self.dir / "record.md"
        filler = "\n".join(f"## Project {i}\nNotes on project {i}: site visits and a report.\n"
                           for i in range(900))
        big.write_text(filler + "\n" + EVIDENCE, encoding="utf-8")
        self.assertGreater(len(big.read_text(encoding="utf-8").splitlines()), rc.READ_WHOLE_LINES)
        out = rc.build(self.posting, evidence=[big], today=TODAY)
        self.assertIn("search it", out)
        self.assertEqual(len(re.findall(r"^\| [RP]\d+ \|", out, re.M)), len(self.items))
        epic = rc.search_evidence(self.items, [big])[2][0]
        text = big.read_text(encoding="utf-8")
        self.assertEqual(epic["line"], line_of(text, "Rebuilt the Epic scheduling"))

    def test_docx_and_text_evidence(self):
        from fixtures import BLOCKS, write_docx
        doc = write_docx(BLOCKS, self.dir / "old.docx")
        found = rc.search_evidence(["Rewired ladder logic on Allen-Bradley PLCs"], [doc])[0]
        self.assertTrue(found)
        self.assertEqual(found[0]["file"], "old.docx")
        self.assertIn("Keller Plastics", found[0]["heading"])
        txt = self.dir / "profile.txt"
        txt.write_text("EXPERIENCE\n\nLakeview Family Medicine\nRebuilt Epic scheduling templates.\n"
                       "\nEDUCATION\n\nBS, Health Administration\n", encoding="utf-8")
        found = rc.search_evidence(["Epic scheduling"], [txt])[0]
        self.assertEqual(found[0]["line"], 4)
        self.assertIn("EXPERIENCE", found[0]["heading"])

    @unittest.skipUnless(shutil.which("pdftotext"), "pdftotext (poppler) is not installed")
    def test_pdf_evidence_goes_through_pdftotext(self):
        pdf = self.dir / "profile.pdf"
        pdf.write_bytes(tiny_pdf(["EXPERIENCE", "Lakeview Family Medicine",
                                  "Rebuilt Epic scheduling templates.", "EDUCATION",
                                  "BS, Health Administration"]))
        found = rc.search_evidence(["Epic scheduling"], [pdf])[0]
        self.assertEqual(found[0]["file"], "profile.pdf")
        self.assertIn("EXPERIENCE", found[0]["heading"])
        self.assertIn("Rebuilt Epic scheduling", found[0]["text"])

    def test_pdf_evidence_asks_pdftotext_for_utf8(self):
        """Fails on 2.4.0 on any machine. xpdf's pdftotext wrote Latin-1, and
        decoding it as UTF-8 dropped the en dash without a word."""
        line = "Clinic Supervisor | Mar 2018 \u2013 Present"
        with mock.patch.object(rc.shutil, "which", return_value="pdftotext"):
            with mock.patch.object(rc.subprocess, "run", xpdf_run(line + "\n")):
                self.assertEqual(rc._pdf_lines(self.dir / "profile.pdf"), [line])

    @unittest.skipUnless(shutil.which("pdftotext"), "pdftotext (poppler) is not installed")
    def test_pdf_evidence_keeps_dashes_and_accents(self):
        """Fails on 2.4.0 with xpdf's pdftotext, the one Git for Windows ships."""
        lines = ["Clinic Supervisor | Mar 2018 \u2013 Present",
                 "Scheduled r\u00e9sum\u00e9 reviews for 40 front desk applicants"]
        pdf = self.dir / "accents.pdf"
        pdf.write_bytes(tiny_pdf(lines))
        self.assertEqual([ln.strip() for ln in rc._pdf_lines(pdf) if ln.strip()], lines)

    def test_evidence_and_resume_together(self):
        resume = self.dir / "resume.json"
        resume.write_text(json.dumps(RESUME), encoding="utf-8")
        out = rc.build(self.posting, resume, evidence=[self.notes], today=TODAY)
        self.assertIn("| # | Type | Qualification | Status | Proof line (section) | Evidence (file, line, heading) | Action |", out)


class PostingShapes(unittest.TestCase):
    """2.8.0: shapes the reader missed in 5 of 12 live AI postings on
    2026-11-28. Every posting here is invented."""

    def test_question_and_must_have_headings_are_read(self):
        a = ("Change Lead\n\nWhat will you need to be successful?\n\n"
             "- 8+ years leading change programs.\n- Strong facilitation skills.\n")
        b = ("Change Lead\n\nQualifications You Must Have\n\n- 10 years in change management.\n\n"
             "Qualification We Prefer\n\n- Prosci certification.\n")
        c = "Operator\n\nHelpful experience\n\n- Workforce management.\n"
        self.assertEqual(rc.qualifications(a)["required"],
                         ["8+ years leading change programs.", "Strong facilitation skills."])
        qb = rc.qualifications(b)
        self.assertEqual(qb["required"], ["10 years in change management."])
        self.assertEqual(qb["preferred"], ["Prosci certification."])
        self.assertEqual(rc.qualifications(c)["preferred"], ["Workforce management."])

    def test_form_steps_are_their_own_list(self):
        posting = ("Director, AI Enablement\n\nWhat you need\n\n"
                   "- Complete the Harbor Index Assessment by using this link:\n"
                   "- https://assessment.example.com/s/abc123\n"
                   "- 10+ years in operations roles\n- Willingness to travel (10%-20%)\n")
        q = rc.qualifications(posting)
        self.assertEqual(q["required"], ["10+ years in operations roles"])
        self.assertEqual(q["form"], ["Complete the Harbor Index Assessment by using this link:",
                                     "Willingness to travel (10%-20%)"])

    def test_pay_and_closing_copy_are_not_qualifications(self):
        posting = ("Consultant\n\nRequirements\n\n- 3+ years of change management.\n"
                   "- Experience managing a $2M budget.\n"
                   "This range represents the minimum and maximum base salary we expect to pay.\n\n"
                   "Nice to have:\nExperience in professional services.\n\n"
                   "You'll be part of a team rethinking how the firm works.\n\n"
                   "This is an opportunity to build expertise in AI.\n\n$90-120K per year\n")
        q = rc.qualifications(posting)
        self.assertEqual(q["required"], ["3+ years of change management.",
                                         "Experience managing a $2M budget."])
        self.assertEqual(q["preferred"], ["Experience in professional services."])
        self.assertEqual(q["dropped"], 4)

    def test_a_profile_beside_a_hard_list_reads_as_preferred(self):
        both = ("AI Lead\n\nWho you are\n\n- You are a deep AI practitioner.\n\n"
                "Minimum requirements\n\n- 5+ years of professional experience.\n")
        alone = "AI Lead\n\nWho you are\n\n- You are a deep AI practitioner.\n"
        qb = rc.qualifications(both)
        self.assertEqual(qb["required"], ["5+ years of professional experience."])
        self.assertEqual(qb["preferred"], ["You are a deep AI practitioner."])
        self.assertEqual(rc.qualifications(alone)["required"], ["You are a deep AI practitioner."])

    def test_the_checklist_prints_the_form_questions(self):
        d = Path(tempfile.mkdtemp())
        posting = d / "posting.md"
        posting.write_text("Lead\n\nRequirements\n\n- 5+ years in operations.\n"
                           "- Willingness to travel (25%)\n", encoding="utf-8")
        out = rc.build(posting)
        self.assertIn("## Asked on the application, not proven on the resume", out)
        self.assertIn("Willingness to travel (25%)", out)


CERT_RESUME = {"blocks": [
    {"kind": "name", "text": "Marisol Vance"},
    {"kind": "contact", "text": "Fresno, CA | 559-555-0148 | marisol@example.com"},
    {"kind": "header", "text": "Summary"},
    {"kind": "para", "text": "Operations supervisor who runs change management for new systems."},
    {"kind": "header", "text": "Skills"},
    {"kind": "para", "text": "Change management, Manhattan WMS, cycle counting"},
    {"kind": "header", "text": "Experience"},
    {"kind": "role", "title": "Shift Supervisor", "company": "Cedarline Freight",
     "city": "Fresno", "state": "CA", "start": "Jan 2019", "end": "Present"},
    {"kind": "bullet", "text": "Ran the change management plan for a new WMS across two shifts."},
    {"kind": "header", "text": "Certifications"},
    {"kind": "para", "text": "Forklift Operator, sit-down and reach truck, 2017"},
]}


class ACertification(unittest.TestCase):
    """2.8.6, D5. A change-management certification scored LIKELY because the
    words "change management" sat in a bullet and in the Skills line, while the
    candidate holds no such credential. That marks a real gap as covered, and a
    gap is meant to stay off the page and go in the brief."""

    @classmethod
    def setUpClass(cls):
        d = Path(tempfile.mkdtemp())
        f = d / "resume.json"
        f.write_text(json.dumps(CERT_RESUME), encoding="utf-8")
        cls.lines, cls.roles = rc.resume_lines(f)

    def status(self, item):
        return rc.check(item, self.lines, self.roles, TODAY)

    def test_topic_words_do_not_prove_it(self):
        status, _p, notes = self.status("Change management certification")
        self.assertEqual(status, "NONE")
        said = " ".join(notes)
        self.assertIn("proven by the credential, not by the topic", said)
        self.assertIn("gap", said)

    def test_the_credential_itself_proves_it(self):
        status, proof, _n = self.status("Forklift certification required")
        self.assertEqual(status, "LIKELY")
        self.assertEqual(proof[0][1], "certifications")

    def test_nothing_on_the_page_says_so_at_all(self):
        status, _p, notes = self.status("Lean Six Sigma Black Belt certification")
        self.assertEqual(status, "NONE")
        self.assertIn("Nothing on the page claims it", " ".join(notes))

    def test_equivalent_experience_is_worth_writing(self):
        status, proof, notes = self.status(
            "Change management certification or equivalent experience")
        self.assertEqual(status, "WEAK")
        self.assertTrue(proof)
        self.assertIn("credential itself is still not on the page", " ".join(notes))

    def test_a_qualification_that_is_not_a_credential_is_untouched(self):
        status, _p, _n = self.status("Experience running change management for a new system")
        self.assertEqual(status, "LIKELY")

if __name__ == "__main__":
    unittest.main(verbosity=2)
