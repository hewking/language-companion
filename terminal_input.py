"""Read one terminal draft, keeping bracketed pastes together."""

import os
import select
import sys
import termios
import unicodedata
from collections import deque
from contextlib import contextmanager

START = b"\x1b[200~"
END = b"\x1b[201~"


@contextmanager
def editing(fd, marked):
    saved = termios.tcgetattr(fd)
    settings = termios.tcgetattr(fd)
    settings[3] &= ~(termios.ICANON | termios.ECHO)
    settings[0] &= ~(termios.ICRNL | termios.INLCR | termios.IGNCR)
    settings[6][termios.VMIN] = 1
    settings[6][termios.VTIME] = 0
    termios.tcsetattr(fd, termios.TCSANOW, settings)
    try:
        if marked:
            print("\033[?2004h", end="", flush=True)
        yield
    finally:
        termios.tcsetattr(fd, termios.TCSANOW, saved)
        if marked:
            print("\033[?2004l", end="", flush=True)


def normalize(text):
    return "\n".join(text.splitlines()) + (
        "\n" if text.endswith(("\n", "\r", "\u2028", "\u2029")) else ""
    )


class DraftReader:
    def __init__(self):
        self.fd = sys.stdin.fileno()
        self.pending = deque()

    def byte(self, timeout=None):
        if not self.pending:
            if timeout is not None and not select.select([self.fd], [], [], timeout)[0]:
                return None
            data = os.read(self.fd, 8192)
            if not data:
                raise EOFError
            self.pending.extend(data)
        return self.pending.popleft()

    def paste(self):
        data = bytearray()
        while not data.endswith(END):
            b = self.byte()
            if b == 4:
                raise EOFError
            data.append(b)
        return normalize(data[: -len(END)].decode("utf-8", "replace"))

    def read(self, prompt):
        chars = []
        pasted = False
        marked = os.environ.get("TERM") != "dumb"
        with editing(self.fd, marked):
            print(prompt, end="", flush=True)
            while True:
                b = self.byte()
                if b == 4:
                    raise EOFError
                if b == 27:
                    seq = bytearray([b])
                    while len(seq) < 16:
                        part = self.byte(0.15)
                        if part is None:
                            break
                        seq.append(part)
                        if len(seq) >= 3 and 64 <= part <= 126:
                            break
                    if seq == START:
                        text = self.paste()
                        pasted = True
                        chars.extend(text)
                        print(
                            "".join(c for c in text if c.isprintable() or c in "\n\t"),
                            end="",
                            flush=True,
                        )
                    continue
                if b in (10, 13):
                    # Unmarked terminals often deliver an entire paste in a burst.
                    if not pasted and (
                        self.pending or select.select([self.fd], [], [], 0.05)[0]
                    ):
                        if b == 13 and self.pending and self.pending[0] == 10:
                            self.pending.popleft()
                        chars.append("\n")
                        print(flush=True)
                        continue
                    print(flush=True)
                    return "".join(chars)
                if b in (8, 127):
                    if chars:
                        c = chars.pop()
                        width = 2 if unicodedata.east_asian_width(c) in "WF" else 1
                        print("\b \b" * width, end="", flush=True)
                    continue
                if b < 32 and b != 9:
                    continue
                data = bytearray([b])
                while b >= 192 and len(data) < (2 if b < 224 else 3 if b < 240 else 4):
                    data.append(self.byte())
                c = data.decode("utf-8", "replace")
                chars.append(c)
                if c.isprintable() or c == "\t":
                    print(c, end="", flush=True)
