# Language Companion 0.6.0

A terminal translator and two project skills sharing local practice cards. Requires Python 3.9+ and an existing approved Claude Code or Codex setup. No package installation, direct proxy token, admin access or background service required.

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

Run ./lc without arguments for consecutive drafts, /quit to exit. Each CLI translation starts a fresh host process in a temporary directory. Project-only settings may be unavailable. Real drafts use only the selected provider. Default is claude until a successful live check. Use --provider for a one-off override.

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
