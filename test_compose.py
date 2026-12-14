import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from compose import Editor, expand
from reading import Reading


class Editing(unittest.TestCase):
    def test_branch(self):
        history = Editor.from_last(
            Reading(
                "周五前应该可以，不能保证。",
                "I should be able to by Friday, but no guarantees.",
            )
        )
        history.add("Friendly", "friendlier")
        history.add("Short", "shorter")
        for cmd in ["/undo", "/redo", "/use 1"]:
            with patch("builtins.print"):
                history.local(cmd, lambda a, _: a)
        self.assertEqual(history.index, 1)
        payload = history.request("simple")["compose"]
        self.assertIn("不能保证", payload["intent"])
        self.assertEqual(payload["previous_instructions"], [])
        history.add("Simple", "simple")
        self.assertEqual(history.index, 4)
        self.assertEqual(history.versions[3].text, "Short")
        self.assertEqual(history.versions[4].parent, 1)
        self.assertEqual(
            expand("/short /friendly"), "Make it shorter. Make it friendly"
        )

    def test_session(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cli = root / "claude"
            cli.write_text("""#!/usr/bin/env python3
import json,sys,os
for line in sys.stdin:
    data=json.loads(json.loads(line)['message']['content'])
    action='translate'
    if 'candidate' in data and data['draft'] in ('再简短点','更礼貌'):
        reply=data['candidate']['current']+' revised'
        action='revise'
    elif 'compose' in data:
        c=data['compose']
        reply={'write':'Draft','explain':'解释','revise':c['current']+' revised'}[c['action']]
    else:
        reply='Translation'
    print(json.dumps(dict(type='result',result=json.dumps(dict(reply=reply,action=action)))),flush=True)
""")
            cli.chmod(0o700)
            copy = root / "pbcopy"
            copy.write_text('#!/bin/sh\ncat >> "$LOG"\necho >> "$LOG"\n')
            copy.chmod(0o700)
            result = subprocess.run(
                ["./lc", "session", "--provider", "claude", "--fast", "--copy"],
                input="原文\n更礼貌\n再简短点\n/why\n/diff\n/undo\n明天开会\n/edit 改一下\n/translate 再简短点\n/write 新草稿\n/cancel\n/copy\n/quit\n",
                env=dict(
                    os.environ,
                    PATH=tmp + os.pathsep + os.environ["PATH"],
                    LOG=str(root / "log"),
                ),
                text=True,
                capture_output=True,
                check=True,
                timeout=10,
            )
            self.assertIn("Translation revised revised", result.stdout)
            self.assertIn("解释", result.stdout)
            self.assertIn("+ Translation revised revised", result.stdout)
            self.assertEqual(
                (root / "log").read_text().splitlines(),
                [
                    "Translation",
                    "Translation revised",
                    "Translation revised revised",
                    "Translation revised",
                    "Translation",
                    "Translation revised",
                    "Translation",
                    "Draft",
                    "Translation",
                ],
            )
