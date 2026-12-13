import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


class CLI(unittest.TestCase):
    def test_shared_cards(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copytree(".agents", root / ".agents")
            shutil.copy("lc", root)
            env = dict(os.environ, PATH=tmp + os.pathsep + os.environ["PATH"])
            fake = root / "claude"
            fake.write_text("""#!/bin/sh
cat >/dev/null
echo '{"reply":"I will check.","card":{"cue":"确认","phrase":"check"}}'
""")
            fake.chmod(0o700)
            copy = root / "pbcopy"
            copy.write_text('#!/bin/sh\ncat > copied\n')
            copy.chmod(0o700)

            def run(*args, data="", check=True):
                return subprocess.run([root / "lc", *args], cwd=root, env=env,
                                      text=True, input=data, capture_output=True, check=check)

            self.assertEqual(run("--fast", data="确认").stdout.strip(), "I will check.")
            self.assertFalse((root / ".practice").exists())
            run("--copy", "确认")
            self.assertEqual((root / "copied").read_text(), "I will check.")
            self.assertIn("check  ×1", run("today").stdout)
            self.assertIn("check", run("daily", data="\n").stdout)
            fake.write_text("#!/bin/sh\necho invalid\n")
            self.assertNotEqual(run("--copy", "draft", check=False).returncode, 0)
            self.assertEqual((root / "copied").read_text(), "I will check.")


if __name__ == "__main__":
    unittest.main()
