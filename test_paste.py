import json
import os
import pty
import select
import subprocess
import sys
import time
import unittest


class Paste(unittest.TestCase):
    def test_terminal_drafts(self):
        master, slave = pty.openpty()
        script = """from terminal_input import DraftReader
import json
reader=DraftReader()
for _ in range(3):
    print(json.dumps(reader.read("INPUT> ")),flush=True)
"""
        with subprocess.Popen(
            [sys.executable, "-c", script],
            stdin=slave,
            stdout=subprocess.PIPE,
            env=dict(os.environ, TERM="xterm-256color"),
            bufsize=0,
        ) as proc:

            def until(marker):
                data = b""
                deadline = time.monotonic() + 5
                while not data.endswith(marker):
                    self.assertTrue(
                        select.select(
                            [proc.stdout], [], [], max(0, deadline - time.monotonic())
                        )[0]
                    )
                    chunk = proc.stdout.read(1)
                    self.assertTrue(chunk)
                    data += chunk
                return data

            try:
                for data, expected in [
                    (
                        "\033[200~Hi\r\n\r\n你好\u2028/new\rEnd\033[201~",
                        "Hi\n\n你好\n/new\nEnd",
                    ),
                    ("One\nTwo\n\nThree", "One\nTwo\n\nThree"),
                    ("Thanks", "Thanks"),
                ]:
                    until(b"INPUT> ")
                    os.write(master, data.encode())
                    if data.startswith("\033"):
                        until(b"End")
                        self.assertFalse(select.select([proc.stdout], [], [], 0.12)[0])
                    os.write(master, b"\r")
                    until(b"\033[?2004l")
                    self.assertEqual(json.loads(until(b"\n")), expected)
            finally:
                os.close(master)
                os.close(slave)
                proc.wait(timeout=3)
