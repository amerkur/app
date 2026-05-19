"""
Remote Control — Claude Code Agent SDK
--------------------------------------
Programmatically drive a Claude Code session: send a task, stream the
assistant's messages, and optionally hold a multi-turn conversation.

Usage (one-shot):
    python remote_control.py "List all Python files and summarise what each does"

Usage (interactive loop):
    python remote_control.py --interactive
"""

import asyncio
import sys
from claude_code_sdk import (
    query,
    ClaudeCodeOptions,
    ClaudeSDKClient,
    AssistantMessage,
    ResultMessage,
    TextBlock,
)


# ── Helpers ───────────────────────────────────────────────────────────────────

def _print_assistant(msg: AssistantMessage) -> None:
    for block in msg.content:
        if isinstance(block, TextBlock):
            print(block.text, end="", flush=True)


# ── One-shot task ─────────────────────────────────────────────────────────────

async def run_task(prompt: str) -> str:
    """Run a single task and return the final text response."""
    options = ClaudeCodeOptions(
        permission_mode="acceptEdits",
        allowed_tools=["Read", "Write", "Edit", "Bash", "Glob", "LS"],
        max_turns=10,
    )

    final_text = ""
    async for message in query(prompt=prompt, options=options):
        if isinstance(message, AssistantMessage):
            _print_assistant(message)
            for block in message.content:
                if isinstance(block, TextBlock):
                    final_text += block.text
        elif isinstance(message, ResultMessage):
            print(f"\n\n[done — {message.subtype}, cost ${message.cost_usd:.4f}]")

    return final_text


# ── Multi-turn interactive session ────────────────────────────────────────────

async def run_interactive() -> None:
    """Hold a multi-turn conversation with Claude Code."""
    options = ClaudeCodeOptions(
        permission_mode="acceptEdits",
        allowed_tools=["Read", "Write", "Edit", "Bash", "Glob", "LS"],
    )

    async with ClaudeSDKClient(options=options) as client:
        print("Claude Code remote session started. Type 'exit' to quit.\n")
        while True:
            try:
                prompt = input("You: ").strip()
            except (EOFError, KeyboardInterrupt):
                print("\nBye.")
                break

            if prompt.lower() in {"exit", "quit"}:
                print("Bye.")
                break
            if not prompt:
                continue

            print("Claude: ", end="", flush=True)
            await client.query(prompt=prompt)
            async for message in client.receive_response():
                if isinstance(message, AssistantMessage):
                    _print_assistant(message)
                elif isinstance(message, ResultMessage):
                    print(f"\n[{message.subtype}, cost ${message.cost_usd:.4f}]\n")


# ── Entry point ───────────────────────────────────────────────────────────────

if __name__ == "__main__":
    args = sys.argv[1:]

    if not args:
        print(__doc__)
        sys.exit(0)

    if args[0] == "--interactive":
        asyncio.run(run_interactive())
    else:
        task = " ".join(args)
        print(f"Task: {task}\n")
        asyncio.run(run_task(task))
