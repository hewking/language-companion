"""Offline smoke test. Never touch actual study data."""
import json
from pathlib import Path
import subprocess
import tempfile
import unittest


class Demo(unittest.TestCase):
    def test_cards(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            skill = root / ".agents/skills/translator"
            skill.mkdir(parents=True)
            (skill / "SKILL.md").touch()

            def run(action, **data):
                result = subprocess.run([Path("build/ec").resolve(), action],
                                        input=json.dumps(data), text=True,
                                        cwd=root, capture_output=True, check=True)
                return json.loads(result.stdout or "null")

            self.assertEqual(run("daily"), [])
            for _ in range(2):
                run("add", cue="跟进", phrase="follow up")
            self.assertEqual(run("today"), [
                {"cue": "跟进", "phrase": "follow up", "uses": 2}])
            with self.assertRaises(subprocess.CalledProcessError):
                run("add", cue="test", phrase="example@example.org")
            self.assertEqual(run("daily")[0]["uses"], 2)


if __name__ == "__main__":
    unittest.main()
