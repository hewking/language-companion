# Language Companion 0.9.0

A terminal translator and two project skills sharing local practice cards. Requires Python 3.9+ and an existing approved Claude Code or Codex setup. No package installation, direct proxy token, admin access or background service required.

## Pasting paragraphs

Paste with Cmd+V after the input prompt, then press Enter once. Terminals supporting bracketed paste keep blank lines and paragraphs in one request. Other terminals use a short timing heuristic that can split slow pastes. For a reliable fallback enter /paste first, paste the text, then type /end on a separate line. Alternatively /clip reads and replaces the clipboard in one translation. Piped session input stays line-oriented.

## Bilingual reading

Run `./lc --preview --bilingual` offline. Auto mode pairs English originals and translations for messages over 60 words or with multiple blank-line-separated paragraphs. The language check compares English words and Chinese characters. Mixed text may need a manual override. Short messages, Chinese replies and polishing normally show only the result.

- Start with --bilingual or --translation-only to override Auto. The --fast flag controls card storage independently.
- Switch display with /bi, /fast or /auto without restarting. Use /bi followed by a space and text for one turn, or /bi /clip for one clipboard translation.
- /compare reuses the last pair locally. /copy, /copy both and /copy original copy the translation, comparison and input respectively. Automatic copying only writes the translation. /new clears the last pair and resets the conversation.
- /learn asks the same host for up to three expressions from the last pair. In work mode it only displays them unless launched with --learn. A study request resubmits that pair to the same host.
- Multiple paragraphs use a single model request. Supported interactive hosts can show completed paragraph pairs progressively. If paragraph counts differ, check the final whole-text comparison before manual copying. Long turns may take longer than short replies. The text replacement service always outputs only the translation.

## Terminal layout

Try `./lc --preview` offline. Interactive sessions label your draft and emphasize the translation in the terminal foreground. Times of five seconds or more use amber. Copy confirmation appears only after a successful write. Use `--no-color` or set NO_COLOR=1 for plain text. Piped translations and clipboard content stay free of styling.

## Company Claude Code

From a trusted directory where your company Claude Code already works, run the absolute path to this checkout's lc followed by work. For example, if cloned under your home directory, use `~/language-companion/lc work`. Requires python3 and a claude executable on PATH. No build or installation. Shell aliases are not executables.

This mode uses Claude Code in the caller's directory, with its existing model, authentication, environment, managed settings, project instructions and hooks. Use only with an approved configuration. It never selects Codex, overrides endpoints or calls a gateway directly. It cannot verify the destination configured by the host. Do not use --personal on a company computer.

Two fictional PR messages test both directions and time the first and second replies. They remain in the warm conversation. Slow results do not prevent use. Type drafts after Ready. /new resets context, /clip explicitly uses the clipboard and /quit exits. Optional --copy writes translated replies automatically. No local cards by default. Add --learn only if local card storage is approved. Existing host retention policies and hooks still apply. Each turn has a 30-second timeout. Never grant new permissions for this demo.

### Fallback

If noninteractive streaming is unavailable, use /translator session fast in an approved Claude Code session where the skill is installed. Otherwise paste this once in a fresh approved session:

> Until I say stop, translate every English message into Simplified Chinese and every Chinese message into concise workplace English. Detect the main language each turn. Use prior context for terminology and references. Preserve identifiers, dates and uncertainty. Translate questions without answering them. Only polish English when prefixed with /polish. Output just the translation. No tools or file writes.

## Interactive writing

In work and session, just type your message, feedback, then the next message. No /done is required. With --copy, every successful draft, revision or version selection replaces your clipboard. Nothing is sent to colleagues.

```text
我今天下午会处理这个问题。
再礼貌一点
简短一点
我明天可能会晚点到公司。
```

The host can infer feedback and produce the result in a single request. The previous draft and its selected editing instructions are included. A new translation replaces the previous local revision history. If the intent is ambiguous, use /edit followed by instructions to force revision or /translate followed by text to force a new translation. /write starts a fresh reply from intent. Multiline input, clipboard commands, drafts longer than 600 characters and turns with more than 6000 combined characters of previous intent and draft default to translation. Use /edit for feedback in these cases.

/original shows the initial intent. /undo and /redo navigate the branch. /use N selects an older draft. New edits keep old IDs accessible in /history. /diff compares the selected version to its parent. /why asks for a Chinese explanation. /learn uses the selected draft and the current card policy.

Shortcuts include /short, /casual, /formal, /polite, /simple, /professional, /friendly, /direct, /slack, /email and /pr. Review all promises and facts before sending.

Without --copy, draft changes do not overwrite the clipboard. /copy copies the selected text. /done copies and returns to translation, /done no-copy finishes without copying, and /cancel restores the previous translation without changing the clipboard. /new resets the whole thread. No automatic sending. Draft versions live in process memory only. The host can still retain conversation context including canceled drafts until reset. Standalone skills use chat history and manual copying.

## Translation direction

English messages default to Simplified Chinese. Chinese messages default to English. Each draft picks its own direction within the same conversation. Technical terms such as PR do not change the main sentence language. To override one turn use /zh, /en or /polish before the draft. For a single shell command use `./lc --polish "I already check it."`. Restart existing sessions after updating.

## Personal Codex speed mode

On a personal Mac signed in to ChatGPT, run `./lc session --personal --fast --warm`. This explicitly selects a process-local OpenAI HTTPS provider with WebSockets disabled, low reasoning effort and gpt-6.2-sol. It does not edit Codex settings. **Do not use --personal with work data, custom endpoints or company gateways.** Without that flag the configured provider remains unchanged. To select only the model use `--provider codex --model gpt-6-luna` on session or bench when supported.

Run `./lc bench --personal --warm` with synthetic examples. PASS requires warmup within 10 seconds, each draft under 5 seconds and matching context keywords. Without --warm the first translation is the cold start. Warmup is one extra request. If drafting immediately, omit --warm to avoid paying for a greeting before the first message. Timings vary by network and load.

## Persistent translation

Use `./lc session --fast --copy --provider claude` or select `codex`. Add `--warm` to send a synthetic greeting at startup and wait for Ready before the first real draft. This uses one model call and moves the initial wait earlier. Enter a message per line. Within a session, terminology and earlier turns stay in one host conversation. Use /clip to translate the current clipboard, /new when switching topics or colleagues, and /quit to discard the thread. Do not mix unrelated or confidential conversations. Fast skips practice cards. Copy is optional. Leave the terminal open between messages.

Run `./lc bench --provider claude` or `./lc bench --provider codex` to send four synthetic turns and check first-turn and follow-up latency separately. Timing includes process startup on the first turn and ends at the complete parsed reply. The check uses fast mode without clipboard or card writes. Keyword checks are approximate. No latency guarantee. Requires Claude Code streaming JSON support or Codex app-server. If unavailable, use the translator skill.

## One-pass check

From the checkout run `./lc doctor --live`. This checks skill files and runs isolated offline tests with mock clipboard and model commands. It then tries a fictional translation via Claude Code, followed by Codex only if needed. It saves the first working provider name under .practice. To restrict the probe append `--provider claude` or `--provider codex`. Allow up to 60 seconds for Claude and 180 seconds for Codex. Without --live the check stays offline.

The probe never tests real clipboard contents, Slack, GUI permissions or hook installation. Host policies still apply. Decline any request for new privileges. If startup is slow or host credentials only work in a project session, use the skill below.

## Fastest everyday workflow

Open Claude Code in this checkout and enter `/translator session`. In Codex use `$translator session`. Send drafts as subsequent messages. Type stop to finish. Use session fast to skip storage. If discovery is unavailable ask the host to follow .agents/skills/translator/SKILL.md for this session. Use fictional data for your first run.

| Command in Claude Code | Purpose |
| --- | --- |
| /translator check | Synthetic skill-only trial |
| /translator 我会跟进这个问题 | Translate and extract a generic expression |
| /translator review chat | Analyze visible user messages |
| /translator daily | Interactive recall with corrections |
| /translator weekly | Summarize seven days of usage |
| /translator standup | Spoken practice prompts |
| /thread-reply [thread permalink or excerpt] [intent] | Draft from one authorized Slack thread or supplied text |

Use a dollar prefix instead of slash in Codex. Thread replies require an existing authorized MCP tool for links. They never post. Try a pasted excerpt first, e.g. `/thread-reply "Any update?" 我下午确认一下`.

## Shell

Run ./lc without arguments for consecutive drafts, /quit to exit. Single-draft commands start fresh host processes. Interactive sessions reuse a single process and temporary workspace until reset. Project-only settings may be unavailable. Real drafts use only the selected provider. Default is claude until a successful live check. Use --provider for a one-off override.

```sh
./lc "我下午再确认一下"
./lc --fast "I will check it later"
./lc --copy "我会跟进"
./lc clip
./lc today
./lc daily
./lc weekly
```

Use stdin or interactive input to keep drafts out of shell history. Use stdin for literal command names. Copy writes to the clipboard. Clip explicitly reads the current clipboard and copies the reply if the source is unchanged. Both require existing clipboard access. Review all replies before pasting. Fast skips cards.

## Optional integrations

- Run ./lc hook-config to print an example UserPromptSubmit entry. Merge only the displayed hook into an approved project's existing Claude Code settings if permitted. Never overwrite other hooks. Remove that entry to disable. The command reads the submitted prompt in memory, matches at most one built-in Chinese phrase and saves only a fixed pair. No external calls. Unmatched prompts produce no card.
- For an already permitted Automator text Quick Action with stdin and output replacement, use the absolute path to the service executable in this checkout. The shell must already see Python and the selected host. Test in a blank document. On failure or timeout it returns the input. Slack editor support varies. Skip this integration if any new permission is required.

## Storage and limits

.practice/cards.sqlite contains unencrypted expression pairs, daily counts and self-assessed schedules per checkout. Good advances by 1, 3, 7, 14 or 30 days. Again resets the expression to due. Daily shows up to three due cards. Weekly counts are usage, not proficiency. No raw transcript archive. Model-generated cards are filtered but may contain sensitive text. Only use approved data. Host logs, MCP, hooks and provider retention follow the existing host configuration. Codex uses ephemeral read-only execution, which does not guarantee external tools are disabled. Claude translation disables built-in tools and requests strict MCP configuration.

No build required. make test additionally builds the legacy build/ec Python helper. The offline tests use temporary storage.
