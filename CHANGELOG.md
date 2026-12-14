# Changelog

## 0.9.0 — 2026-12-14

- Detect revision feedback and new messages in a single model turn.
- Copy each revised draft and selected version when --copy is active.
- Keep /edit and /translate for explicit intent, with optional /done.

## 0.8.0 — 2026-12-14

- Added interactive English composition, iterative feedback, tone shortcuts and Chinese explanations.
- Added local branch history, undo, redo, comparison and explicit copy on completion.

## 0.7.0 — 2026-12-14

- Added automatic bilingual reading, progressive paragraph display and in-session overrides.
- Added local comparison, selective clipboard commands and explicit expression extraction.

## 0.6.6 — 2026-12-14

- Group multiline terminal pastes into one translation, including CRLF and Unicode separators.
- Add a manual /paste block ending with /end and terminal regression tests.

## 0.6.5 — 2026-12-14

- Separate interactive input, translated text and timing with labels and terminal colors.
- Add offline preview, plain mode and clipboard success feedback.

## 0.6.4 — 2026-12-13

- Added work mode pinned to the existing Claude Code executable and caller directory.
- Test English reading and Chinese replies in the same session before interactive use.
- Keep card storage opt-in for work. Added a no-install fallback prompt.

## 0.6.3 — 2026-12-13

- Translate English into Simplified Chinese by default across CLI and skill modes.
- Select direction independently on every turn and reserve polishing for explicit requests.
- Add a reverse-direction question to the live benchmark.

## 0.6.2 — 2026-12-13

- Added personal Codex HTTPS mode, session model selection and compact fast prompts.
- Benchmark warmup and check worst follow-up latency separately from cold start.

## 0.6.1 — 2026-12-13

- Reuse one host process and conversation across terminal messages.
- Add /new and /clip, elapsed times and a three-turn context benchmark.
- Test provider reuse and reset with both synthetic transports.

## 0.6.0 — 2026-12-13

Combined delivery of the planned 0.3–0.6 features.

- Added clipboard input, a text service adapter, Codex support and one-pass diagnostics.
- Added continuous skill translation and opt-in dictionary-based Claude prompt capture.
- Added a draft-only Slack thread skill with pasted-context fallback.
- Added self-rated spaced recall, standup practice and seven-day reports.

## 0.2.0 — 2026-12-13

- Added the lc terminal entry point with interactive and stdin translation, optional copy and fast mode.
- Shared the skill card store with offline today and daily commands.
- Tested with synthetic model and clipboard substitutes.

## 0.1.1 — 2026-12-13

- Renamed the project to Language Companion. Existing translator commands and local cards remain compatible.

## 0.1.0 — 2026-12-13

- Added quick translation, polishing and a fast mode without card writes.
- Added local expression counts, daily recall and visible-chat review.
- Added an offline demo build and isolated smoke test.

## Next experiments

- Verify skill discovery and measure reply latency with synthetic drafts on a managed Mac.
- Compare frequency ranking with spaced review after a week of use.
