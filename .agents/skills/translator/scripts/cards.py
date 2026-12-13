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
    parser.add_argument("action", choices=["add", "today", "daily", "weekly", "grade"])
    action = parser.parse_args().action
    if not pathlib.Path(".agents/skills/translator/SKILL.md").is_file():
        parser.error("Run from Language Companion root")
    if action == "add":
        card = json.load(sys.stdin)
        if (
            not isinstance(card, dict)
            or set(card) != {"cue", "phrase"}
            or any(
                not isinstance(s, str)
                or not s.strip()
                or len(s) > 64
                or not s.isprintable()
                or any(c in s for c in "@/=:")
                or any(c.isdigit() for c in s)
                for s in card.values()
            )
        ):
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
            db.execute(
                """INSERT INTO cards VALUES (?, ?, ?, 1)
                       ON CONFLICT(day, phrase) DO UPDATE SET uses=uses+1""",
                (today, card["phrase"].strip(), card["cue"].strip()),
            )
            return
        db.execute("""CREATE TABLE IF NOT EXISTS reviews (
            phrase TEXT PRIMARY KEY COLLATE NOCASE, level INTEGER, due TEXT)""")
        if action == "grade":
            data = json.load(sys.stdin)
            phrase = data["phrase"]
            if (
                data["result"] not in ("again", "good")
                or not db.execute(
                    "SELECT 1 FROM cards WHERE phrase=?", (phrase,)
                ).fetchone()
            ):
                parser.error("Invalid review")
            previous = db.execute(
                "SELECT level FROM reviews WHERE phrase=?", (phrase,)
            ).fetchone()
            level = (
                min(5, (previous[0] if previous else 0) + 1)
                if data["result"] == "good"
                else 0
            )
            due = datetime.date.today() + datetime.timedelta(
                days=[0, 1, 3, 7, 14, 30][level]
            )
            db.execute(
                "INSERT OR REPLACE INTO reviews VALUES (?,?,?)",
                (phrase, level, due.isoformat()),
            )
            return
        start = {
            "today": today,
            "weekly": (datetime.date.today() - datetime.timedelta(days=6)).isoformat(),
            "daily": "0001-01-01",
        }[action]
        query = """WITH totals AS (
            SELECT phrase, cue, SUM(uses) AS uses, MAX(day) AS latest
            FROM cards WHERE day BETWEEN ? AND ? GROUP BY phrase)
            SELECT t.cue, t.phrase, t.uses FROM totals t LEFT JOIN reviews r ON t.phrase=r.phrase """
        params = [start, today]
        if action == "daily":
            query += "WHERE due IS NULL OR due<=? ORDER BY due IS NULL, due, uses DESC, t.phrase LIMIT 3"
            params.append(today)
        else:
            query += "ORDER BY uses DESC, t.phrase"
        rows = db.execute(query, params)
        print(json.dumps([dict(row) for row in rows], ensure_ascii=False))


if __name__ == "__main__":
    main()
