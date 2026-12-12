import ast
import unittest
from pathlib import Path


class ResearchScriptSyntaxTests(unittest.TestCase):
    def test_all_research_python_scripts_parse(self):
        root = Path(__file__).resolve().parents[1] / "research"
        scripts = sorted(root.glob("*.py"))
        self.assertTrue(scripts, "No research scripts found")
        for path in scripts:
            with self.subTest(script=path.name):
                ast.parse(path.read_text(encoding="utf-8"), filename=str(path))


if __name__ == "__main__":
    unittest.main()
