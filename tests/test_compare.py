"""Check both sides of a rewrite without changing the default CLI report."""

import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts import ste_check as checker


class CompareTests(unittest.TestCase):
    def test_utf8_pipes_with_a_non_utf8_system_default(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp, "rewrite.md")
            path.write_text("A label.", encoding="utf-8")
            original = 'The label reads "Правда" next to −4 °C.\n'
            result = subprocess.run(
                [sys.executable, checker.__file__, "--compare", "-", str(path)],
                input=original.encode("utf-8"), capture_output=True,
                env={**os.environ, "PYTHONUTF8": "0", "PYTHONIOENCODING": "cp1252"},
            )
            self.assertEqual(result.returncode, 1)
            self.assertEqual(result.stderr, b"")
            report = result.stdout.decode("utf-8")
            self.assertIn("Правда", report)
            self.assertIn("−4 °C", report)

    def test_numeric_changes(self):
        for before, after in (
            ("30seconds", "20seconds"),
            ("-2.5°C", "2.5°C"),
            ("50 ms", "50 s"),
            ("10 %", "10"),
            ("12 MB", "12 Mb"),
            ("10 minutes", "10 hours"),
            ("−3", "3"),
            ("up to 60%", "60%"),
            ("2048x2048", "1024x2048"),
            ("2026-01-02", "2026-02-01"),
        ):
            with self.subTest(before=before):
                hits = checker.compare_texts(f"Use {before}.", f"Use {after}.")
                self.assertEqual([f.rule for f in hits], ["fidelity-number"])

    def test_equal_measures_and_ranges(self):
        for before, after in (
            ("Wait 10–15 minutes.", "Wait 10 to 15 minutes."),
            ("Wait 10-15 minutes.", "Wait 10 to 15 minutes."),
            ("Try 50 ms, 10 % and −3 °C.", "Try 50ms, 10% and -3°C."),
            ("Allow up to 60%.", "Allow at most 60%."),
        ):
            with self.subTest(before=before):
                self.assertEqual(checker.compare_texts(before, after, check_additions=True), [])

    def test_new_items_only_reported_when_requested(self):
        rewrite = (
            "Ready.\n"
            "It took 15 ms.\n"
            "Run `main()` with --fast.\n"
            "Read [the notes](docs/v2.md).\n"
            "He said “OK”.\n"
            "```sh\n"
            "example --run\n"
            "```\n"
        )
        self.assertEqual(checker.compare_texts("Ready.", rewrite), [])
        hits = checker.compare_texts("Ready.", rewrite, check_additions=True)
        self.assertEqual([(h.line, h.rule) for h in hits], [
            (2, "fidelity-number"), (3, "fidelity-code"), (3, "fidelity-code"),
            (4, "fidelity-url"), (5, "fidelity-quote"), (6, "fidelity-code"),
        ])
        for hit in hits:
            self.assertEqual(hit.side, "rewrite")
            self.assertIn("added", hit.message)

    def test_distinguishes_duplicate_items_and_source_lines(self):
        before = "We have 3 hosts.\nRun `start`.\nRun `start`."
        after = "Run `start`.\nWe have 3 hosts.\n\nUse 3 workers."
        hits = checker.compare_texts(before, after, check_additions=True)
        self.assertEqual([(f.side, f.line, f.rule) for f in hits], [
            ("original", 3, "fidelity-code"), ("rewrite", 4, "fidelity-number"),
        ])

    def test_short_quotes_and_flags_inside_urls(self):
        before = 'The answer is "No". Read https://example.org/--help.'
        after = 'The answer is "Yes". Read https://example.org/--help.'
        self.assertEqual([h.rule for h in checker.compare_texts(before, after)], ["fidelity-quote"])
        self.assertEqual([h.rule for h in checker.compare_texts(before, "")],
                         ["fidelity-quote", "fidelity-url"])

    def test_another_hedge_cannot_hide_a_lost_qualifier(self):
        before = "It might fail.\nIt could restart."
        hits = checker.compare_texts(before, "It fails.\nIt could restart.")
        self.assertEqual([(h.line, h.rule) for h in hits], [(1, "fidelity-certainty")])
        self.assertEqual(checker.compare_texts("It may possibly fail.", "It can fail."), [])
        self.assertEqual(checker.compare_texts("On May 2 it ran.", "It ran on 2 May."), [])
        self.assertEqual(checker.compare_texts("It ran on 2 May.", "On May 2 it ran."), [])
        self.assertEqual(checker.compare_texts("It ran in May.", "In May it ran."), [])

    def test_identifier_formatting_and_renames(self):
        source = "Read legacy_orders and CACHE_TTL."
        formatted = "Read `legacy_orders` and `CACHE_TTL`."
        self.assertEqual(checker.compare_texts(source, formatted, check_additions=True), [])
        self.assertEqual(checker.compare_texts(formatted, source, check_additions=True), [])
        renamed = formatted.replace("legacy_orders", "new_orders")
        hits = checker.compare_texts(source, renamed, check_additions=True)
        self.assertEqual([(h.side, h.rule) for h in hits],
                         [("original", "fidelity-code"), ("rewrite", "fidelity-code")])
        self.assertIn("legacy_orders", hits[0].message)
        self.assertIn("new_orders", hits[1].message)
        self.assertEqual(checker.compare_texts("Use __emphasis__ here.", "Use emphasis here."), [])

    def test_finding_shows_measure_as_written(self):
        hits = checker.compare_texts("Use 50 ms.", "Use 50 s.", check_additions=True)
        self.assertIn("50 ms", hits[0].message)
        self.assertIn("50 s", hits[1].message)

    def test_url_format_change_and_flags_in_link_target(self):
        url = "https://example.org/a_(b)/--help"
        self.assertEqual(checker.compare_texts(f"Read {url}.", f"Read [this]({url}).",
                                              check_additions=True), [])

    def test_cli_side_line_and_filtering(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp, "draft.md")
            path.write_text("Old.\nWait 10 ms.", encoding="utf-8")
            args = ["--compare", str(path), "-"]

            def invoke(*flags):
                buf = io.StringIO()
                with patch("sys.stdin", io.StringIO("Wait 20 ms.\nUse --new.")):
                    with contextlib.redirect_stdout(buf):
                        status = checker.main(args + list(flags))
                return status, buf.getvalue()

            status, text = invoke("--json")
            self.assertEqual(status, 1)
            findings = json.loads(text)["findings"]
            self.assertEqual(len(findings), 1)
            self.assertEqual(set(findings[0]), {"rule", "line", "excerpt", "message"})

            flags = ["--check-additions", "--select", "fidelity-number", "--max-findings", "2"]
            status, text = invoke(*flags, "--json")
            self.assertEqual(status, 0)
            self.assertEqual([(h["side"], h["line"]) for h in json.loads(text)["findings"]],
                             [("original", 2), ("rewrite", 1)])
            status, text = invoke("--check-additions", "--ignore", "fidelity-code")
            self.assertEqual(status, 1)
            self.assertIn("original:2", text)
            self.assertIn("rewrite:1", text)
            self.assertNotIn("fidelity-code", text)

    def test_additions_require_compare(self):
        with self.assertRaises(SystemExit) as exc, contextlib.redirect_stderr(io.StringIO()):
            checker.main(["--check-additions", "-"])
        self.assertEqual(exc.exception.code, 2)
