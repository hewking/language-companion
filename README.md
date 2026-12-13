# Language Companion

A terminal skill for short workplace replies and recall practice. Translation uses the model in your existing Codex or Claude Code session. The local Python helper only manages cards. No proxy URL or API key is needed by the helper.

## Try v0.1.1

Use an approved checkout and an existing Python 3.9+ installation. Open a new Codex or Claude Code session in the repository root. In Codex try these prompts one at a time.

```text
$translator fast 我下午再确认一下。
$translator 我会跟进这个问题。
$translator today
$translator daily
$translator review chat
```

In Claude Code replace the prefix with `/translator`. If discovery fails, ask the session to follow `.agents/skills/translator/SKILL.md` for your draft. Use fictional inputs first. If a permission prompt appears, decline it and use fast mode. Keep company data on approved systems.

Fast mode skips the card helper. Normal explicit requests save a generalized cue and phrase when safe. Review chat uses only visible user turns. Daily quizzes up to three frequent expressions. Today uses the local calendar day. No scheduler or background collection.

## Optional local build and smoke test

From the repository root with make and Python already available, run `make test` then `./build/ec today`. This packages an executable Python zipapp and tests it with synthetic data in a temporary directory. It requires Python at runtime. The skill works directly from source without make or compilation.

## Privacy

Cards are unencrypted in `.practice/cards.sqlite` and ignored by Git. Each checkout has separate data. The helper rejects some risky inputs but cannot detect all sensitive material. Host chat history, model processing and retention remain subject to your existing configuration. No Slack access or direct gateway calls in this release.
