import os
import pty
import subprocess
import unittest


class Display(unittest.TestCase):
    def test_theme_and_plain_output(self):
        for background in ("0;15", "15;0"):
            for flag in ("color", "env", "option"):
                with self.subTest(background=background, flag=flag):
                    master, slave = pty.openpty()
                    try:
                        env = dict(
                            os.environ,
                            TERM="xterm-256color",
                            COLORFGBG=background,
                            NO_COLOR="1" if flag == "env" else "",
                        )
                        cmd = ["./lc", "--preview"]
                        if flag == "option":
                            cmd.append("--no-color")
                        subprocess.run(
                            cmd, env=env, stdout=slave, check=True, timeout=5
                        )
                        output = os.read(master, 8192).decode()
                        self.assertIn("译文", output)
                        self.assertIn("你 ›", output)
                        self.assertEqual("\033[" in output, flag == "color")
                    finally:
                        os.close(slave)
                        os.close(master)
        self.assertNotIn(b"\033", subprocess.check_output(["./lc", "--preview"]))
