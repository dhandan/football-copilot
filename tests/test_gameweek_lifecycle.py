"""Single-entrypoint safety tests; no external APIs or published writes."""
import tempfile
import unittest
from pathlib import Path
from scripts.gameweek_lifecycle import execute

class GameweekLifecycleTests(unittest.TestCase):
    def test_new_gw17_preflight_is_read_only(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            before = list(root.rglob("*"))
            status = execute(root, 17, "preflight")
            self.assertEqual(status["status"], "READY_FOR_SOURCE_PREFLIGHT")
            self.assertEqual(list(root.rglob("*")), before)

    def test_no_publication_during_preflight(self):
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaisesRegex(ValueError, "never publishes"):
                execute(Path(temp), 17, "preflight", True)

    def test_no_publication_during_readiness(self):
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaisesRegex(ValueError, "never publishes"):
                execute(Path(temp), 17, "results-ready", True)

    def test_scoring_refuses_absent_verified_evidence(self):
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaises(ValueError):
                execute(Path(temp), 17, "score")

if __name__ == "__main__":
    unittest.main()
