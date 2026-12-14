import io
import os
import subprocess
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

import reading


class ReadingTest(unittest.TestCase):
    def test_auto(self):
        self.assertFalse(reading.bilingual("hello " * 60, "auto"))
        self.assertTrue(reading.bilingual("hello " * 61, "auto"))
        self.assertFalse(reading.bilingual("请检查 PR。\n\n谢谢。", "auto"))
        self.assertFalse(reading.bilingual("English\n\nMore", "fast"))
        self.assertTrue(reading.bilingual("Short", "bi"))
        self.assertFalse(reading.bilingual("/polish hello", "bi"))
        self.assertEqual(
            reading.paragraphs("Hi\n\n```\na\n\nb\n```\n\nBye"),
            ["Hi", "```\na\n\nb\n```", "Bye"],
        )

    def test_alignment_and_stream(self):
        self.assertEqual(len(reading.Reading("one\n\ntwo", "只有一段").pairs()), 1)
        output = io.StringIO()
        with redirect_stdout(output):
            progress = reading.Progress(["one", "two"], lambda x, _: x)
            progress.feed('{"reply":["第')
            self.assertFalse(output.getvalue())
            progress.feed('一段",')
            self.assertIn("第一段", output.getvalue())
            self.assertNotIn("two", output.getvalue())
            progress.feed('"第二段"]}')
            self.assertEqual(progress.shown, ["第一段", "第二段"])

    def test_modes_copy_recall_reset(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            fake = root / "claude"
            fake.write_text("""#!/usr/bin/env python3
import json,sys,os
for line in sys.stdin:
    data=json.loads(json.loads(line)['message']['content'])
    with open(os.environ['COUNT'],'a') as log:
        log.write("1")
    reply=["第一段","第二段"] if isinstance(data["draft"],list) else "简短译文"
    print(json.dumps({"type":"result","result":json.dumps({"reply":reply})}),flush=True)
""")
            fake.chmod(0o700)
            copy = root / "pbcopy"
            copy.write_text('#!/bin/sh\ncat > "$COPY"\n')
            copy.chmod(0o700)
            env = dict(
                os.environ,
                PATH=tmp + os.pathsep + os.environ["PATH"],
                COUNT=str(root / "count"),
                COPY=str(root / "copy"),
            )

            def session(lines):
                return subprocess.run(
                    ["./lc", "session", "--fast", "--copy", "--provider", "claude"],
                    input=lines + "\n/quit\n",
                    text=True,
                    env=env,
                    capture_output=True,
                    check=True,
                    timeout=8,
                ).stdout

            draft = "/paste\nHello\n\nWorld\n/end"
            result = session(draft + "\n/compare\n/new\n/compare")
            self.assertEqual(result.count("Hello"), 2)
            self.assertEqual((root / "count").read_text(), "1")
            self.assertEqual((root / "copy").read_text(), "第一段\n\n第二段")
            self.assertIn("World", session(draft + "\n/copy both"))
            self.assertIn("World", (root / "copy").read_text())
            self.assertNotIn("Hello", session("/fast\n" + draft))
            self.assertEqual(session("/bi Hello\nWorld").count("原文"), 1)
            session("/bi\nHello\n/copy original")
            self.assertEqual((root / "copy").read_text(), "Hello")
