#!/usr/bin/env python3
"""render_pdf.py and widow_check.py.

The matching tests use made-up rendered lines, so they run without
LibreOffice. The end-to-end tests skip when no renderer is installed.
"""
import contextlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fixtures import SCRIPTS, run, BLOCKS, tiny_pdf, xpdf_run  # noqa: E402
sys.path.insert(0, str(SCRIPTS))
import render_pdf  # noqa: E402
import widow_check  # noqa: E402

SUMMARY = ("Maintenance supervisor with 11 years keeping CNC and hydraulic lines running in "
           "discrete manufacturing. Rebuilt the preventive maintenance schedule and cut "
           "unplanned downtime from 14 hours to 4 per week. Trains the night shift before "
           "buying new equipment.")


def check(blocks, lines):
    return widow_check.check(blocks, lines)


class Matching(unittest.TestCase):
    """widow_check.check() on synthetic rendered lines."""

    def test_hyphenated_word_broken_at_its_hyphen_matches(self):
        """v1.6 counted words, so "blow-" and "molding" were two words against
        one in the .docx, and the block came back COULD NOT MATCH."""
        blocks = [("bullet", "Rewired the ladder logic on 4 PLCs, ending a weekly jam on "
                             "the blow-molding line at the east plant.", "experience")]
        lines = ["\u2022 Rewired the ladder logic on 4 PLCs, ending a weekly jam on the blow-",
                 "molding line at the east plant."]
        widows, longs, _wraps, unmatched, matched = check(blocks, lines)
        self.assertEqual((matched, unmatched), (1, []))
        self.assertEqual(widows, [])

    def test_minus_split_from_its_number_matches_and_counts(self):
        """A "-38%" broken after the minus. The last line holds one word, and
        that is a widow."""
        blocks = [("bullet", "Rebuilt the changeover checklist for all four presses, "
                             "cutting scrap -38%", "experience")]
        lines = ["\u2022 Rebuilt the changeover checklist for all four presses, cutting scrap -",
                 "38%"]
        widows, _longs, _wraps, unmatched, matched = check(blocks, lines)
        self.assertEqual((matched, unmatched), (1, []))
        self.assertEqual([n for _t, n, _l in widows], [1])

    def test_leading_minus_on_a_continuation_line_is_kept(self):
        """v1.6 stripped a leading dash from every line as if it were a bullet."""
        blocks = [("bullet", "Rebuilt the changeover checklist for all four presses and "
                             "cut scrap -38% in the first quarter", "experience")]
        lines = ["\u2022 Rebuilt the changeover checklist for all four presses and cut scrap",
                 "-38% in the first quarter"]
        _w, _l, _wraps, unmatched, matched = check(blocks, lines)
        self.assertEqual((matched, unmatched), (1, []))

    def test_hyphen_added_by_the_renderer_matches(self):
        blocks = [("para", "Scheduled preventive maintenance for 22 machines", "summary")]
        lines = ["Scheduled preventive mainte-", "nance for 22 machines"]
        _w, _l, _wraps, unmatched, matched = check(blocks, lines)
        self.assertEqual((matched, unmatched), (1, []))

    def test_multi_line_summary_is_not_over_two_lines(self):
        """The v1.6 test used a one-line summary, so it could not fail."""
        blocks = [("header", "Summary", "summary"), ("para", SUMMARY, "summary")]
        words = SUMMARY.split()
        lines = ["Summary"] + [" ".join(words[i:i + 12]) for i in range(0, len(words), 12)]
        self.assertGreater(len(lines) - 1, 2)
        _w, longs, _wraps, unmatched, matched = check(blocks, lines)
        self.assertEqual((matched, unmatched, longs), (2, [], []))

    def test_three_line_bullet_is_over_two_lines(self):
        words = SUMMARY.split()
        lines = ["\u2022 " + " ".join(words[:12])] + \
            [" ".join(words[i:i + 12]) for i in range(12, len(words), 12)]
        _w, longs, _wr, _u, _m = check([("bullet", SUMMARY, "experience")], lines)
        self.assertEqual([n for _t, n in longs], [len(lines)])

    def test_skills_line_is_exempt_from_the_two_line_cap(self):
        """The two-line bullet cap is not what governs it. Its own cap, one
        rendered line, is -- and that is reported apart from the bullets."""
        text = ", ".join(f"Tool {i}" for i in range(40))
        lines = [text[:60], text[60:120], text[120:]]
        _w, longs, wraps, unmatched, _m = check([("bullet", text, "skills")], lines)
        self.assertEqual((longs, unmatched), ([], []))
        self.assertEqual([n for _t, n in wraps], [3])

    def test_one_word_widow_is_found(self):
        blocks = [("bullet", "Trained 6 technicians on the new hydraulics procedure "
                             "across both shifts this year", "experience")]
        lines = ["\u2022 Trained 6 technicians on the new hydraulics procedure across both shifts this",
                 "year"]
        widows, _l, _wr, _u, _m = check(blocks, lines)
        self.assertEqual([n for _t, n, _l2 in widows], [1])

    def test_stray_line_between_blocks_is_skipped(self):
        blocks = [("header", "Experience", "experience"),
                  ("para", "Brightline Tool, Toledo, OH", "experience")]
        _w, _l, _wraps, unmatched, matched = check(blocks, ["Experience", "2", "Brightline Tool, Toledo, OH"])
        self.assertEqual((matched, unmatched), (2, []))

    def test_different_text_does_not_match(self):
        _w, _l, _wraps, unmatched, matched = check([("para", "Brightline Tool, Toledo, OH", "")],
                                           ["Keller Plastics, Findlay, OH"])
        self.assertEqual((matched, len(unmatched)), (0, 1))


class PdfText(unittest.TestCase):
    """pdftotext's output encoding. The pdftotext that Git for Windows puts on
    the path is xpdf 4.00, which writes Latin-1 unless asked for UTF-8. It wrote
    the en dash in a role's dates as byte 0xAD, a soft hyphen, which squash()
    drops, so every role line came back COULD NOT MATCH on 2.4.0."""

    ROLE = "Maintenance Supervisor | Mar 2018 \u2013 Present"

    def test_pdftotext_is_asked_for_utf8(self):
        """Fails on 2.4.0 on any machine: the stand-in answers like xpdf."""
        with mock.patch.object(widow_check.subprocess, "run", xpdf_run(self.ROLE + "\n")):
            lines = widow_check.pdf_lines("resume.pdf")
        self.assertEqual(lines, [self.ROLE])
        _w, _l, _wraps, unmatched, matched = check([("para", self.ROLE, "experience")], lines)
        self.assertEqual((matched, unmatched), (1, []))

    @unittest.skipUnless(shutil.which("pdftotext"), "pdftotext is not installed")
    def test_an_en_dash_comes_through_pdftotext(self):
        """Fails on 2.4.0 with xpdf's pdftotext. Needs no LibreOffice."""
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, True)
        pdf = tmp / "role.pdf"
        pdf.write_bytes(tiny_pdf([self.ROLE]))
        self.assertEqual(widow_check.pdf_lines(pdf), [self.ROLE])


class Render(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        src = self.dir / "src.json"
        src.write_text(json.dumps({"name": "Dana Reyes", "blocks": BLOCKS}), encoding="utf-8")
        run("build_resume.py", src, "--out", self.dir, "--today", "2026-09")
        self.docx = self.dir / "Dana-Reyes-Resume.docx"

    def test_no_container_path_is_hard_coded(self):
        self.assertFalse(hasattr(render_pdf, "BUNDLED"))
        self.assertIn(r"C:\Program Files\LibreOffice\program\soffice.exe",
                      render_pdf.INSTALL_PATHS)
        self.assertIn("/Applications/LibreOffice.app/Contents/MacOS/soffice",
                      render_pdf.INSTALL_PATHS)

    def test_no_renderer_exits_3_and_says_not_a_pass(self):
        if any(Path(p).is_file() for p in render_pdf.INSTALL_PATHS):
            self.skipTest("LibreOffice is installed in a fixed folder here")
        env = dict(os.environ, PATH=str(self.dir))
        r = subprocess.run([sys.executable, str(SCRIPTS / "render_pdf.py"), str(self.docx)],
                           capture_output=True, text=True, env=env)
        self.assertEqual(r.returncode, 3, r.stdout + r.stderr)
        self.assertIn("not a pass", (r.stdout + r.stderr).lower())

    def test_default_pdf_goes_to_a_temp_folder_not_beside_the_resume(self):
        code, out = run("render_pdf.py", self.docx)
        if code == 3:
            self.skipTest("no PDF renderer available")
        self.assertEqual(code, 0, out)
        pdf = Path(out.splitlines()[0])
        self.addCleanup(shutil.rmtree, pdf.parent, True)
        self.assertTrue(pdf.is_file(), out)
        self.assertTrue(pdf.parent.name.startswith("resume-ops-check-"), pdf)
        self.assertFalse((self.dir / "Dana-Reyes-Resume.pdf").exists())
        self.assertIn("check file", out)
        self.assertIn("Do not send it", out)

    def test_out_dir_is_kept(self):
        out_dir = self.dir / "render"
        code, out = run("render_pdf.py", self.docx, "--out-dir", out_dir)
        if code == 3:
            self.skipTest("no PDF renderer available")
        self.assertTrue((out_dir / "Dana-Reyes-Resume.pdf").is_file(), out)

    def test_widow_check_on_a_real_render(self):
        out_dir = self.dir / "render"
        code, _ = run("render_pdf.py", self.docx, "--out-dir", out_dir)
        if code != 0:
            self.skipTest("no PDF renderer available")
        _code, out = run("widow_check.py", self.docx, out_dir / "Dana-Reyes-Resume.pdf")
        if "pdftotext was not found" in out:
            self.skipTest("pdftotext not installed")
        self.assertNotIn("OVER TWO LINES", out)
        self.assertIn("0 not matched", out)


class TheSkillsLine(unittest.TestCase):
    """2.8.6, D3. document.md said the Skills line stays to one rendered line
    and nothing checked it: build_resume.py refuses a second para block, not a
    line that wraps, and on a real page a three-line list cost six page-one
    lines where the rule had promised four."""

    def skills(self, text, lines):
        blocks = [("header", "Skills", "skills"), ("para", text, "skills")]
        return check(blocks, ["Skills"] + lines)

    def test_one_rendered_line_passes(self):
        text = "Manhattan WMS, forklift certification, cycle counting"
        _w, _l, wraps, unmatched, matched = self.skills(text, [text])
        self.assertEqual((matched, unmatched), (2, []))
        self.assertEqual(wraps, [])

    def test_a_wrapped_line_is_a_finding(self):
        text = ("Manhattan WMS, forklift certification, cycle counting, safety audits, "
                "inbound receiving, slotting, labor planning, cross-docking")
        _w, _l, wraps, unmatched, _m = self.skills(text, [text[:60], text[60:]])
        self.assertEqual(unmatched, [])
        self.assertEqual([n for _t, n in wraps], [2])

    def test_the_report_says_what_it_costs(self):
        text = "a, b, c, d, e, f"
        blocks = [("header", "Skills", "skills"), ("para", text, "skills")]
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            with mock.patch.object(widow_check, "docx_blocks", lambda _p: blocks), \
                 mock.patch.object(widow_check, "pdf_lines",
                                   lambda _p: ["Skills", "a, b, c,", "d, e, f"]):
                with mock.patch.object(widow_check.sys, "argv", ["w", "r.docx", "r.pdf"]):
                    code = widow_check.main()
        said = out.getvalue()
        self.assertEqual(code, 1)
        self.assertIn("SKILLS LINE OVER ONE LINE (2)", said)
        self.assertIn("each line it wraps to costs the", said)
        self.assertIn("first role a line of page one", said)
        self.assertIn("1 Skills line(s) over one", said)

if __name__ == "__main__":
    unittest.main(verbosity=2)
