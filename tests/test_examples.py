"""Use the published examples as inputs to the real checker."""

import re
import unittest
from pathlib import Path

from scripts.ste_check import check, compare_texts


ROOT = Path(__file__).resolve().parents[1]


def quoted_blocks(path):
    text = (ROOT / path).read_text(encoding="utf-8")
    return [
        re.sub(r"^> ?", "", block, flags=re.MULTILINE).strip()
        for block in re.findall(r"(?m)(?:^>.*(?:\n|$))+", text)
    ]


class PublishedExamples(unittest.TestCase):
    def test_worked_example_keeps_details_and_removes_findings(self):
        source, first, final = quoted_blocks("references/worked-example.md")
        self.assertEqual(quoted_blocks("README.md")[:2], [source, final])
        for draft in (first, final):
            self.assertEqual(compare_texts(source, draft, check_additions=True), [])
        self.assertTrue(check(source, False))
        self.assertEqual(check(final, False), [])

    def test_short_examples_preserve_numbers_quotes_and_code(self):
        for filename, minimum in (("ai-tells.md", 26), ("ste80-rules.md", 1)):
            text = (ROOT / "references" / filename).read_text(encoding="utf-8")
            pairs = re.findall(
                r"(?m)^\*\*Before.*\n+((?:>.*\n)+)\s*\*\*After.*\n+((?:>.*(?:\n|$))+)",
                text,
            )
            self.assertGreaterEqual(len(pairs), minimum)
            for source, rewrite in pairs:
                with self.subTest(source=source[:60]):
                    self.assertEqual(compare_texts(source, rewrite, check_additions=True), [])
