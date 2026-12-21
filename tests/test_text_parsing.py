"""Regression tests for the text that the checker reads and counts."""

import unittest

from scripts import ste_check as checker


class TestProse(unittest.TestCase):
    def test_counts_unicode_words_and_hyphens(self):
        for text, count in (
            ("José Müller fixed it.", 4),
            ("naïve café résumé", 3),
            ("Он идёт домой.", 3),
            ("Don’t re-open the file.", 4),
            ("Use 300 ms or 1.5 s.", 4),
            ("We expect 10 %.", 3),
        ):
            with self.subTest(text=text):
                self.assertEqual(checker.count_words(text), count)
        findings = checker.check("Über " * 26 + "Grenzen.", True)
        self.assertIn("sentence-length", {f.rule for f in findings})

    def test_protects_abbreviations_without_replacing_section_signs(self):
        text = "No. It applies to §6. See item No. 5. Ask Dr. Smith. Überprüfe das."
        self.assertEqual(checker.sentences(text), [
            "No.", "It applies to §6.", "See item No. 5.", "Ask Dr. Smith.", "Überprüfe das.",
        ])

    def test_curly_apostrophes_match_the_same_rules(self):
        text = "Let’s dive in.\nIt’s not just a tool, it’s a platform.\nDon’t wait."
        findings = {(f.line, f.rule) for f in checker.check(text, True)}
        self.assertIn((1, "run-up"), findings)
        self.assertIn((2, "not-x-but-y"), findings)
        self.assertIn((3, "contraction"), findings)
        self.assertIn((3, "curly-quotes"), findings)
        self.assertEqual(checker.check("Use `“don’t”`.", True), [])

    def test_dash_rule_distinguishes_prose_from_ranges_and_code(self):
        text = "The job – if it starts – runs for 2–3 hours.\nRun `a -- b` in 2–3 hours."
        hits = checker.check(text, False, select={"dash"})
        self.assertEqual([f.line for f in hits], [1])

    def test_labels_are_prose_and_targets_are_exact(self):
        text = 'Read [the 3 rules](https://example.org/a_(b) "Guide").'
        self.assertEqual(checker.strip_markdown(text), [(1, "Read the 3 rules.")])
        hits = checker.compare_texts(text, text.replace("3 rules", "2 rules"))
        self.assertEqual([f.rule for f in hits], ["fidelity-number"])
        hits = checker.compare_texts(text, text.replace("_(b)", "_(c)"))
        self.assertEqual([f.rule for f in hits], ["fidelity-url"])
        self.assertIn("a_(b)", hits[0].message)

    def test_directives_keep_long_rule_lists_and_ignore_incomplete_comments(self):
        rules = ", ".join(sorted(checker.ALL_RULES)) + ", passive, word"
        text = f"<!-- ste-check-disable {rules} -->\nThe token is validated.\n"
        self.assertEqual(checker.check(text, False), [])
        text = "<!-- ste-check-disable    \nThe token is validated.\n"
        self.assertIn("passive", {f.rule for f in checker.check(text, False)})

    def test_unmatched_delimiters_do_not_hide_following_text(self):
        self.assertEqual(checker.count_words("(" * 2000 + "Try again."), 2)
        self.assertEqual(checker.count_words("“" * 2000 + "Try again."), 2)
        links = "[a](" * 1000 + "[the guide](docs/guide.md)"
        hits = checker.compare_texts(links, "")
        self.assertEqual([f.rule for f in hits], ["fidelity-url"])
        self.assertIn("docs/guide.md", hits[0].message)

    def test_literal_directives_in_nested_fences_do_not_silence_prose(self):
        text = (
            "````markdown\n"
            "```html\n"
            "<!-- ste-check-disable -->\n"
            "```\n"
            "````\n"
            "The token is validated.\n"
        )
        self.assertEqual([(f.line, f.rule) for f in checker.check(text, False)], [(6, "passive")])
        self.assertEqual(checker.summary(text)["sentences"], 1)
        hits = checker.compare_texts(text, text.replace("disable", "enable"))
        self.assertEqual([(f.line, f.rule) for f in hits], [(1, "fidelity-code")])

    def test_literal_directive_in_double_backticks_is_not_active(self):
        text = "Use `` <!-- ste-check-disable --> `` here.\nThe token is validated."
        self.assertEqual([(f.line, f.rule) for f in checker.check(text, False)], [(2, "passive")])

    def test_strict_word_suggestions_keep_advice_optional(self):
        findings = checker.check("You should restart the service.", True)
        advice = next(f for f in findings if f.rule == "word")
        self.assertNotIn("-> must", advice.message)
        self.assertIn("recommend", advice.message)
