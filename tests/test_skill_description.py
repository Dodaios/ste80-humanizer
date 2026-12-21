from pathlib import Path
import unittest


class SkillDescriptionTest(unittest.TestCase):
    def test_description_names_both_requests(self):
        skill = Path(__file__).resolve().parents[1] / "SKILL.md"
        frontmatter = skill.read_text(encoding="utf-8").split("---", 2)[1]
        self.assertIn(
            "\ndescription: Use this skill when the user asks to humanize AI-generated "
            "text or make a draft clearer, simpler, or less robotic. Also use it when "
            "the user asks for writing in Simplified Technical English "
            "(STE or ASD-STE100) style.\n",
            frontmatter,
        )
