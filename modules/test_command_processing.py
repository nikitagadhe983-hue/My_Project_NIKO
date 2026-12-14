
import unittest

from modules.command_processing import CommandProcessor


class TestCommandProcessing(unittest.TestCase):

    def setUp(self):
        self.processor = CommandProcessor()

    def test_open_youtube(self):
        result = self.processor.process("open YouTube")

        self.assertEqual(result["intent"], "open_website" )
        self.assertEqual(result["target"], "youtube")

    def test_open_google(self):
        result = self.processor.process("open Google")

        self.assertEqual(result["intent"], "open_website")
        self.assertEqual(result["target"], "google")

    def test_close_calculator(self):
        result = self.processor.process("close Calculator")

        self.assertEqual(result["intent"], "close_application")
        self.assertEqual(result["target"], "calculator")

    def test_open_django_project(self):
        result = self.processor.process("open my Django project")

        self.assertEqual(result["intent"], "open_configured_path")
        self.assertEqual(result["target"], "django project")

    def test_search_file(self):
        result = self.processor.process("find my file resume")

        self.assertEqual(result["intent"], "search_file")
        self.assertEqual(result["target"], "resume")

    def test_convert_pdf(self):
        result = self.processor.process("convert PDF to Word")

        self.assertEqual(result["intent"], "convert_pdf")

    def test_explain_notes(self):
        result = self.processor.process("explain my notes")

        self.assertEqual(result["intent"], "explain_notes")
        self.assertEqual(result["target"], "notes")

    def test_unknown_command(self):
        result = self.processor.process("hello assistant")

        self.assertEqual(result["intent"], "unknown")

    def test_empty_command(self):
        result = self.processor.process("")

        self.assertEqual(result["intent"], "unknown")


if __name__ == "__main__":
    unittest.main()

