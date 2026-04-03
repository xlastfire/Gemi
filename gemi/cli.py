#!/usr/bin/env python3
"""
gemi CLI — interact with Google Gemini from the terminal.

Usage:
  gemi ask "What is the capital of France?"
  gemi stream "Write a long story about dragons"
  gemi chat
  gemi chats
  gemi delete c_abc123
  gemi read c_abc123
  gemi models
  gemi gems
  gemi gem-create --name "Chef" --prompt "You are a master chef."
  gemi gem-delete GEM_ID
  gemi research "AI chip competition 2025"
  gemi inspect
"""

from __future__ import annotations

import argparse
import os
import sys


def _build_gemini(args) -> object:
    """Create an initialized Gemini client from CLI args."""
    from gemi import Gemini
    return Gemini(
        psid=getattr(args, "psid", None) or os.getenv("GEMINI_PSID"),
        psidts=getattr(args, "psidts", None) or os.getenv("GEMINI_PSIDTS"),
        cookies_json=getattr(args, "cookies", None),
        proxy=getattr(args, "proxy", None) or os.getenv("HTTPS_PROXY"),
        timeout=getattr(args, "timeout", 300),
    )


# ---------------------------------------------------------------------------
# Subcommand implementations
# ---------------------------------------------------------------------------

def cmd_ask(args):
    g = _build_gemini(args)
    model = getattr(args, "model", None)
    files = getattr(args, "files", None)
    r = g.ask(args.prompt, model=model, files=files)
    print(r.text)
    if r.images:
        print(f"\n[{len(r.images)} image(s) in response — use Python API to save]")


def cmd_stream(args):
    g = _build_gemini(args)
    model = getattr(args, "model", None)
    for chunk in g.stream(args.prompt, model=model):
        print(chunk, end="", flush=True)
    print()


def cmd_chat(args):
    """Interactive multi-turn chat REPL."""
    g = _build_gemini(args)
    model = getattr(args, "model", None)
    chat_id = getattr(args, "chat_id", None)

    if chat_id:
        chat = g.resume_chat(chat_id, model=model)
        print(f"Resuming chat {chat_id}")
    else:
        chat = g.chat(model=model)
        print("Starting new chat. Type 'exit' or Ctrl+C to quit.\n")

    while True:
        try:
            user_input = input("You: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nExiting chat.")
            break

        if user_input.lower() in {"exit", "quit", "q"}:
            break
        if not user_input:
            continue

        print("Gemini: ", end="", flush=True)
        for chunk in chat.say_stream(user_input):
            print(chunk, end="", flush=True)
        print()

        if chat.chat_id:
            print(f"  [Chat ID: {chat.chat_id}]")


def cmd_chats(args):
    """List recent chats."""
    g = _build_gemini(args)
    chats = g.list_chats()
    if not chats:
        print("No chats found.")
        return

    from datetime import datetime
    print(f"{'ID':<20}  {'Title':<50}  Updated")
    print("-" * 80)
    for c in chats:
        ts = datetime.fromtimestamp(c["timestamp"]).strftime("%Y-%m-%d %H:%M") if c["timestamp"] else ""
        pin = "📌 " if c["pinned"] else "   "
        print(f"{c['id']:<20}  {pin}{c['title'][:48]:<50}  {ts}")


def cmd_read(args):
    """Read a chat's message history."""
    g = _build_gemini(args)
    turns = g.read_chat(args.chat_id, limit=args.limit)
    if not turns:
        print(f"No messages found for chat {args.chat_id}")
        return

    for t in turns:
        label = "YOU" if t["role"] == "user" else "GEMINI"
        print(f"\n[{label}]\n{t['text']}")
        print("-" * 40)


def cmd_delete(args):
    """Delete one or more chats."""
    g = _build_gemini(args)
    for cid in args.chat_ids:
        try:
            g.delete_chat(cid)
            print(f"✓ Deleted: {cid}")
        except Exception as e:
            print(f"✗ Failed to delete {cid}: {e}")


def cmd_models(args):
    """List available models."""
    g = _build_gemini(args)
    models = g.list_models()
    print(f"{'Name':<35}  {'Display Name':<30}  Available")
    print("-" * 80)
    for m in models:
        status = "✓" if m["available"] else "✗"
        print(f"{m['name']:<35}  {m['display_name']:<30}  {status}")


def cmd_gems(args):
    """List available gems."""
    g = _build_gemini(args)
    include_hidden = getattr(args, "hidden", False)
    gems = g.get_gems(include_hidden=include_hidden)
    if not gems:
        print("No gems found.")
        return
    print(f"{'ID':<25}  {'Name':<30}  Type")
    print("-" * 70)
    for gem in gems:
        kind = "system" if gem["predefined"] else "custom"
        print(f"{gem['id']:<25}  {gem['name']:<30}  {kind}")


def cmd_gem_create(args):
    """Create a new custom gem."""
    g = _build_gemini(args)
    gem = g.create_gem(
        name=args.name,
        prompt=args.prompt,
        description=getattr(args, "description", "") or "",
    )
    print(f"✓ Created gem: {gem['name']} (ID: {gem['id']})")


def cmd_gem_delete(args):
    """Delete a gem."""
    g = _build_gemini(args)
    g.delete_gem(args.gem_id)
    print(f"✓ Deleted gem: {args.gem_id}")


def cmd_research(args):
    """Run a deep research task."""
    g = _build_gemini(args)
    timeout = getattr(args, "timeout", 600)
    output_file = getattr(args, "output", None)

    print(f"🔬 Starting deep research: {args.prompt!r}")
    print("   This may take several minutes...\n")

    def show_status(s):
        state = s.get("state", "")
        print(f"  [{state}]", end="\r", flush=True)

    report = g.research(
        prompt=args.prompt,
        timeout=timeout,
        on_status=show_status,
    )

    print()  # clear status line
    if output_file:
        from pathlib import Path
        Path(output_file).write_text(report, encoding="utf-8")
        print(f"✓ Report saved to: {output_file}")
    else:
        print(report)


def cmd_inspect(args):
    """Check account feature availability."""
    g = _build_gemini(args)
    info = g.inspect()
    print("=== Account Diagnostics ===")
    print(f"  Account status:       {info['account_status']}")
    print(f"  Deep research:        {'✓ available' if info['deep_research_available'] else '✗ not available'}")
    if info["rejected_probes"]:
        print(f"  Rejected probes:      {', '.join(info['rejected_probes'])}")
    else:
        print("  All probes:           passed")


# ---------------------------------------------------------------------------
# Argument parser
# ---------------------------------------------------------------------------

def build_parser():
    parser = argparse.ArgumentParser(
        prog="gemi",
        description="A simple CLI for Google Gemini via gemi.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    # Global options
    parser.add_argument("--psid", default=None, help="__Secure-1PSID cookie value")
    parser.add_argument("--psidts", default=None, help="__Secure-1PSIDTS cookie value")
    parser.add_argument("--cookies", default=None, metavar="PATH", help="Path to JSON cookie file")
    parser.add_argument("--proxy", default=None, help="Proxy URL")
    parser.add_argument("--model", "-m", default=None, help="Model: pro, flash, thinking, etc.")
    parser.add_argument("--timeout", type=float, default=300, help="Request timeout (seconds)")

    sub = parser.add_subparsers(dest="command", metavar="COMMAND")

    # ask
    p = sub.add_parser("ask", help="Ask a single question")
    p.add_argument("prompt", help="Your question")
    p.add_argument("--files", nargs="+", default=None, help="Files to attach")

    # stream
    p = sub.add_parser("stream", help="Ask with streaming output")
    p.add_argument("prompt", help="Your question")

    # chat (interactive REPL)
    p = sub.add_parser("chat", help="Interactive multi-turn chat")
    p.add_argument("chat_id", nargs="?", default=None, help="Resume from this chat ID")

    # chats (list)
    sub.add_parser("chats", help="List recent conversations")

    # read
    p = sub.add_parser("read", help="Read a chat's history")
    p.add_argument("chat_id", help="Chat ID (e.g. c_abc123)")
    p.add_argument("--limit", type=int, default=20, help="Max turns to show")

    # delete
    p = sub.add_parser("delete", help="Delete one or more chats")
    p.add_argument("chat_ids", nargs="+", help="Chat ID(s) to delete")

    # models
    sub.add_parser("models", help="List available models")

    # gems
    p = sub.add_parser("gems", help="List available gems")
    p.add_argument("--hidden", action="store_true", help="Include hidden system gems")

    # gem-create
    p = sub.add_parser("gem-create", help="Create a custom gem")
    p.add_argument("--name", required=True, help="Gem name")
    p.add_argument("--prompt", required=True, help="System prompt / instructions")
    p.add_argument("--description", default="", help="Short description")

    # gem-delete
    p = sub.add_parser("gem-delete", help="Delete a custom gem")
    p.add_argument("gem_id", help="Gem ID to delete")

    # research
    p = sub.add_parser("research", help="Run a deep research task")
    p.add_argument("prompt", help="Research topic or question")
    p.add_argument("--output", "-o", default=None, help="Save report to file")
    p.add_argument("--timeout", type=float, default=600, help="Max wait time (seconds)")

    # inspect
    sub.add_parser("inspect", help="Check account feature availability")

    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return 1

    dispatch = {
        "ask":        cmd_ask,
        "stream":     cmd_stream,
        "chat":       cmd_chat,
        "chats":      cmd_chats,
        "read":       cmd_read,
        "delete":     cmd_delete,
        "models":     cmd_models,
        "gems":       cmd_gems,
        "gem-create": cmd_gem_create,
        "gem-delete": cmd_gem_delete,
        "research":   cmd_research,
        "inspect":    cmd_inspect,
    }

    fn = dispatch.get(args.command)
    if fn is None:
        print(f"Unknown command: {args.command}")
        return 1

    try:
        fn(args)
        return 0
    except KeyboardInterrupt:
        return 0
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
