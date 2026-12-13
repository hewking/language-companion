# Language Companion

A terminal skill for short workplace replies and recall practice. Translation uses the model in your existing Codex or Claude Code session. The local Python helper only manages cards. No proxy URL or API key is needed by the helper.

## CLI in v0.2.0

Run from the repository root with existing Python 3.9+ and an approved Claude Code setup. No build or installation is required.

```sh
./lc
./lc --fast "我下午再确认一下。"
./lc --copy "我会跟进这个问题。"
./lc today
./lc daily
```

Enter one draft per line in interactive mode. Type `/quit` to exit. Use stdin or interactive input for sensitive drafts to avoid shell history. Use stdin for literal "today" or "daily". Each translation starts a new Claude Code process with text input, tools disabled, strict MCP configuration and session persistence disabled. It runs in a temporary directory, so project-only credentials may be unavailable. Existing host policies, hooks and provider logging can still apply. No token is read by the Python wrapper.

By default a model-suggested generic expression is saved when available. Fast skips storage. Copy explicitly writes the reply to the clipboard. Nothing is sent to Slack. Today and daily work offline with the same cards as the skill. Daily asks you to recall an expression aloud before revealing it. Use the skill for feedback.

## Skill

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
