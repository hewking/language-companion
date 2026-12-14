import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path


class CLI(unittest.TestCase):
    def test_shared_cards(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copytree(".agents", root / ".agents")
            shutil.copy("lc", root)
            shutil.copy("reading.py", root)
            shutil.copy("service", root)
            env = dict(os.environ, PATH=tmp + os.pathsep + os.environ["PATH"])
            fake = root / "claude"
            fake.write_text("""#!/bin/sh
cat >/dev/null
echo '{"reply":"I will check.","card":{"cue":"确认","phrase":"check"}}'
""")
            fake.chmod(0o700)
            copy = root / "pbcopy"
            copy.write_text("#!/bin/sh\ncat > copied\n")
            copy.chmod(0o700)

            def run(*args, data="", check=True):
                return subprocess.run(
                    [root / "lc", *args],
                    cwd=root,
                    env=env,
                    text=True,
                    input=data,
                    capture_output=True,
                    check=check,
                )

            self.assertEqual(run("--fast", data="确认").stdout.strip(), "I will check.")
            self.assertFalse((root / ".practice").exists())
            run("--copy", "确认")
            self.assertEqual((root / "copied").read_text(), "I will check.")
            self.assertIn("check  ×1", run("today").stdout)
            self.assertIn("check", run("daily", data="\n").stdout)
            run("hook", data='{"prompt":"排查 fake-private-text"}')
            self.assertIn("look into", run("weekly").stdout)
            self.assertNotIn(
                b"fake-private-text", (root / ".practice/cards.sqlite").read_bytes()
            )
            run("hook", data='{"prompt":"/translator 排查"}')
            self.assertIn("look into an issue  ×1", run("today").stdout)
            paste = root / "pbpaste"
            paste.write_text("#!/bin/sh\necho draft\n")
            paste.chmod(0o700)
            self.assertIn("I will check", run("clip").stdout)
            codex = root / "codex"
            codex.write_text("""#!/bin/sh
while [ "$1" != "-o" ]; do shift || exit 1; done
echo '{"reply":"See you tomorrow."}' > "$2"
""")
            codex.chmod(0o700)
            self.assertIn("tomorrow", run("--provider", "codex", "明天见").stdout)
            fake.write_text("#!/bin/sh\necho invalid\n")
            self.assertNotEqual(run("--copy", "draft", check=False).returncode, 0)
            preserved = subprocess.run(
                [root / "service"],
                input="original",
                text=True,
                env=env,
                capture_output=True,
                check=True,
            )
            self.assertEqual(preserved.stdout, "original")
            self.assertEqual((root / "copied").read_text(), "I will check.")


if __name__ == "__main__":
    unittest.main()
