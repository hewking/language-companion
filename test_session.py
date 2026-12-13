import os
import subprocess
import tempfile
import unittest
from pathlib import Path

FAKE = """#!/usr/bin/env python3
import json,sys
count=0
def emit(**values):
    print(json.dumps(values),flush=True)
for line in sys.stdin:
    request=json.loads(line)
    method=request.get("method")
    if method=="initialized":
        continue
    if method:
        emit(id=request["id"],result={"thread":{"id":"demo"}})
        if method!="turn/start":
            continue
        assert request["params"]["threadId"]=="demo"
    count+=1
    reply=json.dumps({"reply":str(count),"card":None})
    if method:
        emit(method="item/completed",params={"threadId":"demo","item":{"type":"agentMessage","text":reply}})
        emit(method="turn/completed",params={"threadId":"demo","turn":{"status":"completed"}})
    else:
        emit(type="result",result=reply)
"""


class Sessions(unittest.TestCase):
    def test_continuity_and_reset(self):
        for backend in ("claude", "codex"):
            with self.subTest(backend=backend), tempfile.TemporaryDirectory() as tmp:
                program = Path(tmp) / backend
                program.write_text(FAKE)
                program.chmod(0o700)
                result = subprocess.run(
                    ["./lc", "session", "--fast", "--provider", backend],
                    env=dict(os.environ, PATH=tmp + os.pathsep + os.environ["PATH"]),
                    input="one\ntwo\n/new\nthree\n/quit\n",
                    text=True,
                    capture_output=True,
                    timeout=10,
                    check=True,
                )
                self.assertEqual(result.stdout.splitlines(), ["1", "2", "1"])
                warm = subprocess.run(
                    ["./lc", "session", "--fast", "--warm", "--provider", backend],
                    env=dict(os.environ, PATH=tmp + os.pathsep + os.environ["PATH"]),
                    input="draft\n/quit\n",
                    text=True,
                    capture_output=True,
                    check=True,
                    timeout=10,
                )
                self.assertEqual(warm.stdout.strip(), "2")

    def test_personal_transport_is_opt_in(self):
        from unittest.mock import patch

        from conversation import Conversation

        with patch("conversation.subprocess.Popen") as start:
            start.return_value.stdout.__iter__.return_value = iter(())
            for personal in (False, True):
                host = Conversation(
                    "codex", "test", personal=personal, model="gpt-6.2-sol"
                )
                command = " ".join(start.call_args.args[0])
                self.assertEqual("supports_websockets=false" in command, personal)
                self.assertIn("gpt-6.2-sol", command)
                host.close()

    def test_work_pins_claude_and_keeps_cwd(self):
        with tempfile.TemporaryDirectory() as tmp:
            fake = Path(tmp) / "claude"
            fake.write_text(
                FAKE.replace(
                    "count=0",
                    "import os\nassert os.getcwd()==os.environ['EXPECTED']\ncount=0",
                ).replace(
                    "str(count)", "['请周五审核','Friday works','第三条'][count-1]"
                )
            )
            fake.chmod(0o700)
            command = [str(Path("lc").resolve()), "work"]
            env = dict(
                os.environ,
                PATH=tmp + os.pathsep + os.environ["PATH"],
                EXPECTED=str(Path(tmp).resolve()),
            )
            result = subprocess.run(
                command,
                cwd=tmp,
                env=env,
                text=True,
                input="Third\n/quit\n",
                capture_output=True,
                timeout=8,
                check=True,
            )
            self.assertEqual(result.stdout.strip(), "第三条")
            self.assertIn("Ready", result.stderr)
            for flag in (["--personal"], ["--provider", "codex"]):
                result = subprocess.run(
                    command + flag,
                    check=False,
                    cwd=tmp,
                    env=env,
                    capture_output=True,
                    timeout=5,
                )
                self.assertNotEqual(result.returncode, 0)
