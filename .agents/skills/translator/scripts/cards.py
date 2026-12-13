"""Local recall cards for Language Companion. Run from the repository root."""
import argparse
import datetime
import json
import os
import pathlib
import sqlite3
import sys


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["add", "today", "daily"])
    action = parser.parse_args().action
    if not pathlib.Path(".agents/skills/translator/SKILL.md").is_file():
        parser.error("Run from Language Companion root")
    if action == "add":
        card = json.load(sys.stdin)
        if (not isinstance(card, dict) or set(card) != {"cue", "phrase"}
                or any(not isinstance(s, str) or not s.strip() or len(s) > 64
                       or not s.isprintable() or any(c in s for c in "@/=:")
                       or any(c.isdigit() for c in s) for s in card.values())):
            parser.error("Use short generic expressions only")
    os.umask(0o077)
    pathlib.Path(".practice").mkdir(exist_ok=True)
    today = datetime.date.today().isoformat()
    with sqlite3.connect(".practice/cards.sqlite") as db:
        db.row_factory = sqlite3.Row
        db.execute("""CREATE TABLE IF NOT EXISTS cards (
            day TEXT, phrase TEXT COLLATE NOCASE, cue TEXT, uses INTEGER,
            PRIMARY KEY(day, phrase))""")
        if action == "add":
            db.execute("""INSERT INTO cards VALUES (?, ?, ?, 1)
                       ON CONFLICT(day, phrase) DO UPDATE SET uses=uses+1""",
                       (today, card["phrase"].strip(), card["cue"].strip()))
            return
        if action == "today":
            rows = db.execute("""SELECT cue, phrase, uses FROM cards WHERE day=?
                               ORDER BY uses DESC, phrase""", (today,))
        else:
            rows = db.execute("""SELECT cue, phrase, sum(uses) AS uses, max(day) AS latest
                               FROM cards GROUP BY phrase
                               ORDER BY uses DESC, latest DESC, phrase LIMIT 3""")
        print(json.dumps([dict(row) for row in rows], ensure_ascii=False))


if __name__ == "__main__":
    main()
