"""One disposable host process per conversation, using line-delimited JSON."""

import json
import queue
import subprocess
import tempfile
import threading
import time


class Conversation:
    def __init__(self, provider, rules, *, personal=False, model=None, work=False):
        if work and (provider != "claude" or personal or model):
            raise ValueError("Work mode requires configured Claude Code")
        self.work = work
        self.provider = provider
        self.rules = rules
        self.seq = 0
        self.events = queue.Queue()
        self.workspace = tempfile.TemporaryDirectory()
        cmd = (
            ["codex", "app-server"]
            if provider == "codex"
            else [
                "claude",
                "-p",
                "--verbose",
                "--include-partial-messages",
                "--input-format",
                "stream-json",
                "--output-format",
                "stream-json",
                "--no-session-persistence",
                "--tools",
                "",
                "--strict-mcp-config",
                "--append-system-prompt",
                rules,
            ]
        )
        if personal:
            # Only for an explicitly selected personal ChatGPT login.
            # Do not change the user's default provider or persist configuration.
            cmd.extend(
                [
                    "-c",
                    'model_provider="lc_http"',
                    "-c",
                    'model_providers.lc_http={name="OpenAI",wire_api="responses",requires_openai_auth=true,supports_websockets=false}',
                    "-c",
                    'model_reasoning_effort="low"',
                ]
            )
        if model:
            cmd.extend(["-c", "model=" + json.dumps(model)])
        self.proc = subprocess.Popen(
            cmd,
            cwd=None if work else self.workspace.name,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            encoding="utf-8",
        )
        self.reader = threading.Thread(target=self.read, daemon=True)
        self.reader.start()

    def read(self):
        try:
            for line in self.proc.stdout:
                self.events.put(json.loads(line))
        except (ValueError, OSError):
            pass
        finally:
            self.events.put(None)

    def send(self, data):
        self.proc.stdin.write(json.dumps(data) + "\n")
        self.proc.stdin.flush()

    def next_event(self):
        try:
            event = self.events.get(timeout=max(0, self.deadline - time.monotonic()))
        except queue.Empty:
            raise RuntimeError("Session timeout. Check network and provider.") from None
        if event is None:
            raise RuntimeError("Host stopped. Check login and CLI version.")
        if "method" in event and "id" in event:
            raise RuntimeError("Unexpected host request. No approval granted.")
        return event

    def rpc(self, method, params):
        self.seq += 1
        self.send({"id": self.seq, "method": method, "params": params})
        while True:
            event = self.next_event()
            if event.get("id") == self.seq:
                if "error" in event:
                    raise RuntimeError(f"Host rejected {method}")
                return event["result"]

    def ask(self, draft, stream=None):
        self.deadline = time.monotonic() + (
            30 if self.work and isinstance(draft, str) else 180
        )
        text = json.dumps(
            draft if isinstance(draft, dict) else {"draft": draft}, ensure_ascii=False
        )
        if self.provider == "claude":
            self.send({"type": "user", "message": {"role": "user", "content": text}})
            while True:
                event = self.next_event()
                if stream and event.get("type") == "stream_event":
                    delta = event.get("event", {}).get("delta", {})
                    if delta.get("type") == "text_delta":
                        stream(delta["text"])
                if event.get("type") == "result":
                    if event.get("is_error"):
                        raise RuntimeError(
                            "Claude session failed. Check login and policy."
                        )
                    return event["result"]
        if not self.seq:
            self.rpc(
                "initialize",
                {"clientInfo": {"name": "language_companion", "version": "0.8.0"}},
            )
            self.send({"method": "initialized"})
            self.thread = self.rpc(
                "thread/start",
                {
                    "ephemeral": True,
                    "sandbox": "read-only",
                    "approvalPolicy": "never",
                    "developerInstructions": self.rules,
                },
            )["thread"]["id"]
        self.rpc(
            "turn/start",
            {"threadId": self.thread, "input": [{"type": "text", "text": text}]},
        )
        answer = ""
        while True:
            event = self.next_event()
            params = event.get("params", {})
            if params.get("threadId") != self.thread:
                continue
            if stream and event.get("method") == "item/agentMessage/delta":
                stream(params["delta"])
            item = params.get("item", {})
            if (
                event.get("method") == "item/completed"
                and item.get("type") == "agentMessage"
            ):
                answer = item["text"]
            if event.get("method") == "turn/completed":
                if params["turn"]["status"] != "completed" or not answer:
                    raise RuntimeError("Codex turn failed.")
                return answer

    def close(self):
        self.proc.terminate()
        try:
            self.proc.wait(timeout=2)
        except subprocess.TimeoutExpired:
            self.proc.kill()
            self.proc.wait()
        self.reader.join(timeout=1)
        self.proc.stdin.close()
        self.proc.stdout.close()
        self.workspace.cleanup()
