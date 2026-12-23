import json
import unittest

from studio.lesson import ROOT, compile_lesson, parse_table, settings


class LessonTests(unittest.TestCase):
    def setUp(self):
        self.data = dict(title="Test", question="What is x?", answer="7")

    def lesson(self, script=""):
        return compile_lesson(dict(self.data, script=script))

    def test_examples(self):
        for path in (ROOT / "examples").glob("*.json"):
            data = json.loads(path.read_text("utf8"))
            settings(data)
            self.assertGreaterEqual(len(compile_lesson(data)), 2)

    def test_question_only(self):
        self.assertEqual([s.speech for s in self.lesson()], ["What is x?", "7"])

    def test_hindi_and_english(self):
        a, b = self.lesson("छात्र: सात? | Seven?\nTeacher: हाँ।")
        self.assertEqual((a.role, a.speech, a.caption), ("student", "सात?", "Seven?"))
        self.assertEqual(b.board, "7")

    def test_auto_math(self):
        self.assertEqual(self.lesson("S: Hey\nT: 2+5=7\nS: Yes")[1].kind, "math")

    def test_no_truncation(self):
        plain = "some words. " * 40
        self.assertEqual(" ".join(s.speech for s in self.lesson(plain)), plain.strip())

    def test_reject_unbalanced_cells(self):
        with self.assertRaises(ValueError):
            parse_table("Name ~ Dr ~ Cr ; Cash ~ 20")

    def test_bad_layout(self):
        with self.assertRaises(ValueError):
            self.lesson("S: Hi | Hello | unknown\nT: Good")

    def test_bounds(self):
        with self.assertRaises(ValueError):
            self.lesson("S: hello\n" * 61)
        with self.assertRaises(ValueError):
            settings(dict(self.data, speed=2))
