"""In-memory editing with stable version IDs and branch-aware undo."""

import difflib
import re
import sys
from dataclasses import dataclass

from reading import Reading

RULES = """
For a JSON compose request ONLY, suspend translation. Write a ready-to-send
English workplace message from intent, or revise the supplied current English
draft according to instruction. Never translate the feedback itself. Honor the
selected version and its accumulated instructions, ignoring discarded branches.
Preserve uncertainty, deadlines, technical identifiers, responsibility and intent
unless explicitly changed. Never invent commitments, apologies or facts.
Concision or tone changes never authorize dropping an explicit caveat (such
as "I can't guarantee it"), a negation, a condition, who will act, or a date.
Check the result against the original intent and selected branch before replying.
For explain, explain wording choices and differences in Chinese without rewriting.
Return only {"reply":"...","card":null}. No actions or tools. Resume normal
translation for subsequent draft requests.
SPECIAL CASE: if a draft has an adjacent 'candidate' object, decide whether
the draft is feedback on that English candidate or a new message. For feedback
such as 再简短一点, 换个说法, 别那么正式, make it friendlier, or changing a phrase,
apply the compose rules to candidate and output exactly
{"action":"revise","reply":"revised English","card":null}. Never translate
feedback literally. Otherwise output the ordinary translation with
"action":"translate". A standalone new workplace message, even on the same
topic, or a question addressed to a colleague is a new translation. When
unsure, translate. For requests WITHOUT candidate never infer revision."""
SHORTCUTS = {
    "/short": "Make it shorter",
    "/casual": "Use conversational language",
    "/formal": "Use formal language",
    "/polite": "Make it tactful",
    "/simple": "Use simple words",
    "/professional": "Use professional language",
    "/friendly": "Make it friendly",
    "/direct": "Be direct",
    "/slack": "Use a concise Slack style",
    "/email": "Format as an email",
    "/pr": "Use constructive code review language",
}


@dataclass
class Version:
    text: str
    parent: int
    instruction: str


class Editor:
    def __init__(self, previous, intent, seed=None):
        self.previous = previous
        self.intent = intent
        self.versions = {}
        self.index = 0
        self.redo = []
        if seed:
            self.add(seed, "")

    @classmethod
    def from_last(cls, last):
        # English input translated to Chinese should be edited in its original language.
        text = last.original if re.search("[一-鿿]", last.reply) else last.reply
        return cls(last, last.original, text)

    def add(self, text, instruction):
        idx = len(self.versions) + 1
        self.versions[idx] = Version(text, self.index, instruction)
        self.index = idx
        self.redo.clear()

    @property
    def current(self):
        return self.versions[self.index].text if self.index else ""

    def reading(self):
        return Reading(self.intent, self.current)

    def request(self, instruction):
        previous = []
        idx = self.index
        while idx:
            node = self.versions[idx]
            if node.instruction:
                previous.append(node.instruction)
            idx = node.parent
        return {
            "compose": {
                "action": "explain"
                if instruction == "/why"
                else "revise"
                if self.index
                else "write",
                "intent": self.intent,
                "current": self.current,
                "previous_instructions": previous[::-1],
                "instruction": instruction,
                "before": self.versions[self.versions[self.index].parent].text
                if instruction == "/why" and self.versions[self.index].parent
                else "",
            }
        }

    def show(self, style):
        print(style(f"COMPOSE  ·  V{self.index}", "1;35"), flush=True)
        print(style(self.current, "1"), flush=True)

    def local(self, command, style):
        node = self.versions[self.index]
        if command == "/history":
            for idx, v in self.versions.items():
                print(
                    style(f"{'›' if idx == self.index else ' '} V{idx}", "35"), v.text
                )
        elif command == "/original":
            print(self.intent)
        elif command == "/diff":
            if not node.parent:
                print("已是第一版。")
            else:
                for line in difflib.ndiff(
                    self.versions[node.parent].text.splitlines(), node.text.splitlines()
                ):
                    if not line.startswith("?"):
                        print(style(line, {"-": "31", "+": "32"}.get(line[0], "2")))
        elif command == "/undo" and node.parent:
            self.redo.append(self.index)
            self.index = node.parent
            self.show(style)
        elif command == "/redo" and self.redo:
            self.index = self.redo.pop()
            self.show(style)
        elif command.startswith("/use ") and command[5:].strip() in map(
            str, self.versions
        ):
            self.index = int(command[5:])
            self.redo.clear()
            self.show(style)
        elif command.split()[0] in ("/undo", "/redo", "/use"):
            print("没有对应版本，请用 /history 查看。", file=sys.stderr)
        else:
            return False
        return True


def expand(text):
    parts = []
    while text:
        word, *rest = text.split(maxsplit=1)
        if word not in SHORTCUTS:
            parts.append(text)
            break
        parts.append(SHORTCUTS[word])
        text = rest[0] if rest else ""
    return ". ".join(parts)
